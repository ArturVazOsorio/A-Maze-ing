from mazegen import MazeGenerator

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


def test_invalid_inputs():
    tests = [
        (0, 5, (0, 0), (4, 4), False, None),
        (5, -1, (0, 0), (4, 4), False, None),
        (5, 5, (0, 0), (5, 4), False, None),
        (5, 5, (0, 0), (4, 4), "yes", None),
        (5, 5, (0, 0), (4, 4), False, "42"),
        (5, 5, (0, 0), (0, 0), False, None),
    ]

    for args in tests:
        try:
            MazeGenerator(*args)
        except (TypeError, ValueError) as error:
            print(f"Correctly rejected: {args} -> {error}")
        else:
            print(f"ERROR: Accepted invalid input: {args}")


def test_perfect_maze():
    width = 4
    height = 4

    generator = MazeGenerator(
        width, height, (0, 0), (3, 3),
        perfect=True,
        seed=42
    )

    generator.generate()

    # 1. Check that every cell was visited
    assert all(
        all(row) for row in generator.visited
    ), "Not every cell was visited"

    # 2. Check wall consistency and count connections
    connections = 0

    for y in range(height):
        for x in range(width):
            cell = generator.grid[y][x]

            # Check East connection
            if x < width - 1:
                east_open = not (cell & EAST)
                west_open = not (generator.grid[y][x + 1] & WEST)

                assert east_open == west_open, "East/West wall mismatch"

                if east_open:
                    connections += 1

            # Check South connection
            if y < height - 1:
                south_open = not (cell & SOUTH)
                north_open = not (generator.grid[y + 1][x] & NORTH)

                assert south_open == north_open, "North/South wall mismatch"

                if south_open:
                    connections += 1

    # 3. Check that the maze has exactly V - 1 connections
    expected = width * height - 1

    assert connections == expected, (
        f"Expected {expected} connections, got {connections}"
    )

    print("Perfect maze tests passed!")
    print(f"Visited cells: {width * height}")
    print(f"Internal connections: {connections}")


def test_integration() -> None:
    generator = MazeGenerator(
        4, 4, (0, 0), (3, 3),
        perfect=True,
        seed=42
        )

    generator.generate()

    print("Solution:", generator.solution)
    print("Path length:", len(generator.solution))
    print(40*"=")
    x, y = generator.entry

    for direction in generator.solution:
        if direction == "N":
            y -= 1
        elif direction == "E":
            x += 1
        elif direction == "S":
            y += 1
        elif direction == "W":
            x -= 1

    print("Final position:", (x, y))
    print("Expected exit:", generator.exit_pos)
    print(40*"=")
    x, y = generator.entry

    for direction in generator.solution:
        cell = generator.grid[y][x]

        if direction == "N":
            assert not cell & NORTH
            y -= 1
        elif direction == "E":
            assert not cell & EAST
            x += 1
        elif direction == "S":
            assert not cell & SOUTH
            y += 1
        elif direction == "W":
            assert not cell & WEST
            x -= 1

    assert (x, y) == generator.exit_pos

    print("Solution path is valid!")
    print(40*"=")
    generator_1 = MazeGenerator(5, 5, (0, 0), (4, 4), True, 42)
    generator_2 = MazeGenerator(5, 5, (0, 0), (4, 4), True, 42)

    generator_1.generate()
    generator_2.generate()

    assert generator_1.grid == generator_2.grid
    assert generator_1.solution == generator_2.solution

    print("Reproducibility tests passed!")


def test_solution_coords() -> None:
    generator = MazeGenerator(
        5, 5, (0, 0), (4, 4),
        perfect=True,
        seed=42
    )

    generator.generate()

    coordinates = generator.get_solution_coords()

    assert coordinates[0] == generator.entry
    assert coordinates[-1] == generator.exit_pos

    assert len(coordinates) == len(generator.solution) + 1

    print("Solution coordinates test passed!")


def different_maze_printer() -> None:
    for i in range(5):
        generator = MazeGenerator(5, 5)
        maze = generator.generate()

        print(f"Maze {i + 1}:")
        for row in maze:
            print(row)
        print()


def same_maze_printer() -> None:
    for i in range(5):
        generator = MazeGenerator(5, 5, seed=42)
        maze = generator.generate()

        print(f"Maze {i + 1}:")
        for row in maze:
            print(row)
        print()


if __name__ == "__main__":
    test_invalid_inputs()
    print(40*"=")
    test_perfect_maze()
    print(40*"=")
    test_integration()
    print(40*"=")
    test_solution_coords()
    print(40*"=")
    different_maze_printer()
    print(40*"=")
    same_maze_printer()
