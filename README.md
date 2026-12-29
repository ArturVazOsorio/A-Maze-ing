*This project has been created as part of the 42 curriculum by aantela-, pgois-wa.*

# A-Maze-ing

## Description

**A-Maze-ing** is a Python maze generator, shortest-path solver, and interactive terminal visualizer developed at 42 School. Given a validated configuration file, it builds either a *perfect* maze (a single unique path between every pair of reachable cells) or a *braided* multi-route maze (extra loops and eliminated dead-ends with no `3x3` open blocks), embeds a closed `"42"` pattern in the center when the grid is large enough (`width >= 9` and `height >= 7`), exports the maze in hexadecimal format, and renders it in the terminal with ANSI colors, live animations, and a playable `WASD` / arrow-key mode.

The core generator and BFS solver are packaged separately as **`mazegen`**, a reusable, zero-dependency Python wheel.

### Key Features

- **Three generation algorithms:** `DFS` (default), `PRIM`, and `KRUSKAL`, selectable via `config.txt` or switched live in the interactive menu.
- **Perfect and imperfect (braided) modes:** Supports both spanning-tree mazes (`PERFECT=True`) and multi-route, dead-end-free boards (`PERFECT=False`) with no open `3x3` blocks.
- **Shortest-path solver:** Built-in Breadth-First Search (`BFS`) with live path overlay and growth animation.
- **Embedded `"42"` pattern:** Automatically placed at the center for grids of at least `9x7`; rejects overlapping `ENTRY`/`EXIT` coordinates.
- **Interactive terminal UI:** Color palette rotation for walls and the `"42"` pattern, adaptive live animations (`step_stride`), and dynamic terminal-size protection (`fits_terminal`).
- **Play Mode:** Navigate the maze using `WASD` or arrow keys, toggle the BFS hint (`H`), and exit cleanly with `Q` or `ESC` (non-blocking `select.select` handling).
- **Robust validation & safe errors:** Strict integer, boundary, algorithm, self-overwrite, and output-path validation with clear error messages and no raw tracebacks.

## Instructions

### Requirements

- Python `>= 3.10`
- GNU `make`
- Virtual environment support (`python3-venv`)

### Makefile Rules

| Command | Description |
| --- | --- |
| `make install` | Creates `.venv` (if missing) and installs `flake8`, `mypy`, `pytest`, and `build`. |
| `make run` | Runs `a_maze_ing.py` with `config.txt` (override via `make run CONFIG=other.txt`). |
| `make debug` | Launches `a_maze_ing.py` under Python's built-in `pdb` debugger. |
| `make lint` | Runs `flake8 .` and `mypy` with mandatory flags (`--warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs`). |
| `make lint-strict` | Runs `flake8 .` and `mypy --strict`. |
| `make test` | Runs the unit and integration test suite with `pytest -v`. |
| `make build` | Builds the `mazegen` wheel and copies `mazegen-1.0.0-py3-none-any.whl` to the repository root. |
| `make clean` | Removes caches and build artifacts (`__pycache__`, `.mypy_cache`, `.pytest_cache`, `build`, `dist`, `*.egg-info`). |
| `make fclean` | Runs `clean` and removes `.venv`. |
| `make re` | Runs `fclean` followed by `install`. |

### Quick Run

```bash
make install
make run
```

### Interactive Menu

1. **Re-generate a new maze** (displays current seed)
2. **Show/Hide shortest path** (BFS overlay; animated when animation is ON)
3. **Rotate wall color**
4. **Rotate `'42'` pattern color**
5. **Play maze** (`WASD` / Arrow keys, `H` for BFS hint, `Q` or `ESC` to quit)
6. **Toggle animation** (`ON` / `OFF`)
7. **Switch algorithm** (`DFS` → `PRIM` → `KRUSKAL` → `DFS`)
8. **Quit**

## Configuration File (`config.txt`)

Lines starting with `#` and blank lines are ignored. Keys are case-insensitive `KEY=VALUE` pairs.

### Keys

| Key | Required | Format / Rules | Example |
| --- | --- | --- | --- |
| `WIDTH` | Yes | Strictly positive ASCII integer (`1..100`) | `WIDTH=20` |
| `HEIGHT` | Yes | Strictly positive ASCII integer (`1..100`) | `HEIGHT=15` |
| `ENTRY` | Yes | `x,y` within grid bounds, not overlapping `"42"` | `ENTRY=0,0` |
| `EXIT` | Yes | `x,y` within grid bounds, `!= ENTRY`, not overlapping `"42"` | `EXIT=19,14` |
| `OUTPUT_FILE` | Yes | Writable path (cannot resolve to the config file itself) | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Yes | `True` or `False` (case-insensitive) | `PERFECT=True` |
| `SEED` | No | Integer (`0` and negative values allowed; random if omitted) | `SEED=995388632` |
| `ALGORITHM` | No | `DFS`, `PRIM`, or `KRUSKAL` (defaults to `DFS`) | `ALGORITHM=DFS` |

> **Note:** Hard limits (`MAX_WIDTH = 100`, `MAX_HEIGHT = 100`) protect against accidental oversized runs. If a valid maze is wider than the current terminal window, it is still generated and exported, while the UI displays a resize notice instead of wrapping lines.

### Example `config.txt`

```text
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=995388632
# ALGORITHM EX: DFS, PRIM, KRUSKAL
ALGORITHM=DFS
```

### Output File Format & Verification

