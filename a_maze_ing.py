#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   a_maze_ing.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/14 19:30:42 by aantela-            #+#    #+#            #
<<<<<<< HEAD
#   Updated: 2026/12/14 20:44:29 by aantela-           ###   ########.fr      #
=======
#   Updated: 2026/12/14 20:07:09 by aantela-           ###   ########.fr      #
>>>>>>> origin/pedro-part-A
#                                                                             #
# ########################################################################### #

""" Main CLI entry point for the A-maze-ing maze generator and visualizer."""

import sys
from app import (
    ConfigError,
    ExportError,
    MazeConfig,
    clear_screen,
    export_maze,
    format_menu,
    load_config,
    play_maze,
    render_maze,
)
from mazegen import MazeGenerator


def _generate_and_export(
    generator: MazeGenerator,
    config: MazeConfig,
) -> list[tuple[int, int]]:
    """ Generate a maze, save it to the configured output file, and get path.

    Args:
        generator: Configured MazeGenerator instance.
        config: Validated MazeConfig parameters.

    Returns:
        ordered list of (x, y) coordinates along the shortest path.

    Raises:
        ExportError: If writing the output file fails.
        ValueError: If maze generation or pathfinding fails.
    """
    generator.generate()
    coords = generator.get_solution_coords()
    export_maze(
        output_file=config.output_file,
        grid=generator.grid,
        entry=generator.entry,
        exit_pos=generator.exit_pos,
        solution=generator.solution,
    )
    return coords


def _interactive_loop(
    generator: MazeGenerator,
    config: MazeConfig,
    solution_coords: list[tuple[int, int]],
) -> None:
    """ Display the maze and process interactive menu commands until exit.

    Args:
        generator: Active MazeGenerator holding the current maze.
        config: Validated MazeConfig parameters.
        solution_coords: Shortest path coordinates for the current maze.
    """
    show_path = False
    wall_color_idx = 0
    pattern_color_idx = 0
    status_msg = f"Maze exported to '{config.output_file}'."

    while True:
        clear_screen()
        print(
            render_maze(
                grid=generator.grid,
                entry=generator.entry,
                exit_pos=generator.exit_pos,
                solution_coords=solution_coords,
                pattern_cells=generator.pattern_cells,
                show_path=show_path,
                wall_color_index=wall_color_idx,
                pattern_color_index=pattern_color_idx,
            )
        )
        if not generator.has_42_pattern:
            print(
<<<<<<< HEAD
                f"\nNotice: Maze size ({config.width}x{config.height}) "
=======
                f"\n Notice: Maze size ({config.width}x{config.height}) "
>>>>>>> origin/pedro-part-A
                "does not display the '42' pattern."
            )
        if status_msg:
            print(f"\n{status_msg}")
            status_msg = ""

        print(format_menu(show_path, wall_color_idx, pattern_color_idx))

        try:
            choice = input("Choose an option (1-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting A-Maze-Ing.")
            return

        if choice == "1":
            solution_coords = _generate_and_export(generator, config)
            status_msg = (
                f"New maze generated and exported to '{config.output_file}'."
            )
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            wall_color_idx += 1
        elif choice == "4":
            pattern_color_idx += 1
        elif choice == "5":
            play_maze(
                grid=generator.grid,
                entry=generator.entry,
                exit_pos=generator.exit_pos,
                solution_coords=solution_coords,
                pattern_cells=generator.pattern_cells,
                wall_color_index=wall_color_idx,
                pattern_color_index=pattern_color_idx,
            )
        elif choice == "6":
            print("Goodbye!")
            return
        else:
            status_msg = "Invalid choice. Please enter a number from 1 to 6."


def main(argv: list[str] | None = None) -> int:
    """ Run the A-Maze-Ing CLI application safely without unhandled crashes.

    Args:
        argv: Optional list of CLI arguments (defaults to sys.argv).

    Returns:
        Exit status code (0 on success, 1 on handled error).
    """
    args = argv if argv is not None else sys.argv
    if len(args) != 2:
        print(
            "Error: Invalid arguments. Usage python3 a_maze_ing.py config.txt",
            file=sys.stderr,
        )
        return 1

    try:
        config = load_config(args[1])
        generator = MazeGenerator(
            width=config.width,
            height=config.height,
            entry=config.entry,
            exit_pos=config.exit_pos,
            perfect=config.perfect,
            seed=config.seed,
        )
        solution_coords = _generate_and_export(generator, config)
        _interactive_loop(generator, config, solution_coords)
    except (ConfigError, ExportError, ValueError, TypeError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        return 0
    return 0


if __name__ == "__main__":
    main()
