"""Unit tests for mazegen.MazeGenerator."""

from collections import deque
from typing import Any
from mazegen import EAST, WEST, SOUTH, NORTH, ALL_WALLS
from mazegen import DIRECTIONS

import pytest

from mazegen import ALGORITHMS, MazeGenerator


def reference_bfs(generator: MazeGenerator) -> str:
    start = generator.entry
    exit_pos = generator.exit_pos
    grid = generator.grid

    queue = deque([start])
    visited = {start}

    previous_cell = {}

    while queue:
        x, y = queue.popleft()

        if (x, y) == exit_pos:
            break

        for dx, dy, wall, opposite_wall, direction in DIRECTIONS:
            nx = x + dx
            ny = y + dy

            if not (0 <= nx < generator.width):
                continue

            if not (0 <= ny < generator.height):
                continue

            if (nx, ny) in visited:
                continue

            if grid[y][x] & wall:
                continue

            visited.add((nx, ny))
            previous_cell[(nx, ny)] = ((x, y), direction)
            queue.append((nx, ny))

    if exit_pos not in visited:
        raise ValueError("No path found")

    path = []
    current = exit_pos

    while current != start:
        previous, direction = previous_cell[current]
        path.append(direction)
        current = previous

    path.reverse()

    return "".join(path)


def _has_open_3x3(grid: list[list[int]]) -> bool:
    """Return True if any 3x3 subgrid has zero internal walls."""
    height = len(grid)
    width = len(grid[0])
    for y in range(height - 2):
        for x in range(width - 2):
            open_block = True
            for dy in range(3):
                for dx in range(3):
                    cell = grid[y + dy][x + dx]
                    if dx < 2 and (cell & EAST):
                        open_block = False
                    if dy < 2 and (cell & SOUTH):
                        open_block = False
            if open_block:
                return True
    return False


def _reachable_cells(
    grid: list[list[int]], start: tuple[int, int]
) -> set[tuple[int, int]]:
    """Return all cells reachable from start following open walls via BFS."""
    height = len(grid)
    width = len(grid[0])
    visited: set[tuple[int, int]] = {start}
    queue: deque[tuple[int, int]] = deque([start])

    while queue:
        x, y = queue.popleft()
        cell = grid[y][x]
        moves = (
            (0, -1, NORTH),
            (1, 0, EAST),
            (0, 1, SOUTH),
            (-1, 0, WEST),
        )
        for dx, dy, wall in moves:
            if not (cell & wall):
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny))
    return visited


@pytest.mark.parametrize(
    "args",
    [
        (0, 5, (0, 0), (4, 4), False, None),
        (5, -1, (0, 0), (4, 4), False, None),
        ("5", 5, (0, 0), (4, 4), False, None),
        (5, 5, (0, 0), (5, 4), False, None),
        (5, 5, (-1, 0), (4, 4), False, None),
        (5, 5, (0, 0), (0, 0), False, None),
        (5, 5, (0, 0, 0), (4, 4), False, None),
        (5, 5, (0.0, 0), (4, 4), False, None),
        (5, 5, (0, 0), (4, 4), "yes", None),
        (5, 5, (0, 0), (4, 4), False, "42"),
    ],
)
def test_invalid_inputs(args: tuple[Any, ...]) -> None:
    """Verify invalid constructor parameters raise TypeError or ValueError."""
    with pytest.raises((TypeError, ValueError)):
        MazeGenerator(*args)


def test_outer_borders_and_cell_range() -> None:
    """Verify all outer borders stay closed and cell values stay in 0..15."""
    width, height = 12, 9
    gen = MazeGenerator(
        width, height, (0, 0), (width - 1, height - 1), perfect=True, seed=42
    )
    gen.generate()

    for y in range(height):
        for x in range(width):
            cell = gen.grid[y][x]
            assert 0 <= cell <= 15
            if y == 0:
                assert cell & NORTH, f"Open north border at ({x}, {y})"
            if y == height - 1:
                assert cell & SOUTH, f"Open south border at ({x}, {y})"
            if x == 0:
                assert cell & WEST, f"Open west border at ({x}, {y})"
            if x == width - 1:
                assert cell & EAST, f"Open east border at ({x}, {y})"


