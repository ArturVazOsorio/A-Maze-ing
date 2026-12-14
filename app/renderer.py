#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   renderer.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/14 13:11:41 by aantela-            #+#    #+#            #
<<<<<<< HEAD
#   Updated: 2026/12/14 21:05:11 by aantela-           ###   ########.fr      #
=======
#   Updated: 2026/12/14 20:11:35 by aantela-           ###   ########.fr      #
>>>>>>> origin/pedro-part-A
#                                                                             #
# ########################################################################### #

from mazegen import EAST, NORTH, SOUTH, WEST

RESET = "\033[0m"
CLEAN_SCREEN = "\033[2J\033[H"

<<<<<<< HEAD
COLOR_ENTRY = "\033[1;30;48;5;46m"   # Símbolo preto em fundo verde neon
COLOR_EXIT = "\033[1;97;48;5;196m"   # Símbolo branco em fundo vermelho vivo
COLOR_PATH = "\033[38;5;226m"        # Caminho amarelo ouro (sem fundo)
COLOR_PLAYER = "\033[1;30;48;5;51m"  # Símbolo preto em fundo ciano elétrico

BLOCK = "██"
PATTERN_BLOCK = "▓▓"
EMPTY = "  "
PATH_MARK = "••"
ENTRY_MARK = "  "
EXIT_MARK = "  "
PLAYER_MARK = "● "


WALL_PALETTE: tuple[tuple[str, str], ...] = (
    ("Ice White", "\033[38;5;255m"),
    ("Neon Cyan", "\033[38;5;51m"),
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
=======
COLOR_ENTRY = "\033[92m"
COLOR_EXIT = "\033[91m"
COLOR_PATH = "\033[93m"
COLOR_PLAYER = "\033[96m"

BLOCK = "██"
EMPTY = "  "
PATH_MARK = "··"
ENTRY_MARK = "E "
EXIT_MARK = " X"
PLAYER_MARK = "@ "         # ou "● "


WALL_PALETTE: tuple[tuple[str, str], ...] = (
    ("White", "\033[97m"),
    ("Cyan", "\033[96m"),
    ("Blue", "\033[94m"),
    ("Magenta", "\033[95m"),
    ("Yellow", "\033[33m")
)

PATTERN_PALETTE: tuple[tuple[str, str], ...] = (
    ("Magenta", "\033[35m"),
    ("Cyan", "\033[36m"),
    ("Yellow", "\033[93m"),
    ("Blue", "\033[34m"),
>>>>>>> origin/pedro-part-A
)


def clear_screen() -> None:
    """Clear the terminal screen and move the cursor to the top-left corner."""
    print(CLEAN_SCREEN, end="", flush=True)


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
<<<<<<< HEAD
        "4": f"{pattern_ansi}{PATTERN_BLOCK}{RESET}",
=======
        "4": f"{pattern_ansi}{BLOCK}{RESET}",
>>>>>>> origin/pedro-part-A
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


def format_menu(
    show_path: bool,
    wall_color_index: int,
    pattern_color_index: int,
) -> str:
    """Return the formatted interactive CLI menu string.
    Args:
        show_path: Current visibility state of the shortest path.
        wall_color_index: Current index in WALL_PALETTE.
        pattern_color_index: Current index in PATTERN_PALETTE.
    Returns:
        formatted multi-line menu text
    """
    wall_name, _ = WALL_PALETTE[wall_color_index % len(WALL_PALETTE)]
    pattern_name, _ = PATTERN_PALETTE[
        pattern_color_index % len(PATTERN_PALETTE)
    ]
    path_status = "ON" if show_path else "OFF"
    return (
        "\n=== A-Maze-ing Menu ===\n"
        "1. Re-generate a new maze\n"
        f"2. Show/Hide shortest path (currently: {path_status})\n"
        f"3. Rotate wall color (currently: {wall_name})\n"
        f"4. Rotate '42' pattern color (currently: {pattern_name})\n"
        f"5. Play maze (WASD)\n"
        "6. Quit\n"
    )
