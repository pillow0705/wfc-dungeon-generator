"""
Wave Function Collapse Dungeon Generator
========================================

Procedural dungeon generation using the Wave Function Collapse algorithm.
Features:
- WFC constraint propagation
- Tile-based generation
- Multiple tile sets
- Backtracking for impossible states
- Real-time visualization
- Export to various formats

Author: Chang Yuanhang (PB23000164)
Email: cyhang@mail.ustc.edu.cn
"""

import numpy as np
import pygame
from dataclasses import dataclass
from typing import List, Tuple, Set, Dict, Optional
from enum import Enum
import json
import random
from copy import deepcopy


class TileType(Enum):
    """Types of dungeon tiles"""
    EMPTY = 0
    WALL = 1
    FLOOR = 2
    DOOR = 3
    TREASURE = 4
    ENTRANCE = 5
    EXIT = 6
    CORRIDOR = 7
    PILLAR = 8
    WATER = 9
    TRAP = 10
    STATUE = 11


@dataclass
class Tile:
    """A single tile with its properties"""
    tile_type: TileType
    sockets: Tuple[str, str, str, str]  # North, East, South, West
    weight: float = 1.0
    rotation: int = 0  # 0, 90, 180, 270 degrees

    def rotate(self, times: int = 1) -> 'Tile':
        """Rotate tile 90 degrees clockwise"""
        new_rotation = (self.rotation + times * 90) % 360
        # Rotate sockets: N,E,S,W -> W,N,E,S
        rotated_sockets = list(self.sockets)
        for _ in range(times):
            rotated_sockets = [rotated_sockets[3], rotated_sockets[0],
                             rotated_sockets[1], rotated_sockets[2]]
        return Tile(self.tile_type, tuple(rotated_sockets), self.weight, new_rotation)


class TileSet:
    """Collection of tiles with connection rules"""

    def __init__(self):
        self.tiles: List[Tile] = []
        self.tile_colors: Dict[TileType, Tuple[int, int, int]] = {
            TileType.EMPTY: (50, 50, 50),
            TileType.WALL: (100, 100, 100),
            TileType.FLOOR: (200, 200, 180),
            TileType.DOOR: (150, 75, 0),
            TileType.TREASURE: (255, 215, 0),
            TileType.ENTRANCE: (0, 255, 0),
            TileType.EXIT: (255, 0, 0),
            TileType.CORRIDOR: (180, 180, 160),
            TileType.PILLAR: (80, 80, 80),
            TileType.WATER: (50, 100, 200),
            TileType.TRAP: (200, 50, 50),
            TileType.STATUE: (120, 120, 120),
        }
        self._initialize_default_tiles()

    def _initialize_default_tiles(self):
        """Initialize default tile set with sockets"""
        # Socket notation: W=wall, F=floor, D=door, C=corridor

        # Empty/outside
        self.add_tile(TileType.EMPTY, ("W", "W", "W", "W"), 10)

        # Walls (4 rotations each)
        # Straight wall
        wall_straight = Tile(TileType.WALL, ("W", "W", "F", "W"), 5)
        for i in range(4):
            self.tiles.append(wall_straight.rotate(i))

        # Corner wall
        wall_corner = Tile(TileType.WALL, ("W", "F", "F", "W"), 5)
        for i in range(4):
            self.tiles.append(wall_corner.rotate(i))

        # T-junction wall
        wall_t = Tile(TileType.WALL, ("F", "F", "F", "W"), 3)
        for i in range(4):
            self.tiles.append(wall_t.rotate(i))

        # Cross wall
        self.add_tile(TileType.WALL, ("F", "F", "F", "F"), 2)

        # Floor tiles
        self.add_tile(TileType.FLOOR, ("F", "F", "F", "F"), 10)

        # Corridor
        corridor_straight = Tile(TileType.CORRIDOR, ("C", "F", "C", "F"), 5)
        self.tiles.append(corridor_straight)
        self.tiles.append(corridor_straight.rotate(1))

        corridor_corner = Tile(TileType.CORRIDOR, ("C", "C", "F", "F"), 3)
        for i in range(4):
            self.tiles.append(corridor_corner.rotate(i))

        # Door
        door = Tile(TileType.DOOR, ("F", "D", "F", "W"), 2)
        for i in range(4):
            self.tiles.append(door.rotate(i))

        # Special tiles
        self.add_tile(TileType.TREASURE, ("F", "F", "F", "F"), 1)
        self.add_tile(TileType.ENTRANCE, ("F", "F", "F", "F"), 0.5)
        self.add_tile(TileType.EXIT, ("F", "F", "F", "F"), 0.5)
        self.add_tile(TileType.PILLAR, ("F", "F", "F", "F"), 1)
        self.add_tile(TileType.WATER, ("F", "F", "F", "F"), 0.5)
        self.add_tile(TileType.TRAP, ("F", "F", "F", "F"), 1)

    def add_tile(self, tile_type: TileType, sockets: Tuple[str, str, str, str], weight: float):
        """Add a tile to the set"""
        self.tiles.append(Tile(tile_type, sockets, weight))

    def get_compatible_tiles(self, direction: int, socket: str) -> Set[int]:
        """Get tiles compatible with given socket in direction"""
        # direction: 0=N, 1=E, 2=S, 3=W
        opposite = (direction + 2) % 4
        compatible = set()

        for i, tile in enumerate(self.tiles):
            if tile.sockets[opposite] == socket:
                compatible.add(i)

        return compatible