def test_perfect_maze_structure_and_connectivity() -> None:
    """Verify wall symmetry, V-1 edges, full reachability, and no 3x3 open."""
    width, height = 10, 8
    entry = (0, 0)
    exit_pos = (width - 1, height - 1)
    gen = MazeGenerator(
        width, height, entry, exit_pos, perfect=True, seed=123
    )
    gen.generate()

    for y in range(height):
        for x in range(width):
            if (x, y) not in gen.pattern_cells:
                assert gen.visited[y][x], (
                    f"Cell ({x}, {y}) was not visited"
                )

    connections = 0
    for y in range(height):
        for x in range(width):
            cell = gen.grid[y][x]
            if x < width - 1:
                east_open = not (cell & EAST)
                west_open = not (gen.grid[y][x + 1] & WEST)
                assert east_open == west_open
                if east_open:
                    connections += 1
            if y < height - 1:
                south_open = not (cell & SOUTH)
                north_open = not (gen.grid[y + 1][x] & NORTH)
                assert south_open == north_open
                if south_open:
                    connections += 1

    vertices = width * height - len(gen.pattern_cells)

    assert connections == vertices - 1

    reachable = _reachable_cells(gen.grid, entry)
    assert len(reachable) == vertices
    assert exit_pos in reachable
    assert not _has_open_3x3(gen.grid)


def test_seed_reproducibility() -> None:
    """Verify identical seeds reproduce the exact same maze grid."""
    gen_a = MazeGenerator(10, 10, (0, 0), (9, 9), perfect=True, seed=99)
    gen_b = MazeGenerator(10, 10, (0, 0), (9, 9), perfect=True, seed=99)
    gen_c = MazeGenerator(10, 10, (0, 0), (9, 9), perfect=True, seed=100)

    gen_a.generate()
    gen_b.generate()
    gen_c.generate()

    assert gen_a.grid == gen_b.grid
    assert gen_a.grid != gen_c.grid


def test_large_maze_no_recursion_error() -> None:
    """Verify iterative DFS handles large grids (50x50) without crashing."""
    width, height = 50, 50
    gen = MazeGenerator(
        width, height, (0, 0), (width - 1, height - 1), perfect=True, seed=7
    )
    gen.generate()

    reachable = _reachable_cells(gen.grid, (0, 0))
    expected_cells = width * height - len(gen.pattern_cells)

    assert len(reachable) == expected_cells
    assert not _has_open_3x3(gen.grid)


def test_regenerate_resets_cleanly() -> None:
    """Verify calling generate() multiple times produces valid mazes."""
    gen = MazeGenerator(8, 8, (0, 0), (7, 7), perfect=True, seed=1)
    gen.generate()
    first_grid = [row[:] for row in gen.grid]

    gen.generate()
    assert len(_reachable_cells(gen.grid, (0, 0))) == 64
    assert gen.grid != first_grid


def test_pattern() -> None:
    generator = MazeGenerator(15, 15)
    pattern_cells = generator._get_42_pattern()

    for y in range(generator.height):
        for x in range(generator.width):
            if (x, y) in pattern_cells:
                print("#", end=" ")
            else:
                print(".", end=" ")
        print()


def test_pattern_dimensions() -> None:
    # Pattern should not fit.
    small_maze = MazeGenerator(8, 6)
    assert small_maze._get_42_pattern() == set()
    print("[PASS] Pattern correctly omitted for 8x6 maze")

    # Pattern should fit at the minimum dimensions.
    minimum_maze = MazeGenerator(9, 7)
    assert minimum_maze._get_42_pattern()
    print("[PASS] Pattern correctly generated for 9x7 maze")

    # Pattern should also fit in larger mazes.
    large_maze = MazeGenerator(20, 15)
    assert large_maze._get_42_pattern()
    print("[PASS] Pattern correctly generated for 20x15 maze")