Each cell is encoded as one uppercase hexadecimal digit (`0`–`F`), where a set bit means a closed wall (`1=North`, `2=East`, `4=South`, `8=West`). After one blank line, the footer contains `ENTRY` (`x,y`), `EXIT` (`x,y`), and the shortest path (`N`, `E`, `S`, `W`).

You can verify any exported maze file with `maze_analyzer.py`:

```bash
python3 maze_analyzer.py maze.txt --min-loops 2 --max-dead-ends 0
```

## Maze Generation Algorithms

- **`DFS` (default) — Iterative Depth-First Search (Recursive Backtracker):**  
  Chosen as the default because it is simple, fast, strictly iterative (avoiding Python recursion limits on large grids), respects the closed `"42"` pattern naturally, and produces classic long, winding corridors.
- **`PRIM` (bonus) — Randomized Prim's:**  
  Expands a frontier of candidate edges outward from `ENTRY` using O(1) swap-and-pop selection, creating short branches and a distinctly radial layout.
- **`KRUSKAL` (bonus) — Randomized Kruskal's (Union-Find):**  
  Shuffles all internal edges between non-pattern cells and merges components using an iterative Disjoint-Set (path compression + union by rank), producing a uniform global growth pattern.

### Imperfect / Braided Mode & Solver

- When `PERFECT=False`, extra passages are opened to create at least 2 independent loops (`_add_extra_passages`) and dead-ends are eliminated (`_undo_dead_ends`) using MRV (minimum remaining values) ordering with retry attempts while checking only local `3x3` neighborhoods (`_has_open_3x3_around`). This keeps generation `O(W * H)` (under ~80 ms even for `100x100`).
- Shortest paths are computed with **Breadth-First Search (`BFS`)**, guaranteeing minimal step length for both perfect and braided mazes.

## Reusable Module (`mazegen`)

The `mazegen` package can be installed independently in any Python `>= 3.10` project:

```bash
pip install ./mazegen-1.0.0-py3-none-any.whl
```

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
solution = gen.solve()
```

For full API details, wall bitmask encoding, and rebuilding instructions, see [`mazegen/README.md`](mazegen/README.md).

## Project Structure

```text
.
├── a_maze_ing.py                  # CLI entry point & interactive menu loop
├── app/
│   ├── __init__.py
│   ├── config.py                  # config.txt parser and validation
│   ├── exporter.py                # Hexadecimal output writer
│   ├── game.py                    # Interactive Play Mode (WASD / Arrows)
│   └── renderer.py                # ANSI renderer, animations, terminal checks
├── mazegen/
│   ├── __init__.py
│   ├── generator.py               # Reusable MazeGenerator (DFS/PRIM/KRUSKAL + BFS)
│   └── README.md                  # Standalone package documentation
├── test/                          # pytest unit & integration tests
├── config.txt                     # Default configuration
├── maze_analyzer.py               # Output coherence & bonus-grade verifier
├── mazegen-1.0.0-py3-none-any.whl # Pre-built reusable wheel
├── Makefile
├── pyproject.toml
├── MANIFEST.in
├── .flake8
└── LICENSE.md
```

## Team & Project Management

### Roles

- **`pgois-wa`** — Full `mazegen` reusable package (generator architecture, `"42"` pattern, BFS shortest-path solver, braiding/dead-end removal, performance optimization, and wheel packaging).
- **`aantela-`** — Application layer & UX (`config.py`, `exporter.py`, `renderer.py`, `game.py`, CLI menu, live animations, terminal-size guards, test suite, and CI).
- **Joint work (`pgois-wa` & `aantela-`)** — Design and implementation of the maze generation algorithms (`DFS`, `PRIM`, `KRUSKAL`), integration between `mazegen` and `app`, and end-to-end validation.

### Planning & Evolution

- **Initial plan:** Build `mazegen` independently from the CLI/rendering layer using a shared wall-bitmask contract (`grid[y][x]` with `NORTH`/`EAST`/`SOUTH`/`WEST`), then integrate both branches via Git.
- **How it evolved:** After integrating both parts, we added `PRIM` and `KRUSKAL` algorithms, live algorithm switching in the menu, animation throttling (`step_stride`) and braiding step callbacks, an `O(W * H)` optimization for `perfect=False` on large grids, MRV dead-end elimination retries, dynamic terminal-size checks, and edge-case hardening across config/exporter/game modules.

### What Worked Well & What Could Be Improved

- **Worked well:** Clean separation between `mazegen` and `app`, strict typing (`mypy --strict`) and CI checks (`flake8`), and thorough `pytest` + `maze_analyzer.py` + seed-fuzzing verification.
- **To improve:** Locking down exact config/CLI contracts (such as required keys and menu numbering) and performance targets for large imperfect grids even earlier in the project.

### Tools Used

- Python 3, `pytest`, `flake8`, `mypy`, `build`/`setuptools`
- Git & GitHub (feature branches + GitHub Actions lint workflow)

## Resources

- [Jamis Buck — Maze Generation Algorithms](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap) (DFS, Prim's, Kruskal's)
- [Wikipedia — Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Wikipedia — Disjoint-set data structure](https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
- [Python Packaging User Guide (`pyproject.toml` & `build`)](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python `shutil.get_terminal_size` & `select` documentation](https://docs.python.org/3/library/)

### Use of AI

AI assistance (Antigravity) was used as a pair-programming tool to review Makefile/gitignore setup, brainstorm and refine the `PRIM` and `KRUSKAL` implementations, identify the `O((W * H)^2)` bottleneck and edge cases (via fuzzing), expand the `pytest` suite (including `maze_analyzer.py` integration tests), and draft documentation. All logic, trade-offs, and final changes were reviewed and tested locally by the authors.
