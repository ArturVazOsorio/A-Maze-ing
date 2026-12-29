#!/usr/bin/env python3

"""
Maze generation and path finding module.

Provides the MazeGenerator class, which generates mazes using
Depth-First Search (DFS) and finds shortest paths using
Breadth-First Search (BFS).
"""

import random
from collections import deque
from collections.abc import Callable


# Each direction is represented by a bit.
# A value of 1 indicates that the corresponding wall is closed.
# Example: NORTH = 1 (binary 0001).

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8
ALL_WALLS = 15


# Direction tuples contain:
# (change in x, change in y, current wall, opposite wall, direction).
#
# These values allow us to identify which walls must be removed
# to connect two neighbouring cells.

DIRECTIONS = [
    (0, -1, NORTH, SOUTH, "N"),
    (1, 0, EAST, WEST, "E"),
    (0, 1, SOUTH, NORTH, "S"),
    (-1, 0, WEST, EAST, "W")
]

ALGORITHMS: tuple[str, ...] = ("DFS", "PRIM", "KRUSKAL")


class MazeGenerator:
    """
    Generate and solve mazes using DFS and BFS.

    Attributes:
        width: Width of the maze.
        height: Height of the maze.
        entry: Starting coordinates of the maze.
        exit_pos: Destination coordinates of the maze.
        perfect: Whether the maze should be perfect.
        seed: Random seed used for reproducibility.
        grid: Two-dimensional list representing the maze walls.
        visited: Two-dimensional list tracking visited cells.
        solution: String containing the shortest path.
        pattern_cells: Coordinates reserved for the 42 pattern.
        has_42_pattern: Whether the 42 pattern was generated.
    """

    def __init__(
            self,
            width: int,
            height: int,
            entry: tuple[int, int] = (0, 0),
            exit_pos: tuple[int, int] | None = None,
            perfect: bool = False,
            seed: int | None = None,
            algorithm: str = "DFS",
    ) -> None:
        """
        Initialize the maze generator.

        Args:
            width: Width of the maze.
            height: Height of the maze.
            entry: Starting coordinates of the maze.
            exit_pos: Destination coordinates. Defaults to the
                bottom-right cell.
            perfect: Whether to generate a perfect maze.
            seed: Random seed for reproducible generation.
            algorithm: Algorithm for generate maze.
        """