def test_pattern_collision() -> None:
    generator = MazeGenerator(15, 15)
    pattern_cells = generator._get_42_pattern()

    pattern_cell = next(iter(pattern_cells))
    generator.entry = pattern_cell

    try:
        generator.generate()
        assert False, "Expected ValueError for entry collision"
    except ValueError:
        print("[PASS] Entry collision correctly rejected")


def test_exit_pattern_collision() -> None:
    generator = MazeGenerator(15, 15)
    pattern_cells = generator._get_42_pattern()

    pattern_cell = next(iter(pattern_cells))
    generator.exit_pos = pattern_cell

    with pytest.raises(ValueError):
        generator.generate()

    print("[PASS] Exit collision correctly rejected")


def test_pattern_connectivity() -> None:
    dimensions = [
        (9, 7),
        (15, 15),
        (20, 15),
    ]

    for width, height in dimensions:
        generator = MazeGenerator(
            width,
            height,
            entry=(0, 0),
            seed=42,
        )

        generator.generate()

        for y in range(height):
            for x in range(width):
                if (x, y) not in generator.pattern_cells:
                    assert generator.visited[y][x], (
                        f"Cell ({x}, {y}) was not visited "
                        f"in a {width}x{height} maze"
                    )

        print(
            f"[PASS] All non-pattern cells reachable "
            f"in {width}x{height} maze"
        )


def test_wall_consistency() -> None:
    generator = MazeGenerator(15, 15, seed=42)
    grid = generator.generate()

    for y in range(generator.height):
        for x in range(generator.width):

            # Check the wall shared with the cell to the east.
            if x + 1 < generator.width:
                east_wall = bool(grid[y][x] & EAST)
                west_wall = bool(grid[y][x + 1] & WEST)

                assert east_wall == west_wall, (
                    f"Wall mismatch between ({x}, {y}) "
                    f"and ({x + 1}, {y})"
                )

            # Check the wall shared with the cell to the south.
            if y + 1 < generator.height:
                south_wall = bool(grid[y][x] & SOUTH)
                north_wall = bool(grid[y + 1][x] & NORTH)

                assert south_wall == north_wall, (
                    f"Wall mismatch between ({x}, {y}) "
                    f"and ({x}, {y + 1})"
                )

    print("[PASS] All internal walls are consistent")


def test_external_walls() -> None:
    generator = MazeGenerator(15, 15, seed=42)
    grid = generator.generate()

    # Check left and right boundaries.
    for y in range(generator.height):
        assert grid[y][0] & WEST
        assert grid[y][generator.width - 1] & EAST

    # Check top and bottom boundaries.
    for x in range(generator.width):
        assert grid[0][x] & NORTH
        assert grid[generator.height - 1][x] & SOUTH

    print("[PASS] All external boundaries remain closed")


def test_pattern_walls() -> None:
    generator = MazeGenerator(15, 15, seed=42)
    grid = generator.generate()

    for x, y in generator.pattern_cells:
        assert grid[y][x] == ALL_WALLS, (
            f"Pattern cell ({x}, {y}) has an open wall"
        )

    print("[PASS] All 42 pattern cells remain completely closed")


def test_if_perfect_maze() -> None:
    generator = MazeGenerator(15, 15, perfect=True, seed=42)
    grid = generator.generate()

    # Count all traversable cells.
    vertices = 0

    for y in range(generator.height):
        for x in range(generator.width):
            if (x, y) not in generator.pattern_cells:
                vertices += 1

    # Count all open internal passages.
    edges = 0

    for y in range(generator.height):
        for x in range(generator.width):
            if (x, y) in generator.pattern_cells:
                continue

            # Check the eastern passage.
            if x + 1 < generator.width:
                if not (grid[y][x] & EAST):
                    edges += 1

            # Check the southern passage.
            if y + 1 < generator.height:
                if not (grid[y][x] & SOUTH):
                    edges += 1

    assert edges == vertices - 1, (
        f"Expected {vertices - 1} passages, found {edges}"
    )

    print(
        f"[PASS] Perfect maze: {vertices} cells, "
        f"{edges} passages, no cycles"
    )


