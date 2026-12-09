from typing import Any

from mazegen import MazeGenerator

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


def test_invalid_inputs() -> None:
    # Intentionally invalid values, so the tuple elements are typed as Any.
    tests: list[tuple[Any, ...]] = [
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


def test_perfect_maze() -> None:
    width = 5
    height = 5

    generator = MazeGenerator(
        width, height, (0, 0), (4, 4),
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


if __name__ == "__main__":
    test_invalid_inputs()
    print(40*"=")
    test_perfect_maze()
