#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   renderer.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/14 13:11:41 by aantela-            #+#    #+#            #
#   Updated: 2026/12/29 14:46:12 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from mazegen import EAST, NORTH, SOUTH, WEST
from collections.abc import Callable
import shutil
import time

RESET = "\033[0m"
CLEAN_SCREEN = "\033[2J\033[H"

CURSOR_HOME = "\033[H"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR_LINE = "\033[K"

COLOR_ENTRY = "\033[1;30;48;5;46m"   # Símbolo preto em fundo verde neon
COLOR_EXIT = "\033[1;97;48;5;196m"   # Símbolo branco em fundo vermelho vivo
COLOR_PATH = "\033[38;5;226m"        # Caminho amarelo ouro (sem fundo)
COLOR_PLAYER = "\033[1;30;48;5;51m"  # Símbolo preto em fundo ciano elétrico

BLOCK = "██"
PATTERN_BLOCK = "▓▓"
EMPTY = "  "
PATH_MARK = "▓▓"
ENTRY_MARK = "  "
EXIT_MARK = "  "
PLAYER_MARK = "● "


WALL_PALETTE: tuple[tuple[str, str], ...] = (
    ("Ice White", "\033[38;5;255m"),
    ("Royal Blue", "\033[38;5;33m"),
    ("Electric Purple", "\033[38;5;135m"),
    ("Sunset Orange", "\033[38;5;208m"),
    ("Hot Pink", "\033[38;5;205m"),
    ("Emerald", "\033[38;5;42m"),
    ("Slate Gray", "\033[38;5;245m"),
)

PATTERN_PALETTE: tuple[tuple[str, str], ...] = (
    ("Gold", "\033[38;5;220m"),
    ("Hot Pink", "\033[38;5;205m"),
    ("Neon Cyan", "\033[38;5;51m"),
    ("Lime", "\033[38;5;118m"),
    ("Coral", "\033[38;5;203m"),
    ("Violet", "\033[38;5;141m"),
)


def clear_screen() -> None:
    """Clear the terminal screen and move the cursor to the top-left corner."""
    print(CLEAN_SCREEN, end="", flush=True)


def move_cursor_home() -> None:
    """Move cursor to top-left corner without clearing (avoids flicker)."""
    print(CURSOR_HOME, end="", flush=True)


def hide_cursor() -> None:
    """Hide the terminal cursor during animations and Play Mode."""
    print(HIDE_CURSOR, end="", flush=True)


def show_cursor() -> None:
    """Restore the terminal cursor visibility."""
    print(SHOW_CURSOR, end="", flush=True)


def maze_terminal_size(width: int, height: int) -> tuple[int, int]:
    """Return (columns, lines) needed to render a width x height maze."""
    return (4 * width + 2, 2 * height + 1)


def fits_terminal(
    width: int,
    height: int,
    check_height: bool = False,
) -> tuple[bool, tuple[int, int], tuple[int, int]]:
    """Check whether a rendered maze fits in the current terminal.

    Returns:
        Tuple of (fits, (needed_cols, needed_rows), (term_cols, term_rows)).
    """
    needed_cols, needed_rows = maze_terminal_size(width, height)
    term = shutil.get_terminal_size(fallback=(80, 24))
    fits = needed_cols <= term.columns and (
        not check_height or needed_rows <= term.lines
    )
    return (fits, (needed_cols, needed_rows), (term.columns, term.lines))


def _build_canvas(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    solution_coords: list[tuple[int, int]],
    pattern_cells: set[tuple[int, int]],
    show_path: bool,
    player_pos: tuple[int, int] | None,
) -> list[list[str]]:
    """ Build a 2D token canvas of size (2*H + 1) x (2*W + 1).

    Tokens:
        'W' = wall, ' ' = open passage, 'E' = entry, 'X' = exit,
        'P' = solution path, '4' = 42 pattern cell, '@' = player.
    """
    height = len(grid)
    width = len(grid[0])
    canvas: list[list[str]] = [
        ["W" for _ in range(2 * width + 1)]
        for _ in range(2 * height + 1)
    ]

    for y in range(height):
        for x in range(width):
            c_x = 2 * x + 1
            c_y = 2 * y + 1
            cell = grid[y][x]

            if (x, y) in pattern_cells:
                canvas[c_y][c_x] = "4"
                if (x + 1, y) in pattern_cells:
                    canvas[c_y][c_x + 1] = "4"
                if (x, y + 1) in pattern_cells:
                    canvas[c_y + 1][c_x] = "4"
                continue

            canvas[c_y][c_x] = " "
            if not (cell & NORTH):
                canvas[c_y - 1][c_x] = " "
            if not (cell & SOUTH):
                canvas[c_y + 1][c_x] = " "
            if not (cell & WEST):
                canvas[c_y][c_x - 1] = " "
            if not (cell & EAST):
                canvas[c_y][c_x + 1] = " "

    if show_path and solution_coords:
        for idx, (p_x, p_y) in enumerate(solution_coords):
            canvas[2 * p_y + 1][2 * p_x + 1] = "P"
            if idx + 1 < len(solution_coords):
                n_x, n_y = solution_coords[idx + 1]
                canvas[p_y + n_y + 1][p_x + n_x + 1] = "P"

    e_x, e_y = entry
    x_x, x_y = exit_pos
    canvas[2 * e_y + 1][2 * e_x + 1] = "E"
    canvas[2 * x_y + 1][2 * x_x + 1] = "X"

    if player_pos is not None:
        px, py = player_pos
        canvas[2 * py + 1][2 * px + 1] = "@"

    return canvas