def test_solver_valid_path() -> None:
    generator = MazeGenerator(
        15,
        15,
        entry=(0, 0),
        exit_pos=(14, 14),
        perfect=True,
        seed=42,
    )

    generator.generate()

    # Get the solution as a sequence of directions.
    solution = generator.solve()

    # Verify that only valid directions are returned.
    assert all(direction in "NESW" for direction in solution)

    # Get the coordinates visited by the solution.
    coordinates = generator.get_solution_coords()

    # The solution must start at the entry and end at the exit.
    assert coordinates[0] == generator.entry
    assert coordinates[-1] == generator.exit_pos

    # Each movement must correspond to exactly one direction.
    assert len(coordinates) == len(solution) + 1

    print(
        f"[PASS] Solver found a valid path of "
        f"{len(solution)} steps"
    )


def test_solver_respects_walls() -> None:
    generator = MazeGenerator(
        15,
        15,
        entry=(0, 0),
        exit_pos=(14, 14),
        perfect=True,
        seed=42,
    )

    grid = generator.generate()
    coordinates = generator.get_solution_coords()

    for index in range(len(coordinates) - 1):
        x, y = coordinates[index]
        next_x, next_y = coordinates[index + 1]

        dx = next_x - x
        dy = next_y - y

        if dx == 0 and dy == -1:
            wall = NORTH
        elif dx == 1 and dy == 0:
            wall = EAST
        elif dx == 0 and dy == 1:
            wall = SOUTH
        elif dx == -1 and dy == 0:
            wall = WEST
        else:
            assert False, (
                f"Invalid movement from ({x}, {y}) "
                f"to ({next_x}, {next_y})"
            )

        assert not (grid[y][x] & wall), (
            f"Solution crosses a closed wall at ({x}, {y})"
        )

    print("[PASS] Every solution movement follows an open passage")


def test_solver_shortest_path() -> None:
    generator = MazeGenerator(
        15,
        15,
        entry=(0, 0),
        exit_pos=(14, 14),
        perfect=True,
        seed=42,
    )

    generator.generate()

    actual_solution = generator.solve()
    reference_solution = reference_bfs(generator)

    assert len(actual_solution) == len(reference_solution), (
        f"Expected shortest path length {len(reference_solution)}, "
        f"got {len(actual_solution)}"
    )

    print(
        f"[PASS] BFS shortest path verified: "
        f"{len(actual_solution)} steps"
    )


def test_multiple_configurations() -> None:
    configurations = [
        (9, 7, (0, 0), (8, 6), 42),
        (15, 15, (0, 0), (14, 14), 123),
        (20, 12, (0, 11), (19, 0), 999),
        (25, 20, (12, 0), (12, 19), 7),
    ]

    for width, height, entry, exit_pos, seed in configurations:
        generator = MazeGenerator(
            width,
            height,
            entry=entry,
            exit_pos=exit_pos,
            perfect=True,
            seed=seed,
        )

        generator.generate()

        # Verify that every non-pattern cell is reachable.
        for y in range(height):
            for x in range(width):
                if (x, y) not in generator.pattern_cells:
                    assert generator.visited[y][x], (
                        f"Unreachable cell ({x}, {y}) "
                        f"in {width}x{height} maze"
                    )

        # Compare the actual solver against independent BFS.
        actual_solution = generator.solve()
        reference_solution = reference_bfs(generator)

        assert len(actual_solution) == len(reference_solution), (
            f"Shortest path mismatch in {width}x{height} maze"
        )

        # Verify that the solution reaches the correct exit.
        coordinates = generator.get_solution_coords()

        assert coordinates[0] == entry
        assert coordinates[-1] == exit_pos

        print(
            f"[PASS] {width}x{height}, seed={seed}, "
            f"path={len(actual_solution)} steps"
        )


