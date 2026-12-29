"""Unit tests for app.game Play Mode movement logic."""

import pytest

from app.game import try_move
from mazegen import (
    ALGORITHMS,
    ALL_WALLS,
    EAST,
    MazeGenerator,
    NORTH,
    SOUTH,
    WEST,
)


def test_try_move_blocked_by_walls() -> None:
    """Verify player cannot move through closed walls."""
    closed_grid: list[list[int]] = [
        [ALL_WALLS, ALL_WALLS],
        [ALL_WALLS, ALL_WALLS],
    ]
    for key in ("w", "a", "s", "d", "W", "A", "S", "D"):
        assert try_move(closed_grid, (0, 0), key) == (0, 0)


def test_try_move_open_passages_and_case_insensitive() -> None:
    """Verify player moves in all four open directions regardless of case."""
    grid: list[list[int]] = [
        [ALL_WALLS & ~EAST & ~SOUTH, ALL_WALLS & ~WEST],
        [ALL_WALLS & ~NORTH, ALL_WALLS],
    ]
    assert try_move(grid, (0, 0), "d") == (1, 0)
    assert try_move(grid, (1, 0), "A") == (0, 0)
    assert try_move(grid, (0, 0), "S") == (0, 1)
    assert try_move(grid, (0, 1), "W") == (0, 0)


def test_try_move_ignores_invalid_keys_and_bounds() -> None:
    """Verify unknown keys and out-of-bounds open borders do not move."""
    open_grid: list[list[int]] = [[0]]
    assert try_move(open_grid, (0, 0), "x") == (0, 0)
    assert try_move(open_grid, (0, 0), "") == (0, 0)
    assert try_move(open_grid, (0, 0), "w") == (0, 0)
    assert try_move(open_grid, (0, 0), "a") == (0, 0)
    assert try_move(open_grid, (0, 0), "s") == (0, 0)
    assert try_move(open_grid, (0, 0), "d") == (0, 0)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_try_move_follows_bfs_solution_to_exit(algorithm: str) -> None:
    """Verify walking the BFS solution with try_move reaches exit_pos."""
    gen = MazeGenerator(
        10, 8, (0, 0), (9, 7), perfect=True, seed=42, algorithm=algorithm
    )
    gen.generate()

    dir_to_key = {"N": "w", "E": "d", "S": "s", "W": "a"}
    pos = gen.entry
    for step in gen.solution:
        next_pos = try_move(gen.grid, pos, dir_to_key[step])
        assert next_pos != pos
        pos = next_pos

    assert pos == gen.exit_pos


def test_try_move_empty_grid_and_out_of_bounds_pos() -> None:
    """Verify try_move returns unchanged pos on empty grid or invalid pos."""
    assert try_move([], (0, 0), "d") == (0, 0)
    assert try_move([[]], (0, 0), "d") == (0, 0)
    grid: list[list[int]] = [[0, 0], [0, 0]]
    assert try_move(grid, (5, 5), "w") == (5, 5)
    assert try_move(grid, (-1, 0), "d") == (-1, 0)