def render_maze(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    solution_coords: list[tuple[int, int]] | None = None,
    pattern_cells: set[tuple[int, int]] | None = None,
    show_path: bool = False,
    wall_color_index: int = 0,
    pattern_color_index: int = 0,
    player_pos: tuple[int, int] | None = None,
) -> str:
    """Render a maze grid as a colored Unicode/ANSI string for the terminal.
    Args:
        grid: 2D list of wall bitmasks (0..15) indexed as grid[y][x].
        entry: Entry coordinate (x, y).
        exit_pos: Exit coordinate (x, y).
        solution_coords: Ordered list of (x, y) cells along the shortest path.
        pattern_cells: Set of (x, y) coordinates belonging to the '42' pattern.
        show_path: Whether to overlay the shortest path.
        wall_color_index: Index into WALL_PALETTE for wall coloring.
        pattern_color_index: Index into PATTERN_PALETTE for '42' coloring.
        player_pos: Optional current player position (x, y) for Play Mode.
    Returns:
        Multi-line ANSI-colored string ready to print to the terminal.
    """
    if not grid or not grid[0]:
        return ""

    coords = solution_coords if solution_coords is not None else []
    pattern = pattern_cells if pattern_cells is not None else set()
    _, wall_ansi = WALL_PALETTE[wall_color_index % len(WALL_PALETTE)]
    _, pattern_ansi = PATTERN_PALETTE[
        pattern_color_index % len(PATTERN_PALETTE)
    ]

    token_map: dict[str, str] = {
        "W": f"{wall_ansi}{BLOCK}{RESET}",
        " ": EMPTY,
        "E": f"{COLOR_ENTRY}{ENTRY_MARK}{RESET}",
        "X": f"{COLOR_EXIT}{EXIT_MARK}{RESET}",
        "P": f"{COLOR_PATH}{PATH_MARK}{RESET}",
        "4": f"{pattern_ansi}{PATTERN_BLOCK}{RESET}",
        "@": f"{COLOR_PLAYER}{PLAYER_MARK}{RESET}"
    }

    canvas = _build_canvas(
        grid=grid,
        entry=entry,
        exit_pos=exit_pos,
        solution_coords=coords,
        pattern_cells=pattern,
        show_path=show_path,
        player_pos=player_pos,
    )
    return "\n".join(
        "".join(token_map[token] for token in row) for row in canvas
    )


def make_animation_callback(
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    wall_color_index: int = 0,
    pattern_color_index: int = 0,
    delay: float = 0.02,
    step_stride: int = 1,
) -> Callable[[list[list[int]], set[tuple[int, int]]], None]:
    """Create a flicker-free frame callback for live maze generation."""
    stride = max(1, step_stride)
    step_count = 0

    def _on_step(
        current_grid: list[list[int]],
        current_pattern: set[tuple[int, int]],
    ) -> None:
        nonlocal step_count
        step_count += 1
        if step_count % stride != 0:
            return
        frame = render_maze(
            grid=current_grid,
            entry=entry,
            exit_pos=exit_pos,
            pattern_cells=current_pattern,
            show_path=False,
            wall_color_index=wall_color_index,
            pattern_color_index=pattern_color_index,
        )
        print(f"{CURSOR_HOME}{frame}", end="", flush=True)
        if delay > 0:
            time.sleep(delay)

    return _on_step


def animate_solution(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    solution_coords: list[tuple[int, int]],
    pattern_cells: set[tuple[int, int]],
    wall_color_index: int = 0,
    pattern_color_index: int = 0,
    delay: float = 0.02,
) -> None:
    """Animate the BFS shortest path growing step by step without flicker."""
    total = len(solution_coords)
    if total == 0:
        return

    stride = max(1, total // 60)
    steps = list(range(stride, total, stride))
    if not steps or steps[-1] != total:
        steps.append(total)
    step_delay = min(delay, 1.5 / len(steps)) if delay > 0 else 0.0

    clear_screen()
    hide_cursor()
    try:
        for step in steps:
            frame = render_maze(
                grid=grid,
                entry=entry,
                exit_pos=exit_pos,
                solution_coords=solution_coords[:step],
                pattern_cells=pattern_cells,
                show_path=True,
                wall_color_index=wall_color_index,
                pattern_color_index=pattern_color_index,
            )
            print(f"{CURSOR_HOME}{frame}", end="", flush=True)
            if step_delay > 0:
                time.sleep(step_delay)
    finally:
        show_cursor()


def format_menu(
    show_path: bool,
    wall_color_index: int,
    pattern_color_index: int,
    seed: int,
    animate: bool = False,
    algorithm: str = "DFS",
) -> str:
    """Return the formatted interactive CLI menu string."""
    wall_name, _ = WALL_PALETTE[wall_color_index % len(WALL_PALETTE)]
    pattern_name, _ = PATTERN_PALETTE[
        pattern_color_index % len(PATTERN_PALETTE)
    ]
    path_status = "ON" if show_path else "OFF"
    anim_status = "ON" if animate else "OFF"
    return (
        "\n=== A-Maze-ing Menu ===\n"
        f"1. Re-generate a new maze (current seed: {seed})\n"
        f"2. Show/Hide shortest path (currently: {path_status})\n"
        f"3. Rotate wall color (currently: {wall_name})\n"
        f"4. Rotate '42' pattern color (currently: {pattern_name})\n"
        "5. Play maze (WASD)\n"
        f"6. Toggle animation (currently: {anim_status})\n"
        f"7. Switch algorithm (currently: {algorithm})\n"
        "8. Quit\n"
    )