def test_generated_seed_replicates_maze() -> None:
    """Verify auto-generated and regenerated seeds replicate exact mazes."""
    gen = MazeGenerator(10, 8, (0, 0), (9, 7), perfect=True, seed=None)
    gen.generate()
    first_seed = gen.seed
    first_grid = [row[:] for row in gen.grid]

    assert isinstance(first_seed, int)
    replica_1 = MazeGenerator(
        10, 8, (0, 0), (9, 7), perfect=True, seed=first_seed
    )
    replica_1.generate()
    assert replica_1.grid == first_grid

    gen.generate()
    second_seed = gen.seed
    second_grid = [row[:] for row in gen.grid]

    assert isinstance(second_seed, int)
    assert second_seed != first_seed
    replica_2 = MazeGenerator(
        10, 8, (0, 0), (9, 7), perfect=True, seed=second_seed
    )
    replica_2.generate()
    assert replica_2.grid == second_grid


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize(("width", "height"), [(12, 9), (15, 15)])
def test_all_algorithms_perfect_structure(
    algorithm: str, width: int, height: int
) -> None:
    """Verify DFS, PRIM, and KRUSKAL build valid perfect mazes with '42'."""
    entry = (0, 0)
    exit_pos = (width - 1, height - 1)
    gen = MazeGenerator(
        width,
        height,
        entry=entry,
        exit_pos=exit_pos,
        perfect=True,
        seed=42,
        algorithm=algorithm,
    )
    gen.generate()

    connections = 0
    for y in range(height):
        for x in range(width):
            cell = gen.grid[y][x]
            assert 0 <= cell <= 15
            if y == 0:
                assert cell & NORTH
            if y == height - 1:
                assert cell & SOUTH
            if x == 0:
                assert cell & WEST
            if x == width - 1:
                assert cell & EAST
            if (x, y) in gen.pattern_cells:
                assert cell == ALL_WALLS
            else:
                assert gen.visited[y][x]
            if x + 1 < width:
                east_open = not (cell & EAST)
                west_open = not (gen.grid[y][x + 1] & WEST)
                assert east_open == west_open
                if east_open:
                    connections += 1
            if y + 1 < height:
                south_open = not (cell & SOUTH)
                north_open = not (gen.grid[y + 1][x] & NORTH)
                assert south_open == north_open
                if south_open:
                    connections += 1

    vertices = width * height - len(gen.pattern_cells)
    assert connections == vertices - 1
    reachable = _reachable_cells(gen.grid, entry)
    assert len(reachable) == vertices
    assert exit_pos in reachable
    assert not _has_open_3x3(gen.grid)
    assert len(gen.solve()) == len(reference_bfs(gen))


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_all_algorithms_seed_reproducibility(algorithm: str) -> None:
    """Verify identical seeds produce identical grids for each algorithm."""
    gen_a = MazeGenerator(
        15, 15, (0, 0), (14, 14), perfect=True, seed=99, algorithm=algorithm
    )
    gen_b = MazeGenerator(
        15, 15, (0, 0), (14, 14), perfect=True, seed=99, algorithm=algorithm
    )
    gen_c = MazeGenerator(
        15, 15, (0, 0), (14, 14), perfect=True, seed=100, algorithm=algorithm
    )

    gen_a.generate()
    gen_b.generate()
    gen_c.generate()

    assert gen_a.grid == gen_b.grid
    assert gen_a.grid != gen_c.grid


def test_algorithms_produce_distinct_grids() -> None:
    """Verify DFS, PRIM, and KRUSKAL generate different mazes for same seed."""
    grids: dict[str, list[list[int]]] = {}
    for algo in ALGORITHMS:
        gen = MazeGenerator(
            15, 15, (0, 0), (14, 14), perfect=True, seed=42, algorithm=algo
        )
        gen.generate()
        grids[algo] = gen.grid

    assert grids["DFS"] != grids["PRIM"]
    assert grids["DFS"] != grids["KRUSKAL"]
    assert grids["PRIM"] != grids["KRUSKAL"]


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_all_algorithms_on_step_count(algorithm: str) -> None:
    """Verify on_step callback runs exactly V - 1 times for each algorithm."""
    calls = 0

    def _on_step(
        _grid: list[list[int]], _pattern: set[tuple[int, int]]
    ) -> None:
        nonlocal calls
        calls += 1

    gen = MazeGenerator(
        12, 9, (0, 0), (11, 8), perfect=True, seed=42, algorithm=algorithm
    )
    gen.generate(on_step=_on_step)

    vertices = 12 * 9 - len(gen.pattern_cells)
    assert calls == vertices - 1