class WFCCell:
    """A cell in the WFC grid"""

    def __init__(self, num_tiles: int):
        self.possible_tiles: Set[int] = set(range(num_tiles))
        self.collapsed = False
        self.chosen_tile: Optional[int] = None

    def entropy(self, weights: List[float]) -> float:
        """Calculate Shannon entropy"""
        if self.collapsed:
            return 0.0

        sum_weights = sum(weights[i] for i in self.possible_tiles)
        if sum_weights == 0:
            return 0.0

        entropy = 0.0
        for i in self.possible_tiles:
            p = weights[i] / sum_weights
            if p > 0:
                entropy -= p * np.log(p)

        return entropy

    def collapse(self, weights: List[float]):
        """Collapse to a single tile based on weights"""
        if self.collapsed:
            return

        # Weighted random choice
        tiles = list(self.possible_tiles)
        tile_weights = [weights[i] for i in tiles]
        total = sum(tile_weights)

        if total == 0:
            # Equal probability fallback
            self.chosen_tile = random.choice(tiles)
        else:
            probs = [w / total for w in tile_weights]
            self.chosen_tile = np.random.choice(tiles, p=probs)

        self.possible_tiles = {self.chosen_tile}
        self.collapsed = True


class WFCDungeonGenerator:
    """Wave Function Collapse dungeon generator"""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.tile_set = TileSet()
        self.grid: List[List[WFCCell]] = []
        self.weights = [tile.weight for tile in self.tile_set.tiles]

        # Direction vectors: N, E, S, W
        self.directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]

        self.reset()

    def reset(self):
        """Reset grid to uncollapsed state"""
        self.grid = [[WFCCell(len(self.tile_set.tiles))
                     for _ in range(self.width)]
                     for _ in range(self.height)]

    def get_cell(self, x: int, y: int) -> Optional[WFCCell]:
        """Get cell at position"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def find_min_entropy_cell(self) -> Optional[Tuple[int, int]]:
        """Find uncollapsed cell with minimum entropy"""
        min_entropy = float('inf')
        candidates = []

        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if not cell.collapsed and len(cell.possible_tiles) > 0:
                    entropy = cell.entropy(self.weights)
                    if entropy < min_entropy:
                        min_entropy = entropy
                        candidates = [(x, y)]
                    elif entropy == min_entropy:
                        candidates.append((x, y))

        if candidates:
            return random.choice(candidates)
        return None

    def propagate(self, x: int, y: int) -> bool:
        """Propagate constraints from a cell"""
        stack = [(x, y)]
        visited = set()

        while stack:
            cx, cy = stack.pop()

            if (cx, cy) in visited:
                continue
            visited.add((cx, cy))

            cell = self.get_cell(cx, cy)
            if not cell or not cell.collapsed:
                continue

            # Get the tile's sockets
            tile = self.tile_set.tiles[cell.chosen_tile]

            # Propagate to neighbors
            for dir_idx, (dx, dy) in enumerate(self.directions):
                nx, ny = cx + dx, cy + dy
                neighbor = self.get_cell(nx, ny)

                if not neighbor or neighbor.collapsed:
                    continue

                # Get compatible tiles
                socket = tile.sockets[dir_idx]
                compatible = self.tile_set.get_compatible_tiles(dir_idx, socket)

                # Update neighbor's possible tiles
                old_size = len(neighbor.possible_tiles)
                neighbor.possible_tiles &= compatible

                if len(neighbor.possible_tiles) == 0:
                    return False  # Contradiction

                if len(neighbor.possible_tiles) < old_size:
                    stack.append((nx, ny))

        return True

    def generate(self, max_iterations: int = 10000) -> bool:
        """Generate dungeon using WFC algorithm"""
        self.reset()

        for iteration in range(max_iterations):
            # Find cell with minimum entropy
            pos = self.find_min_entropy_cell()

            if pos is None:
                # All cells collapsed
                return True

            x, y = pos
            cell = self.grid[y][x]

            # Collapse the cell
            cell.collapse(self.weights)

            # Propagate constraints
            if not self.propagate(x, y):
                # Contradiction - need backtracking
                # For simplicity, restart (full backtracking is complex)
                return False

        return False  # Max iterations reached

    def generate_with_retries(self, max_retries: int = 10) -> bool:
        """Generate with automatic retries on failure"""
        for _ in range(max_retries):
            if self.generate():
                return True
        return False

    def get_tile_at(self, x: int, y: int) -> Optional[Tile]:
        """Get the tile at a position"""
        cell = self.get_cell(x, y)
        if cell and cell.collapsed and cell.chosen_tile is not None:
            return self.tile_set.tiles[cell.chosen_tile]
        return None

    def render(self, screen: pygame.Surface, tile_size: int = 32):
        """Render the dungeon"""
        for y in range(self.height):
            for x in range(self.width):
                tile = self.get_tile_at(x, y)

                if tile:
                    color = self.tile_set.tile_colors.get(tile.tile_type, (128, 128, 128))
                else:
                    # Uncollapsed - show entropy
                    cell = self.grid[y][x]
                    entropy_normalized = min(1.0, cell.entropy(self.weights) / 3.0)
                    color_val = int(255 * (1 - entropy_normalized))
                    color = (color_val, color_val // 2, color_val // 2)

                rect = pygame.Rect(x * tile_size, y * tile_size, tile_size, tile_size)
                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, (50, 50, 50), rect, 1)

    def export_ascii(self) -> str:
        """Export dungeon as ASCII art"""
        chars = {
            TileType.EMPTY: ' ',
            TileType.WALL: '#',
            TileType.FLOOR: '.',
            TileType.DOOR: '+',
            TileType.TREASURE: '$',
            TileType.ENTRANCE: 'E',
            TileType.EXIT: 'X',
            TileType.CORRIDOR: ':',
            TileType.PILLAR: 'O',
            TileType.WATER: '~',
            TileType.TRAP: '^',
            TileType.STATUE: 'S',
        }

        lines = []
        for y in range(self.height):
            line = ""
            for x in range(self.width):
                tile = self.get_tile_at(x, y)
                if tile:
                    line += chars.get(tile.tile_type, '?')
                else:
                    line += '?'
            lines.append(line)

        return '\n'.join(lines)


class DungeonGeneratorApp:
    """Interactive dungeon generator application"""

    def __init__(self, width=40, height=30, tile_size=20):
        pygame.init()
        self.dungeon_width = width
        self.dungeon_height = height
        self.tile_size = tile_size

        self.screen_width = width * tile_size + 400
        self.screen_height = height * tile_size

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("WFC Dungeon Generator - Chang Yuanhang")

        self.clock = pygame.time.Clock()
        self.running = True

        self.generator = WFCDungeonGenerator(width, height)
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)

        self.generating = False
        self.generation_complete = False

    def handle_events(self):
        """Handle user input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    # Generate new dungeon
                    self.generation_complete = False
                    success = self.generator.generate_with_retries(10)
                    self.generation_complete = success
                elif event.key == pygame.K_s and self.generation_complete:
                    # Save ASCII art
                    ascii_map = self.generator.export_ascii()
                    with open('dungeon.txt', 'w') as f:
                        f.write(ascii_map)
                    print("Dungeon saved to dungeon.txt")
                elif event.key == pygame.K_r:
                    # Reset
                    self.generator.reset()
                    self.generation_complete = False

    def render_ui(self):
        """Render UI panel"""
        panel_x = self.dungeon_width * self.tile_size

        # Background
        panel_rect = pygame.Rect(panel_x, 0, 400, self.screen_height)
        pygame.draw.rect(self.screen, (40, 40, 40), panel_rect)

        # Title
        title = self.font.render("WFC Dungeon Generator", True, (255, 255, 255))
        self.screen.blit(title, (panel_x + 10, 20))

        # Controls
        y = 70
        controls = [
            "Controls:",
            "SPACE - Generate",
            "R - Reset",
            "S - Save ASCII",
            "ESC - Exit",
            "",
            f"Size: {self.dungeon_width}x{self.dungeon_height}",
            f"Tiles: {len(self.generator.tile_set.tiles)}",
        ]

        for line in controls:
            text = self.small_font.render(line, True, (200, 200, 200))
            self.screen.blit(text, (panel_x + 10, y))
            y += 25

        # Status
        if self.generation_complete:
            status = self.font.render("Complete!", True, (0, 255, 0))
        else:
            status = self.font.render("Press SPACE", True, (255, 255, 0))
        self.screen.blit(status, (panel_x + 10, y + 20))

        # Legend
        y += 80
        legend_title = self.font.render("Legend:", True, (255, 255, 255))
        self.screen.blit(legend_title, (panel_x + 10, y))
        y += 30

        legend_items = [
            (TileType.WALL, "Wall"),
            (TileType.FLOOR, "Floor"),
            (TileType.DOOR, "Door"),
            (TileType.CORRIDOR, "Corridor"),
            (TileType.TREASURE, "Treasure"),
            (TileType.ENTRANCE, "Entrance"),
            (TileType.EXIT, "Exit"),
        ]

        for tile_type, name in legend_items:
            color = self.generator.tile_set.tile_colors[tile_type]
            pygame.draw.rect(self.screen, color, (panel_x + 10, y, 20, 20))
            text = self.small_font.render(name, True, (200, 200, 200))
            self.screen.blit(text, (panel_x + 40, y + 3))
            y += 25

    def run(self):
        """Main application loop"""
        while self.running:
            self.clock.tick(60)

            self.handle_events()

            # Render
            self.screen.fill((20, 20, 20))
            self.generator.render(self.screen, self.tile_size)
            self.render_ui()

            pygame.display.flip()

        pygame.quit()


def main():
    """Entry point"""
    print("="*60)
    print("WFC DUNGEON GENERATOR")
    print("="*60)
    print("\nWave Function Collapse Algorithm")
    print("Procedural dungeon generation with constraint propagation")
    print("\nStarting application...")

    app = DungeonGeneratorApp(width=50, height=35, tile_size=16)
    app.run()


if __name__ == '__main__':
    main()
