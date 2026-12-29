#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   a_maze_ing.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/14 19:30:42 by aantela-            #+#    #+#            #
#   Updated: 2026/12/29 13:48:15 by aantela-           ###   ########.fr      #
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
    animate_solution,
    make_animation_callback,
    show_cursor,
    hide_cursor,
)
from mazegen import ALGORITHMS, MazeGenerator


def _generate_and_export(
    generator: MazeGenerator,
    config: MazeConfig,
    animate: bool = False,
    wall_color_idx: int = 0,
    pattern_color_idx: int = 0,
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
    if animate:
        delay = max(0.002, min(0.03, 2.0 / (config.width * config.height)))
        clear_screen()
        hide_cursor()
        try:
            callback = make_animation_callback(
                entry=generator.entry,
                exit_pos=generator.exit_pos,
                wall_color_index=wall_color_idx,
                pattern_color_index=pattern_color_idx,
                delay=delay,
            )
            generator.generate(on_step=callback)
        finally:
            show_cursor()
    else:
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
    animate = True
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
                f"\nNotice: Maze size ({config.width}x{config.height}) "
                "does not display the '42' pattern."
            )
        if status_msg:
            print(f"\n{status_msg}")
            status_msg = ""

        print(
            format_menu(
                show_path,
                wall_color_idx,
                pattern_color_idx,
                generator.seed,
                animate,
                generator.algorithm,
                )
            )

        try:
            choice = input("Choose an option (1-8): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting A-Maze-Ing.")
            return

        if choice == "1":
            solution_coords = _generate_and_export(
                generator,
                config,
                animate=animate,
                wall_color_idx=wall_color_idx,
                pattern_color_idx=pattern_color_idx,
            )
            status_msg = (
                f"New maze generated and exported to '{config.output_file}'."
            )
        elif choice == "2":
            show_path = not show_path
            if show_path and animate:
                animate_solution(
                    grid=generator.grid,
                    entry=generator.entry,
                    exit_pos=generator.exit_pos,
                    solution_coords=solution_coords,
                    pattern_cells=generator.pattern_cells,
                    wall_color_index=wall_color_idx,
                    pattern_color_index=pattern_color_idx,
                )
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
            animate = not animate
            status_msg = (
                f"Animation turned {'ON' if animate else 'OFF'}."
            )
        elif choice == "7":
            next_idx = (ALGORITHMS.index(generator.algorithm) + 1) % len(
                ALGORITHMS
            )
            generator.algorithm = ALGORITHMS[next_idx]
            solution_coords = _generate_and_export(
                generator,
                config,
                animate=animate,
                wall_color_idx=wall_color_idx,
                pattern_color_idx=pattern_color_idx,
            )
            status_msg = (
                f"Algorithm switched to {generator.algorithm} "
                f"and exported to '{config.output_file}'."
            )
        elif choice == "8":
            print("Goodbye!")
            return
        else:
            status_msg = "Invalid choice. Please enter a number from 1 to 7."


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
            algorithm=config.algorithm,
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
    sys.exit(main())