# validation for user make teste
        if type(width) is not int or type(height) is not int:
            raise TypeError("Dimensions must be an int")
        if width <= 0 or height <= 0:
            raise ValueError("Maze dimensions must be positive")

        if exit_pos is None:
            exit_pos = (width - 1, height - 1)

        if not isinstance(entry, tuple) or not isinstance(exit_pos, tuple):
            raise TypeError("Entry and exit points must be tuples")
        if (
            len(entry) != 2
            or len(exit_pos) != 2
            or not all(type(coord) is int for coord in entry)
            or not all(type(coord) is int for coord in exit_pos)
        ):
            raise TypeError(
                "Entry and exit points must be tuples containing 2 ints"
            )
        if not (
            0 <= entry[0] < width
            and 0 <= entry[1] < height
            and 0 <= exit_pos[0] < width
            and 0 <= exit_pos[1] < height
        ):
            raise ValueError("Entry and exit point need to be within the maze")
        if entry == exit_pos:
            raise ValueError("Entry and exit must be different")
        if not isinstance(perfect, bool):
            raise TypeError("Perfect must be a bool")
        if seed is not None and type(seed) is not int:
            raise TypeError("Seed must be int or None")
        # validate algorithm
        if not isinstance(algorithm, str):
            raise TypeError("Algorithm must be a str")
        normalized_algo = algorithm.strip().upper()
        if normalized_algo not in ALGORITHMS:
            allowed = ", ".join(ALGORITHMS)
            raise ValueError(
                f"Unsupported algorithm '{algorithm}'. "
                f"Choose from: {allowed}"
            )
        # end of validation
        self.width: int = width
        self.height: int = height

        self.entry: tuple[int, int] = entry
        self.exit_pos: tuple[int, int] = exit_pos
        self.perfect: bool = perfect
        self.seed: int = (
            seed
            if seed is not None
            else random.SystemRandom().randint(0, 2**32 - 1)
        )
        self._rng = random.Random(self.seed)
        self._generated_once: bool = False
        # initialize the algorithm
        self.algorithm: str = normalized_algo
        # Initialize the maze with all walls closed.
        self.grid: list[list[int]] = [
            [ALL_WALLS for _ in range(width)]
            for _ in range(height)
        ]

        # Initialize a matching grid to track visited cells.
        self.visited: list[list[bool]] = [
            [False for _ in range(width)]
            for _ in range(height)
        ]

        self.solution: str = ""
        self.pattern_cells: set[tuple[int, int]] = set()
        self.has_42_pattern: bool = False

    def _get_42_pattern(self) -> set[tuple[int, int]]:
        # Defining the pattern visually
        pattern = [
            "#...###",
            "#.....#",
            "###.###",
            "..#.#..",
            "..#.###"
        ]
        # Getting the dimensions of the pattern
        pattern_height = len(pattern)
        pattern_width = len(pattern[0])
        # If the provided grid dimensions cannot support the pattern
        # we return an empty set
        if self.width < 9 or self.height < 7:
            return set()
        # Coordinates of the first element of the pattern in the grid itself
        start_x = (self.width - pattern_width) // 2
        start_y = (self.height - pattern_height) // 2
        # Initializing the set
        pattern_cells = set()
        # For every cell in the pattern, if it is filled,
        # add the coord to the maze
        # We use enumerate to get both the index and object in each iteration
        for y, row in enumerate(pattern):
            for x, cell in enumerate(row):
                if cell == "#":
                    maze_x = start_x + x
                    maze_y = start_y + y
                    pattern_cells.add((maze_x, maze_y))
        return pattern_cells

    def _reset(self) -> None:
        """
        Reset the maze before generating a new one.

        Reinitializes the grid, visited cells and solution.
        """

        self.grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.visited = [
            [False for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.solution = ""
        self.pattern_cells = set()
        self.has_42_pattern = False

    def get_neighbours(
            self,
            x: int,
            y: int,
    ) -> list[tuple[int, int, int, int]]:
        """
        Return the unvisited neighbouring cells of a given cell.

        Args:
            x: X coordinate of the current cell.
            y: Y coordinate of the current cell.

        Returns:
            A list of tuples containing the neighbouring cell
            coordinates and their corresponding wall values.
        """

        neighbours: list[tuple[int, int, int, int]] = []

        # Check each possible direction.
        for dx, dy, current_wall, opposite_wall, _ in DIRECTIONS:
            nx = x + dx
            ny = y + dy

            # Check whether the neighbour is inside the maze
            # and has not already been visited.
            if (
                0 <= nx < self.width and
                0 <= ny < self.height and
                not self.visited[ny][nx] and
                (nx, ny) not in self.pattern_cells
            ):
                neighbours.append(
                    (nx, ny, current_wall, opposite_wall)
                )

        return neighbours

    def solve(self) -> str:
        """
        Find the shortest path between entry and exit using BFS.

        Returns:
            A string containing the directions of the shortest path.

        Raises:
            ValueError: If no path exists between entry and exit.
        """

        queue = deque([self.entry])
        visited = {self.entry}

        previous_cell: dict[
            tuple[int, int],
            tuple[tuple[int, int], str]
        ] = {}

        while queue:
            current = queue.popleft()
            x, y = current
            cell = self.grid[y][x]

            # Reconstruct the path once the exit is reached.
            if current == self.exit_pos:
                shortest_path: list[str] = []

                while current != self.entry:
                    previous, direction = previous_cell[current]
                    shortest_path.append(direction)
                    current = previous

                shortest_path.reverse()
                self.solution = "".join(shortest_path)

                return self.solution

            # Explore all accessible neighbouring cells.
            for dx, dy, wall, _, direction in DIRECTIONS:
                nx = x + dx
                ny = y + dy

                # Skip neighbours separated by a closed wall.
                if cell & wall:
                    continue

                # Check boundaries and avoid revisiting cells.
                if (
                    0 <= nx < self.width and
                    0 <= ny < self.height and
                    (nx, ny) not in visited
                ):
                    queue.append((nx, ny))
                    previous_cell[(nx, ny)] = (current, direction)
                    visited.add((nx, ny))

        raise ValueError("No path exists between entry and exit")

    def get_solution_coords(self) -> list[tuple[int, int]]:
        """
        Return the coordinates followed by the solution path.

        Returns:
            An ordered list of coordinates, including entry and exit.
        """

        # Calculate the solution if it has not been generated yet.
        if not self.solution:
            self.solve()

        x, y = self.entry
        solution_coords = [(x, y)]

        # Convert each direction into a coordinate movement.
        for direction in self.solution:
            if direction == "N":
                y -= 1
            elif direction == "E":
                x += 1
            elif direction == "S":
                y += 1
            elif direction == "W":
                x -= 1

            solution_coords.append((x, y))

        return solution_coords

    def _has_open_3x3(self) -> bool:
        """
        Checks rather or not the maze has any 3x3 open blocks

        Returns:
            Bool representing that
        """
        # We do "-2" to make sure we dont try to access anything
        # outside the grid, since we are checking 3x3 blocks
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                open_block = True

                for dy in range(3):
                    for dx in range(3):
                        cell = self.grid[y + dy][x + dx]

                        if dx < 2 and (cell & EAST):
                            open_block = False
                        if dy < 2 and (cell & SOUTH):
                            open_block = False
                if open_block:
                    return True
        return False

    def _has_open_3x3_around(
        self, x: int, y: int, nx: int, ny: int
    ) -> bool:
        """Check only 3x3 blocks containing the opened edge (x, y)-(nx, ny)."""
        min_bx = max(0, max(x, nx) - 2)
        max_bx = min(self.width - 3, min(x, nx))
        min_by = max(0, max(y, ny) - 2)
        max_by = min(self.height - 3, min(y, ny))

        for by in range(min_by, max_by + 1):
            for bx in range(min_bx, max_bx + 1):
                open_block = True
                for dy in range(3):
                    for dx in range(3):
                        cell = self.grid[by + dy][bx + dx]
                        if dx < 2 and (cell & EAST):
                            open_block = False
                            break
                        if dy < 2 and (cell & SOUTH):
                            open_block = False
                            break
                    if not open_block:
                        break
                if open_block:
                    return True
        return False

    def _add_extra_passages(
        self,
        loops: int = 2,
        on_step: Callable[
            [list[list[int]], set[tuple[int, int]]], None
        ] | None = None,
    ) -> None:
        """
        Opens extra walls throughout the maze to create loops

        """
        candidates = []

        # first we find all elligible internal walls
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern_cells:
                    continue

                for dx, dy, wall, opposite_wall in [
                    (1, 0, EAST, WEST),
                    (0, 1, SOUTH, NORTH),
                ]:
                    nx = x + dx
                    ny = y + dy

                    if nx >= self.width or ny >= self.height:
                        continue

                    if (nx, ny) in self.pattern_cells:
                        continue

                    if self.grid[y][x] & wall:
                        candidates.append(
                            (x, y, nx, ny, wall, opposite_wall)
                        )

        self._rng.shuffle(candidates)
        added_loops = 0

        for x, y, nx, ny, wall, opposite_wall in candidates:
            if added_loops >= loops:
                break

            self.grid[y][x] &= ~wall
            self.grid[ny][nx] &= ~opposite_wall

            if self._has_open_3x3_around(x, y, nx, ny):
                self.grid[y][x] |= wall
                self.grid[ny][nx] |= opposite_wall
                continue

            added_loops += 1
            if on_step is not None:
                on_step(self.grid, self.pattern_cells)
        if added_loops < loops:
            raise ValueError(f"Could only create {added_loops} amount "
                             f"of loops out of the requested {loops} loops")

    def _open_passages(self, x: int, y: int) -> int:
        """
        Counts the open passages for each cell
        """
        open_passages = 0

        for dx, dy, wall, _, _ in DIRECTIONS:
            nx = x + dx
            ny = y + dy

            if not (0 <= nx < self.width):
                continue
            if not (0 <= ny < self.height):
                continue

            if (nx, ny) in self.pattern_cells:
                continue

            if not (self.grid[y][x] & wall):
                open_passages += 1
        return open_passages

    def _get_dead_ends(self) -> list[tuple[int, int]]:
        """
        Return cells with one passage and at least one openable wall
        """
        dead_ends = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern_cells:
                    continue
                if self._open_passages(x, y) != 1:
                    continue

                for dx, dy, wall, opposite_wall, _ in DIRECTIONS:
                    nx = x + dx
                    ny = y + dy

                    if not (0 <= nx < self.width):
                        continue
                    if not (0 <= ny < self.height):
                        continue
                    if (nx, ny) in self.pattern_cells:
                        continue

                    if self.grid[y][x] & wall:
                        dead_ends.append((x, y))
                        break
        return dead_ends

    def _undo_dead_ends(
        self,
        max_dead_ends: int = 0,
        on_step: Callable[
            [list[list[int]], set[tuple[int, int]]], None
        ] | None = None,
    ) -> None:
        """Eliminate real dead ends using MRV ordering and retries."""
        dead_ends = self._get_dead_ends()

        if len(dead_ends) <= max_dead_ends:
            return

        walls_by_cell: dict[
            tuple[int, int],
            list[tuple[int, int, int, int, int, int]],
        ] = {}

        for x, y in dead_ends:
            cell_walls: list[tuple[int, int, int, int, int, int]] = []
            for dx, dy, wall, opposite_wall, _ in DIRECTIONS:
                nx = x + dx
                ny = y + dy

                if not (0 <= nx < self.width):
                    continue
                if not (0 <= ny < self.height):
                    continue
                if (nx, ny) in self.pattern_cells:
                    continue
                if not (self.grid[y][x] & wall):
                    continue

                cell_walls.append(
                    (x, y, nx, ny, wall, opposite_wall)
                )
            if cell_walls:
                walls_by_cell[(x, y)] = cell_walls

        base_grid = [row[:] for row in self.grid]
        best_remaining = len(dead_ends) + 1
        best_opened: list[tuple[int, int, int, int, int, int]] = []
        max_attempts = 10

        for _ in range(max_attempts):
            self.grid = [row[:] for row in base_grid]
            ordered_cells = list(walls_by_cell.keys())
            self._rng.shuffle(ordered_cells)
            ordered_cells.sort(key=lambda c: len(walls_by_cell[c]))

            remaining: set[tuple[int, int]] = set(dead_ends)
            opened: list[tuple[int, int, int, int, int, int]] = []

            for cell in ordered_cells:
                if len(remaining) <= max_dead_ends:
                    break
                if cell not in remaining:
                    continue

                choices = list(walls_by_cell[cell])
                self._rng.shuffle(choices)

                for x, y, nx, ny, wall, opposite_wall in choices:
                    if not (self.grid[y][x] & wall):
                        continue

                    # Bit 1 = closed wall; bit 0 = open passage.
                    # Use &= ~wall to open, |= wall (no ~) to close back.
                    self.grid[y][x] &= ~wall
                    self.grid[ny][nx] &= ~opposite_wall

                    if self._has_open_3x3_around(x, y, nx, ny):
                        self.grid[y][x] |= wall
                        self.grid[ny][nx] |= opposite_wall
                        continue

                    remaining.discard((x, y))
                    remaining.discard((nx, ny))
                    opened.append((x, y, nx, ny, wall, opposite_wall))
                    break

            if len(remaining) < best_remaining:
                best_remaining = len(remaining)
                best_opened = opened
            if best_remaining <= max_dead_ends:
                break

        self.grid = [row[:] for row in base_grid]
        for x, y, nx, ny, wall, opposite_wall in best_opened:
            self.grid[y][x] &= ~wall
            self.grid[ny][nx] &= ~opposite_wall
            if on_step is not None:
                on_step(self.grid, self.pattern_cells)

# change name of "generate to _carve_dfs"
    def _carve_dfs(
        self,
        on_step: Callable[
            [list[list[int]], set[tuple[int, int]]], None
        ] | None = None,
    ) -> None:
        """Carve passages using iterative Depth-First Search."""
        start = self.entry
        stack: list[tuple[int, int]] = []
        self.visited[start[1]][start[0]] = True
        stack.append(start)

        while stack:
            x, y = stack[-1]
            neighbours = self.get_neighbours(x, y)

            if neighbours:
                chosen_neighbour = self._rng.choice(neighbours)
                nx, ny, current_wall, opposite_wall = chosen_neighbour

                self.grid[y][x] &= ~current_wall
                self.grid[ny][nx] &= ~opposite_wall

                self.visited[ny][nx] = True
                stack.append((nx, ny))

                if on_step is not None:
                    on_step(self.grid, self.pattern_cells)
            else:
                stack.pop()

    def _carve_prim(
        self,
        on_step: Callable[
            [list[list[int]], set[tuple[int, int]]], None
        ] | None = None,
    ) -> None:
        """ Carve passages using randomized Prim's algorithm"""
        start_x, start_y = self.entry
        self.visited[start_y][start_x] = True

        frontier: list[tuple[int, int, int, int, int, int]] = [
            (start_x, start_y, nx, ny, current_wall, opposite_wall)
            for nx, ny, current_wall, opposite_wall
            in self.get_neighbours(start_x, start_y)
        ]

        while frontier:
            idx = self._rng.randrange(len(frontier))
            frontier[idx], frontier[-1] = frontier[-1], frontier[idx]
            x, y, nx, ny, current_wall, opposite_wall = frontier.pop()

            if self.visited[ny][nx]:
                continue

            self.grid[y][x] &= ~current_wall
            self.grid[ny][nx] &= ~opposite_wall
            self.visited[ny][nx] = True

            if on_step is not None:
                on_step(self.grid, self.pattern_cells)

            for nnx, nny, c_wall, o_wall in self.get_neighbours(nx, ny):
                frontier.append((nx, ny, nnx, nny, c_wall, o_wall))

    def _carve_kruskal(
        self,
        on_step: Callable[
            [list[list[int]], set[tuple[int, int]]], None
        ] | None = None,
    ) -> None:
        """Carve passages using randomized Kruskal's algorithm."""
        parent: dict[tuple[int, int], tuple[int, int]] = {}
        rank: dict[tuple[int, int], int] = {}
        edges: list[tuple[int, int, int, int, int, int]] = []

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern_cells:
                    continue
                parent[(x, y)] = (x, y)
                rank[(x, y)] = 0
                self.visited[y][x] = True

                if (
                    x + 1 < self.width
                    and (x + 1, y) not in self.pattern_cells
                ):
                    edges.append((x, y, x + 1, y, EAST, WEST))
                if (
                    y + 1 < self.height
                    and (x, y + 1) not in self.pattern_cells
                ):
                    edges.append((x, y, x, y + 1, SOUTH, NORTH))

        def _find(node: tuple[int, int]) -> tuple[int, int]:
            root = node
            while parent[root] != root:
                root = parent[root]
            curr = node
            while parent[curr] != root:
                nxt = parent[curr]
                parent[curr] = root
                curr = nxt
            return root

        self._rng.shuffle(edges)

        for x, y, nx, ny, wall, opposite_wall in edges:
            root_a = _find((x, y))
            root_b = _find((nx, ny))
            if root_a == root_b:
                continue

            if rank[root_a] < rank[root_b]:
                parent[root_a] = root_b
            elif rank[root_a] > rank[root_b]:
                parent[root_b] = root_a
            else:
                parent[root_b] = root_a
                rank[root_a] += 1

            self.grid[y][x] &= ~wall
            self.grid[ny][nx] &= ~opposite_wall

            if on_step is not None:
                on_step(self.grid, self.pattern_cells)

    def generate(
        self,
        on_step: Callable[
            [list[list[int]], set[tuple[int, int]]], None
        ] | None = None,
    ) -> list[list[int]]:
        """
        Generate a maze using the configured algorithm (DFS, PRIM, KRUSKAL).

        Returns:
            The generated maze as a two-dimensional grid of integers.
        """
        # --- 1. PREPARATION COMMON FOR ALL ---
        if self._generated_once:
            new_seed = random.SystemRandom().randint(0, 2**32 - 1)
            while new_seed == self.seed:
                new_seed = random.SystemRandom().randint(0, 2**32 - 1)
            self.seed = new_seed
        self._rng = random.Random(self.seed)
        self._generated_once = True

        self._reset()

        self.pattern_cells = self._get_42_pattern()
        self.has_42_pattern = bool(self.pattern_cells)

        if self.entry in self.pattern_cells:
            raise ValueError("Entry coords cannot overlap with 42 pattern")
        if self.exit_pos in self.pattern_cells:
            raise ValueError("Exit coords cannot overlap with 42 pattern")

        # --- 2. DISPATCH (SELECT ALGORITHM) ---
        algo = self.algorithm.strip().upper()
        if algo == "DFS":
            self._carve_dfs(on_step)
        elif algo == "PRIM":
            self._carve_prim(on_step)
        elif algo == "KRUSKAL":
            self._carve_kruskal(on_step)
        else:
            allowed = ", ".join(ALGORITHMS)
            raise ValueError(
                f"Unsupported algorithm '{self.algorithm}'. "
                f"Choose from: {allowed}"
            )

        # --- 3. FINNALY (COMMON FOR ALL) ---
        if not self.perfect:
            self._add_extra_passages(on_step=on_step)
            self._undo_dead_ends(on_step=on_step)

        self.solution = self.solve()

        return self.grid
