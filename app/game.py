#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   game.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/14 14:21:01 by aantela-            #+#    #+#            #
#   Updated: 2026/12/15 20:13:24 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

""" Interactive terminal Play mode for A-Maze-ing"""

import select
import sys
import termios
import tty
from mazegen import EAST, NORTH, SOUTH, WEST
from .renderer import (
    CLEAR_LINE,
    clear_screen,
    hide_cursor,
    move_cursor_home,
    render_maze,
    show_cursor,
)

KEY_MOVES: dict[str, tuple[int, int, int]] = {
    "w": (0, -1, NORTH),
    "d": (1, 0, EAST),
    "s": (0, 1, SOUTH),
    "a": (-1, 0, WEST),
}

ARROW_MAP: dict[str, str] = {
    "A": "w",
    "B": "s",
    "C": "d",
    "D": "a",
}


def try_move(
    grid: list[list[int]],
    pos: tuple[int, int],
    key: str,
) -> tuple[int, int]:
    """Attempt to move the player one cell in the requested direction.

    Args:
        grid: 2D list of wall bitmasks (0..15) indexed as grid[y][x].
        pos: Current player coordinate (x, y).
        key: Movement key ('w', 'a', 's', 'd', case-insensitive).

    Returns:
        Updated (x, y) position if passage is open, otherwise unchanged pos.
    """
    if not grid or not grid[0]:
        return pos

    move = KEY_MOVES.get(key.lower())
    if move is None:
        return pos

    dx, dy, wall_bit = move
    x, y = pos
    if not (0 <= y < len(grid) and 0 <= x < len(grid[y])):
        return pos
    if grid[y][x] & wall_bit:
        return pos

    nx = x + dx
    ny = y + dy
    if 0 <= ny < len(grid) and 0 <= nx < len(grid[ny]):
        return (nx, ny)
    return pos


def read_key() -> str:
    """Read a single keypress from stdin (supports WASD and arrow keys).

    Falls back to standard input() when stdin is not an interactive TTY.

    Returns:
        Normalized single-character command string (or 'q' on EOF/interrupt).
    """
    if not sys.stdin.isatty():
        try:
            line = input().strip().lower()
            return line[:1] if line else ""
        except (EOFError, KeyboardInterrupt):
            return "q"

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            ready, _, _ = select.select([fd], [], [], 0.05)
            if not ready:
                return "\x1b"
            ch2 = sys.stdin.read(1)
            if ch2 == "[":
                ready2, _, _ = select.select([fd], [], [], 0.05)
                if ready2:
                    ch3 = sys.stdin.read(1)
                    return ARROW_MAP.get(ch3, "")
            return ""
        return ch
    except (OSError, KeyboardInterrupt):
        return "q"
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def play_maze(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    solution_coords: list[tuple[int, int]],
    pattern_cells: set[tuple[int, int]],
    wall_color_index: int = 0,
    pattern_color_index: int = 0,
) -> None:
    """Run the interactive Play Mode loop until the player wins or quits.

    Args:
        grid: 2D list of wall bitmasks indexed as grid[y][x].
        entry: Starting coordinate (x, y).
        exit_pos: Goal coordinate (x, y).
        solution_coords: Shortest path coordinates for optional BFS hint.
        pattern_cells: Set of (x, y) cells belonging to the '42' pattern.
        wall_color_index: Active wall color palette index.
        pattern_color_index: Active '42' pattern color palette index.
    """
    player_pos = entry
    steps = 0
    show_hint = False
    optimal_steps = max(len(solution_coords) - 1, 0)

    clear_screen()
    hide_cursor()
    try:
        while True:
            move_cursor_home()
            print(
                render_maze(
                    grid=grid,
                    entry=entry,
                    exit_pos=exit_pos,
                    solution_coords=solution_coords,
                    pattern_cells=pattern_cells,
                    show_path=show_hint,
                    wall_color_index=wall_color_index,
                    pattern_color_index=pattern_color_index,
                    player_pos=player_pos,
                )
            )

            if player_pos == exit_pos:
                print(
                    f"\nVictory! Escaped in {steps} steps "
                    f"(shortest path: {optimal_steps} steps).{CLEAR_LINE}"
                )
                print(f"Press any key to return to the menu...{CLEAR_LINE}")
                read_key()
                return

            hint_status = "ON" if show_hint else "OFF"
            print(
                f"\n[Play Mode] Steps: {steps} | Move: WASD / Arrows | "
                f"Hint (H): {hint_status} | Quit: Q{CLEAR_LINE}"
            )

            key = read_key()
            if key in ("q", "Q", "\x03", "\x04", "\x1b"):
                return
            if key in ("h", "H"):
                show_hint = not show_hint
                continue

            next_pos = try_move(grid, player_pos, key)
            if next_pos != player_pos:
                player_pos = next_pos
                steps += 1
    finally:
        show_cursor()
