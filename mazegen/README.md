# mazegen

A standalone, zero-dependency Python package for generating and solving 2D mazes, built as part of the **A-Maze-ing** project at 42 School by `pgois-wa` and `aantela-`.

## Features

- **Three generation algorithms:**
  - `DFS` — Iterative Depth-First Search (Recursive Backtracker): long, winding corridors.
  - `PRIM` — Randomized Prim's algorithm: short branches and radial growth.
  - `KRUSKAL` — Randomized Kruskal's algorithm (Union-Find): uniform global merging.
- **Perfect and braided (imperfect) mazes:**
  - `perfect=True` produces a spanning tree with a single path between any two reachable cells.
  - `perfect=False` opens extra loops and eliminates dead-ends while guaranteeing no `3x3` open areas.
- **Shortest-path solver:** Built-in Breadth-First Search (`BFS`) returning both direction strings (`N`, `E`, `S`, `W`) and coordinate paths.
- **Reproducible generation:** Deterministic output for any given integer `seed`.
- **Embedded `"42"` pattern:** Automatically reserves closed cells forming `"42"` at the center when `width >= 9` and `height >= 7`.
- **Live step callback (`on_step`):** Hook into every opened passage for animations or step-by-step visualization.

## Requirements

- Python `>= 3.10`
- No external runtime dependencies

## Installation

Install directly from the pre-built wheel at the root of the repository:

```bash
pip install ./mazegen-1.0.0-py3-none-any.whl
```

### Building from source

```bash
pip install build
python3 -m build --wheel
pip install ./dist/mazegen-1.0.0-py3-none-any.whl
```

## Quick Start

```python
from mazegen import MazeGenerator

gen = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_pos=(19, 14),
    perfect=True,
    seed=42,
    algorithm="DFS",
)

grid = gen.generate()
solution = gen.solve()               # e.g. "EESSSW..."
coords = gen.get_solution_coords()   # [(0, 0), (1, 0), ..., (19, 14)]
```

### Switching algorithms, imperfect mode, and step callbacks

```python
from mazegen import ALGORITHMS, MazeGenerator

def on_step(
    current_grid: list[list[int]],
    pattern_cells: set[tuple[int, int]],
) -> None:
    # Called every time a passage is permanently opened
    pass

gen = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_pos=(19, 14),
    perfect=False,
    seed=1234,
    algorithm="KRUSKAL",
)
gen.generate(on_step=on_step)

print("Supported algorithms:", ALGORITHMS)   # ('DFS', 'PRIM', 'KRUSKAL')
print("Seed used:", gen.seed)                # 1234
print("Has '42' pattern:", gen.has_42_pattern)
```

## Grid & Wall Bitmask Encoding

`gen.grid` is a 2D list indexed as `grid[y][x]` (`0 <= x < width`, `0 <= y < height`).  
Each cell is an integer from `0` to `15` where a **set bit (`1`) means a closed wall** and **`0` means an open passage**:

| Constant | Bit | Value | Meaning |
| --- | --- | --- | --- |
| `NORTH` | 0 | `1` (`0b0001`) | North wall closed |
| `EAST` | 1 | `2` (`0b0010`) | East wall closed |
| `SOUTH` | 2 | `4` (`0b0100`) | South wall closed |
| `WEST` | 3 | `8` (`0b1000`) | West wall closed |
| `ALL_WALLS` | 0–3 | `15` (`0b1111`) | All four walls closed (used for `"42"` cells) |

Checking whether a wall is open:

```python
from mazegen import EAST

is_east_open = not (grid[y][x] & EAST)
```

## API Reference

### `MazeGenerator(...)`

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `width` | `int` | *(required)* | Grid width (`> 0`). |
| `height` | `int` | *(required)* | Grid height (`> 0`). |
| `entry` | `tuple[int, int]` | `(0, 0)` | Start coordinate `(x, y)` inside the grid. |
| `exit_pos` | `tuple[int, int] \| None` | `(width - 1, height - 1)` | Exit coordinate `(x, y)`, must differ from `entry`. |
| `perfect` | `bool` | `False` | `True` for a single-path spanning tree; `False` for a braided multi-route maze. |
| `seed` | `int \| None` | `None` | Random seed (`None` generates a random seed automatically). |
| `algorithm` | `str` | `"DFS"` | One of `"DFS"`, `"PRIM"`, `"KRUSKAL"` (case-insensitive). |

### Methods

- `generate(on_step=None) -> list[list[int]]` — Generates the maze, computes `self.solution`, and returns `self.grid`. Calling `generate()` again on the same instance picks a new random seed.
- `solve() -> str` — Runs BFS from `entry` to `exit_pos` and returns the shortest path as a string of `"N"`, `"E"`, `"S"`, `"W"`.
- `get_solution_coords() -> list[tuple[int, int]]` — Converts `self.solution` into an ordered list of `(x, y)` coordinates.
- `get_neighbours(x, y) -> list[tuple[int, int, int, int]]` — Returns unvisited non-pattern neighbours as `(nx, ny, current_wall, opposite_wall)`.

### Key Attributes

- `grid: list[list[int]]` — Wall bitmask grid (`grid[y][x]`).
- `solution: str` — Shortest path direction string.
- `seed: int` — Seed used for the latest generation.
- `algorithm: str` — Normalized active algorithm (`"DFS"`, `"PRIM"`, `"KRUSKAL"`).
- `pattern_cells: set[tuple[int, int]]` — Coordinates belonging to the `"42"` pattern.
- `has_42_pattern: bool` — `True` if the `"42"` pattern fit in the grid (`width >= 9` and `height >= 7`).

### Exceptions

- `TypeError` — Invalid parameter types (e.g. non-`int` dimensions, non-`bool` `perfect`, non-`str` `algorithm`).
- `ValueError` — Invalid values (non-positive dimensions, out-of-bounds or equal `entry`/`exit_pos`, `entry`/`exit_pos` overlapping the `"42"` pattern, unsupported `algorithm`, or grid too small to create loops in imperfect mode).

## License

MIT — see `LICENSE.md`.
