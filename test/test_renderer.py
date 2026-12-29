"""Unit tests for app.renderer terminal visualization and menu."""

import os

import pytest

from app.renderer import (
    ENTRY_MARK,
    EXIT_MARK,
    PATH_MARK,
    PATTERN_PALETTE,
    PLAYER_MARK,
    WALL_PALETTE,
    fits_terminal,
    format_menu,
    make_animation_callback,
    maze_terminal_size,
    render_maze,
)
from mazegen import MazeGenerator


def test_render_empty_grid() -> None:
    """Verify rendering an empty grid returns an empty string."""
    assert render_maze([], (0, 0), (0, 0)) == ""
    assert render_maze([[]], (0, 0), (0, 0)) == ""


def test_render_dimensions_and_markers() -> None:
    """Verify rendered height and presence of entry, exit, path, and player."""
    width, height = 6, 4
    gen = MazeGenerator(
        width, height, (0, 0), (width - 1, height - 1), perfect=True, seed=42
    )
    gen.generate()
    coords = gen.get_solution_coords()

    no_path = render_maze(
        gen.grid,
        gen.entry,
        gen.exit_pos,
        solution_coords=coords,
        show_path=False,
    )
    assert len(no_path.splitlines()) == 2 * height + 1
    assert ENTRY_MARK in no_path
    assert EXIT_MARK in no_path
    assert PATH_MARK not in no_path
    assert PLAYER_MARK not in no_path

    with_path = render_maze(
        gen.grid,
        gen.entry,
        gen.exit_pos,
        solution_coords=coords,
        show_path=True,
        player_pos=(1, 0),
    )
    assert PATH_MARK in with_path
    assert PLAYER_MARK in with_path


def test_render_pattern_and_palette_wraparound() -> None:
    """Verify '42' pattern cells render and large palette indices wrap safely.
    """
    grid: list[list[int]] = [[15, 15], [15, 15]]
    rendered = render_maze(
        grid=grid,
        entry=(0, 0),
        exit_pos=(1, 1),
        pattern_cells={(1, 0)},
        wall_color_index=99,
        pattern_color_index=99,
    )
    _, expected_wall_ansi = WALL_PALETTE[99 % len(WALL_PALETTE)]
    _, expected_pat_ansi = PATTERN_PALETTE[99 % len(PATTERN_PALETTE)]
    assert expected_wall_ansi in rendered
    assert expected_pat_ansi in rendered


def test_format_menu_reflects_state() -> None:
    """Verify format_menu displays path toggle, palettes, and algorithm."""
    menu_off = format_menu(
        show_path=False, wall_color_index=0, pattern_color_index=0, seed=42
    )
    assert "OFF" in menu_off
    assert WALL_PALETTE[0][0] in menu_off
    assert PATTERN_PALETTE[0][0] in menu_off
    assert "DFS" in menu_off

    menu_prim = format_menu(
        show_path=True,
        wall_color_index=1,
        pattern_color_index=1,
        seed=42,
        algorithm="PRIM",
    )
    assert "ON" in menu_prim
    assert WALL_PALETTE[1][0] in menu_prim
    assert PATTERN_PALETTE[1][0] in menu_prim
    assert "PRIM" in menu_prim

    menu_kruskal = format_menu(
        show_path=False,
        wall_color_index=0,
        pattern_color_index=0,
        seed=42,
        algorithm="KRUSKAL",
    )
    assert "KRUSKAL" in menu_kruskal


def test_maze_terminal_size_and_fits_terminal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify terminal dimension calculation and fits_terminal checks."""
    assert maze_terminal_size(20, 15) == (82, 31)

    monkeypatch.setattr(
        "app.renderer.shutil.get_terminal_size",
        lambda fallback=(80, 24): os.terminal_size((100, 30)),
    )

    fits_w, req, term = fits_terminal(20, 15, check_height=False)
    assert fits_w is True
    assert req == (82, 31)
    assert term == (100, 30)

    assert fits_terminal(20, 15, check_height=True)[0] is False
    assert fits_terminal(30, 10, check_height=False)[0] is False


def test_animation_callback_respects_step_stride(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify make_animation_callback renders only every Nth step."""
    callback = make_animation_callback(
        entry=(0, 0),
        exit_pos=(1, 1),
        delay=0.0,
        step_stride=3,
    )
    grid: list[list[int]] = [[15, 15], [15, 15]]
    for _ in range(9):
        callback(grid, set())

    captured = capsys.readouterr()
    assert captured.out.count("\033[H") == 3
