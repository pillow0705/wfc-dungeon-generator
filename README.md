# 🏰 WFC Dungeon Generator

Procedural dungeon generation using the Wave Function Collapse (WFC) algorithm with constraint propagation and tile-based level design.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Algorithm](https://img.shields.io/badge/algorithm-WFC-purple.svg)

## ✨ Features

### 🎲 Generation Algorithm
- **Wave Function Collapse** - Constraint-based generation
- **Entropy-based Selection** - Shannon entropy calculation
- **Constraint Propagation** - Automatic rule enforcement
- **Socket System** - Tile connection rules
- **Weighted Random** - Probability-based tile selection
- **Automatic Retry** - Handle contradictions gracefully

### 🎨 Tile System
- **12 Tile Types** - Walls, floors, doors, treasures, etc.
- **Rotation Support** - 4-way rotational variants
- **Socket Matching** - NSEW connection rules
- **Weight System** - Control tile frequency
- **40+ Tile Variants** - Including rotations

### 🎮 Features
- **Real-time Visualization** - Watch generation progress
- **ASCII Export** - Save dungeons as text
- **Interactive Controls** - Generate, reset, save
- **Entropy Display** - Visualize uncollapsed cells
- **Multiple Retries** - Automatic contradiction handling

## 🚀 Quick Start

```bash
pip install -r requirements.txt
python wfc_dungeon.py
```

## 🎮 Controls

- **SPACE** - Generate new dungeon
- **R** - Reset grid
- **S** - Save ASCII map to file
- **ESC** - Exit

## 🧮 WFC Algorithm

### Wave Function Collapse Steps

1. **Initialize**: All cells start with all possible tiles
2. **Observe**: Find cell with minimum entropy
3. **Collapse**: Choose tile based on weights
4. **Propagate**: Update neighbor possibilities
5. **Repeat**: Until all cells collapsed

### Entropy Calculation

Shannon entropy for each cell:
```
H = -Σ p_i * log(p_i)
```

Where `p_i` is normalized weight of each possible tile.

### Socket System

Each tile has 4 sockets (North, East, South, West):
```python
Example:
Wall tile: ("W", "W", "F", "W")
         N=Wall, E=Wall, S=Floor, W=Wall

Compatibility:
South socket "F" matches tiles with North socket "F"
```

### Socket Types
- **W** - Wall connection
- **F** - Floor connection
- **D** - Door connection
- **C** - Corridor connection

## 📊 Tile Definitions

| Tile Type | Variants | Weight | Description |
|-----------|----------|--------|-------------|
| Empty     | 1        | 10.0   | Void/outside |
| Wall      | 16       | 2-5    | Dungeon walls |
| Floor     | 1        | 10.0   | Walkable floor |
| Corridor  | 6        | 3-5    | Narrow passages |
| Door      | 4        | 2.0    | Room entrances |
| Treasure  | 1        | 1.0    | Loot rooms |
| Entrance  | 1        | 0.5    | Dungeon start |
| Exit      | 1        | 0.5    | Dungeon end |

## 🛠️ Technical Implementation

### Constraint Propagation

```python
1. Cell collapses to single tile
2. Get tile's 4 sockets
3. For each neighbor:
   - Get compatible tiles (matching sockets)
   - Intersect with neighbor's possibilities
   - If changed, add neighbor to propagation queue
4. Repeat until queue empty
```

### Entropy Minimization

```python
entropy = -Σ (w_i / W_total) * log(w_i / W_total)
```

Lower entropy = fewer possibilities = easier to collapse

### Handling Contradictions

When a cell has no valid tiles:
1. Current implementation: Restart generation
2. Advanced: Backtracking to previous state
3. Retry up to 10 times

## 📐 Algorithm Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Initialize | O(w×h×t) | t = tile count |
| Find Min Entropy | O(w×h) | Linear scan |
| Collapse | O(t) | Random choice |
| Propagate | O(w×h×t) | Worst case |
| Total | O(w×h×t×i) | i = iterations |

For 50×35 grid with 40 tiles:
- ~1750 cells
- ~70,000 tile checks per iteration
- Typical: 1000-2000 iterations
- Generation time: <1 second

## 🎨 Visualization

### Color Coding
- **Gray** - Walls
- **Beige** - Floors/corridors
- **Brown** - Doors
- **Gold** - Treasure
- **Green** - Entrance
- **Red** - Exit
- **Blue** - Water
- **Dark Gray** - Pillars

### Entropy Display
Uncollapsed cells shown in red gradient:
- Bright red = High entropy (many possibilities)
- Dark red = Low entropy (few possibilities)

## 🏗️ Custom Tile Sets

Create custom tiles:

```python
# Add new tile
tile = Tile(
    tile_type=TileType.CUSTOM,
    sockets=("N", "E", "S", "W"),  # Socket IDs
    weight=5.0,  # Frequency
    rotation=0
)
tile_set.tiles.append(tile)

# Add rotated variants
for i in range(1, 4):
    tile_set.tiles.append(tile.rotate(i))
```

## 📁 ASCII Export Format

```
######################
#....................#
#.....+.....#........#
#.....#.....#........#
#.....#.....+........#
#.....#.....#........#
#....................#
######################

Legend:
# = Wall
. = Floor
+ = Door
$ = Treasure
E = Entrance
X = Exit
: = Corridor
O = Pillar
~ = Water
^ = Trap
```

## 🎯 Use Cases

1. **Roguelike Games** - Procedural dungeons
2. **Level Design** - Rapid prototyping
3. **Puzzle Games** - Constrained layouts
4. **Educational** - Learn WFC algorithm
5. **Map Generation** - RPG world building

## 🚀 Future Enhancements

- [ ] Full backtracking implementation
- [ ] 3D dungeon generation
- [ ] Custom rule editor
- [ ] Pathfinding integration
- [ ] Room templates
- [ ] Biome/theme system
- [ ] Enemy/item placement
- [ ] Connectivity validation

## 👤 Author

**Chang Yuanhang (常远航)**
- Student ID: PB23000164
- University: University of Science and Technology of China
- Email: cyhang@mail.ustc.edu.cn
- GitHub: [@pillow0705](https://github.com/pillow0705)

## 📄 License

MIT License

## 🙏 References

1. Gumin (2016) - "Wave Function Collapse Algorithm"
2. Karth & Smith (2017) - "WaveFunctionCollapse is Constraint Solving in the Wild"
3. Hebert et al. (2019) - "Procedural Content Generation via Machine Learning"

---

Built with ❤️ for procedural generation enthusiasts!