@pytest.mark.parametrize("algorithm", ["PRIM", "KRUSKAL"])
def test_prim_and_kruskal_imperfect(algorithm: str) -> None:
    """Verify imperfect PRIM and KRUSKAL mazes add loops and stay valid."""
    width, height = 15, 15
    gen = MazeGenerator(
        width,
        height,
        (0, 0),
        (width - 1, height - 1),
        perfect=False,
        seed=42,
        algorithm=algorithm,
    )
    gen.generate()

    edges = 0
    for y in range(height):
        for x in range(width):
            cell = gen.grid[y][x]
            if x + 1 < width and not (cell & EAST):
                edges += 1
            if y + 1 < height and not (cell & SOUTH):
                edges += 1

    vertices = width * height - len(gen.pattern_cells)
    assert edges > vertices - 1
    assert len(_reachable_cells(gen.grid, (0, 0))) == vertices
    assert not _has_open_3x3(gen.grid)
    assert len(gen.solve()) == len(reference_bfs(gen))


@pytest.mark.parametrize("algorithm", ["PRIM", "KRUSKAL"])
def test_prim_and_kruskal_large_maze(algorithm: str) -> None:
    """Verify 50x50 PRIM and KRUSKAL mazes run without recursion errors."""
    width, height = 50, 50
    gen = MazeGenerator(
        width,
        height,
        (0, 0),
        (width - 1, height - 1),
        perfect=True,
        seed=7,
        algorithm=algorithm,
    )
    gen.generate()

    vertices = width * height - len(gen.pattern_cells)
    assert len(_reachable_cells(gen.grid, (0, 0))) == vertices
    assert not _has_open_3x3(gen.grid)


def test_algorithm_validation_and_normalization() -> None:
    """Verify algorithm type/value checks and case normalization."""
    assert MazeGenerator(5, 5, algorithm="prim").algorithm == "PRIM"
    assert MazeGenerator(5, 5, algorithm="kruskal").algorithm == "KRUSKAL"

    with pytest.raises(TypeError):
        MazeGenerator(5, 5, algorithm=123)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        MazeGenerator(5, 5, algorithm="INVALID")

    gen = MazeGenerator(5, 5)
    gen.algorithm = "UNKNOWN"
    with pytest.raises(ValueError):
        gen.generate()


def test_imperfect_minimum_loop_threshold() -> None:
    """Verify 3x2 imperfect creates 2 loops and 2x2 imperfect raises error."""
    gen_3x2 = MazeGenerator(3, 2, (0, 0), (2, 1), perfect=False, seed=42)
    gen_3x2.generate()
    assert len(gen_3x2.solve()) == len(reference_bfs(gen_3x2))

    gen_2x2 = MazeGenerator(2, 2, (0, 0), (1, 1), perfect=False, seed=42)
    with pytest.raises(ValueError):
        gen_2x2.generate()


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_imperfect_on_step_includes_braiding(algorithm: str) -> None:
    """Verify on_step runs for carved walls, loops, and dead-end removal."""
    calls = 0

    def _on_step(
        _grid: list[list[int]], _pattern: set[tuple[int, int]]
    ) -> None:
        nonlocal calls
        calls += 1

    width, height = 12, 9
    gen = MazeGenerator(
        width, height, (0, 0), (11, 8), perfect=False, seed=42,
        algorithm=algorithm,
    )
    gen.generate(on_step=_on_step)

    open_edges = 0
    for y in range(height):
        for x in range(width):
            cell = gen.grid[y][x]
            if x + 1 < width and not (cell & EAST):
                open_edges += 1
            if y + 1 < height and not (cell & SOUTH):
                open_edges += 1

    vertices = width * height - len(gen.pattern_cells)
    assert calls > vertices - 1
    assert calls == open_edges


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_large_imperfect_maze_fast_and_valid(algorithm: str) -> None:
    """Verify 50x50 imperfect mazes stay valid and connected."""
    width, height = 50, 50
    gen = MazeGenerator(
        width,
        height,
        (0, 0),
        (width - 1, height - 1),
        perfect=False,
        seed=42,
        algorithm=algorithm,
    )
    gen.generate()

    vertices = width * height - len(gen.pattern_cells)
    assert not _has_open_3x3(gen.grid)
    assert len(_reachable_cells(gen.grid, (0, 0))) == vertices
    assert len(gen.solve()) == len(reference_bfs(gen))


