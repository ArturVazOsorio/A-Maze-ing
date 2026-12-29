#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   exporter.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/11 15:15:44 by aantela-            #+#    #+#            #
#   Updated: 2026/12/11 16:44:06 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Hexadecimal maze exporter for A-Maze-ing."""

VALID_DIRECTIONS: frozenset[str] = frozenset({"N", "E", "S", "W"})


class ExportError(Exception):
    """Exception raised when validating or writing the mage output file."""


def _validate_grid(grid: list[list[int]]) -> tuple[int, int]:
    """ Validate tha the maze grid is rectangular with values between 0 and 15.

    Args:
        grid (list[list[int]]): 2D list of integer wall bitmasks indexed as,
        grid [y][x].

    Raises:
        ExportError: 1° case if grid is empty.
        ExportError: 2° case if grid is ragged or contains invalid cells

    Returns:
        tuple[int, int]: tuple (width, height) of valid grid
    """
    if not grid or not grid[0]:
        raise ExportError("Maze grid cannot be empty.")

    height = len(grid)
    width = len(grid[0])

    for y, row in enumerate(grid):
        if len(row) != width:
            raise ExportError(
                f"Inconsistent row length at row {y}: "
                f"expected {width}, got {len(row)}"
            )
        for x, cell in enumerate(row):
            if type(cell) is not int or not (0 <= cell <= 15):
                raise ExportError(
                    f"Invalid cell bitmask at ({x}, {y}): "
                    f"expected 0..15, got {cell}."
                )

    return (width, height)


def _validate_solution(solution: str) -> None:
    """ Validate that the solution string contains only N, E, S, W characters.

    Args:
        solution (str): Shortest path string from entry to exit.

    Raises:
        ExportError: If any characters is not one of N, E, S, W.
    """
    invalid = [key for key in solution if key not in VALID_DIRECTIONS]
    if invalid:
        raise ExportError(
            f"Invalid direction(s) in solution path: {''.join(invalid)}."
        )


def export_maze(
    output_file: str,
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    solution: str,
) -> None:
    """ Write the maze grid, entry/exit coordinates, and shortest path to disk.

    Output format (42 A-Maze-ing specification):
        - HEIGHT lines of WIDTH uppercase hex digits (0-9, A-F)
        - One empty line
        - Entry coordinate as 'x,y'
        - Exit coordinate as 'x,y'
        - Shortest path directions ('N', 'E', 'S', 'W')

    Args:
        output_file (str): Destination file path.
        grid (list[list[int]]): 2D list of wall bitmasks (0..15).
        entry (tuple[int, int]): Coordinate as 'x,y'.
        exit_pos (tuple[int, int]): Coordinate as 'x,y'.
        solution (str): shortest path direction string.

    Raises:
        ExportError: If inputs are invalid or the file cannot be written.
    """
    if not output_file or not output_file.strip():
        raise ExportError("Output file path cannot be empty.")

    width, height = _validate_grid(grid)
    _validate_solution(solution)

    for label, coord in (("ENTRY", entry), ("EXIT", exit_pos)):
        c_x, c_y = coord
        if not (0 <= c_x < width and 0 <= c_y < height):
            raise ExportError(
                f"{label} {coord} is out of bounds for {width}x{height} grid."
            )

    hex_lines = ["".join(f"{cell:X}" for cell in row) for row in grid]

    try:
        with open(output_file, mode="w", encoding="utf-8") as file:
            for line in hex_lines:
                file.write(f"{line}\n")
            file.write("\n")
            file.write(f"{entry[0]},{entry[1]}\n")
            file.write(f"{exit_pos[0]},{exit_pos[1]}\n")
            file.write(f"{solution}\n")
    except OSError as exc:
        raise ExportError(
            f"Cannot write maze to '{output_file}': {exc}"
        ) from exc
