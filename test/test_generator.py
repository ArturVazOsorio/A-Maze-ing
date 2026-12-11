"""Unit tests for mazegen.MazeGenerator."""

from collections import deque
from typing import Any

import pytest

from mazegen import MazeGenerator

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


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

    assert all(all(row) for row in gen.visited)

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

    assert connections == width * height - 1

    reachable = _reachable_cells(gen.grid, entry)
    assert len(reachable) == width * height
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
    assert len(reachable) == width * height
    assert not _has_open_3x3(gen.grid)


def test_regenerate_resets_cleanly() -> None:
    """Verify calling generate() multiple times produces valid mazes."""
    gen = MazeGenerator(8, 8, (0, 0), (7, 7), perfect=True, seed=1)
    gen.generate()
    first_grid = [row[:] for row in gen.grid]

    gen.generate()
    assert len(_reachable_cells(gen.grid, (0, 0))) == 64
    assert gen.grid != first_grid