@pytest.mark.parametrize(
    ("width", "height", "algorithm", "seed"),
    [
        (15, 15, "KRUSKAL", 59),
        (20, 15, "PRIM", 173),
        (10, 8, "KRUSKAL", 11),
        (10, 7, "PRIM", 18),
        (3, 3, "PRIM", 3),
        (3, 4, "KRUSKAL", 6),
        (4, 4, "PRIM", 12),
    ],
)
def test_imperfect_hard_seeds_and_small_grids(
    width: int, height: int, algorithm: str, seed: int
) -> None:
    """Verify previously failing seeds and small grids succeed cleanly."""
    gen = MazeGenerator(
        width,
        height,
        (0, 0),
        (width - 1, height - 1),
        perfect=False,
        seed=seed,
        algorithm=algorithm,
    )
    gen.generate()

    vertices = width * height - len(gen.pattern_cells)
    assert not _has_open_3x3(gen.grid)
    assert len(_reachable_cells(gen.grid, (0, 0))) == vertices
    assert len(gen.solve()) == len(reference_bfs(gen))
    if width >= 10:
        assert gen._get_dead_ends() == []


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize("seed", [0, -42])
def test_seed_zero_and_negative_reproducibility(
    algorithm: str, seed: int
) -> None:
    """Verify seed=0 and negative seeds reproduce identical mazes."""
    gen_a = MazeGenerator(
        12, 9, (0, 0), (11, 8), perfect=True, seed=seed, algorithm=algorithm
    )
    gen_b = MazeGenerator(
        12, 9, (0, 0), (11, 8), perfect=True, seed=seed, algorithm=algorithm
    )
    gen_a.generate()
    gen_b.generate()

    assert gen_a.seed == seed
    assert gen_a.grid == gen_b.grid


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize(("width", "height"), [(1, 10), (10, 1)])
def test_narrow_corridor_grids(
    algorithm: str, width: int, height: int
) -> None:
    """Verify 1xN and Nx1 work when perfect and fail cleanly otherwise."""
    perfect_gen = MazeGenerator(
        width,
        height,
        (0, 0),
        (width - 1, height - 1),
        perfect=True,
        seed=42,
        algorithm=algorithm,
    )
    perfect_gen.generate()
    assert len(perfect_gen.solve()) == max(width, height) - 1

    imperfect_gen = MazeGenerator(
        width,
        height,
        (0, 0),
        (width - 1, height - 1),
        perfect=False,
        seed=42,
        algorithm=algorithm,
    )
    with pytest.raises(ValueError):
        imperfect_gen.generate()


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize(
    ("entry", "exit_pos"),
    [
        ((8, 6), (0, 0)),
        ((0, 0), (1, 0)),
        ((4, 3), (6, 2)),
    ],
)
def test_reversed_adjacent_and_pattern_pocket_entry_exit(
    algorithm: str,
    perfect: bool,
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
) -> None:
    """Verify reversed, adjacent, and 42-pocket entry/exit pairs on 9x7."""
    gen = MazeGenerator(
        9,
        7,
        entry=entry,
        exit_pos=exit_pos,
        perfect=perfect,
        seed=42,
        algorithm=algorithm,
    )
    gen.generate()

    assert not _has_open_3x3(gen.grid)
    assert len(gen.solve()) == len(reference_bfs(gen))
