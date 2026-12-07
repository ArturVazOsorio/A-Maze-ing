#!/usr/bin/env python3

import random

# Cada direção é representada por um bit
# Cada '1' representa uma parede fechada, Ex: (1 = 0001, porta norte)

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


# set de coordenadas referentes à direção, cada tuple contem:
# (mudança no x, mudança no y, parede atual, parede oposta)

# Nos permite automaticamente saber quais paredes devem ser
# removidas para conectar duas células vizinhas

DIRECTIONS = [
    (0, -1, NORTH, SOUTH),
    (1, 0, EAST, WEST),
    (0, 1, SOUTH, NORTH),
    (-1, 0, WEST, EAST)
]


# Classe geradora dos labirintos

class MazeGenerator:

    def __init__(
            self,
            width: int,
            height: int,
            entry: tuple[int, int],
            exit: tuple[int, int],
            perfect: bool = False,
            seed: int | None = None,
    ) -> None:
        if not isinstance(width, int) or not isinstance(height, int):
            raise TypeError("Dimensions must be an int")
        if width <= 0 or height <= 0:
            raise ValueError("Maze dimensions must be positive")
        self._width: int = width
        self._height: int = height
        if not isinstance(entry, tuple) or not isinstance(exit, tuple):
            raise TypeError("Entry and exit points must be tuples")
        if (
            len(entry) != 2 or
            len(exit) != 2 or
            not all(type(coord) is int for coord in entry) or
            not all(type(coord) is int for coord in exit)
        ):
            raise TypeError("Entry and exit points "
                            "must be tuples containing 2 ints")
        if not (
            0 <= entry[0] < width and
            0 <= entry[1] < height and
            0 <= exit[0] < width and
            0 <= exit[1] < height
        ):
            raise ValueError("Entry and exit point need to be within the maze")
        if entry == exit:
            raise ValueError("Entry and exit must be different")
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit
        if not isinstance(perfect, bool):
            raise TypeError("Perfect must be a bool")
        self.perfect: bool = perfect
        if not isinstance(seed, (int, type(None))):
            raise TypeError("Seed must be int or None")
        self._rng = random.Random(seed)

# list comprehnsion para criar a grid,
# todas as celulas com as paredes fechadas(15)
# 'Para cada espaço na (width) preencha com 15, cada espaço na (height)'

        self.grid = [
            [15 for _ in range(width)]
            for _ in range(height)
        ]

# Criação duma grid igual, para guardar quais celulas já foram visitadas

        self.visited = [
            [False for _ in range(width)]
            for _ in range(height)
        ]

# Iniciamos a string solution, correspondente ao caminho mais rápido encontrado
# Set de coordenadas reservadas para o padrão 42

        self.solution: str = ''
        self.pattern_42_cells: set[tuple[int, int]] = set()

# Função que reseta o labirinto antes da generate ser chamada

    def _reset(self) -> None:

        self.grid = [
            [15 for _ in range(self._width)]
            for _ in range(self._height)
        ]

        self.visited = [
            [False for _ in range(self._width)]
            for _ in range(self._height)
        ]

        self.solution = ""

# Função que retorna as coordenadas das
# células vizinha não visitadas de uma determinada célula

    def get_neighbours(
            self,
            x: int,
            y: int,
    ) -> list[tuple[int, int, int, int]]:
        # Retorna uma lista de tuples,
        # correspondente às direções
        neighbours = []
        # Loop para cada direção
        for dx, dy, current_wall, opposite_wall in DIRECTIONS:
            nx = x + dx  # Manipulamos as coordenadas de acordo com as direções
            ny = y + dy  # adicionando o 'dx' e 'dy'
            if (
                nx >= 0 and
                nx < self._width and        # Se a coordenada atual
                ny >= 0 and                 # Estiver dentro da grid
                ny < self._height and
                not self.visited[ny][nx]    # E estiver unvisited
            ):
                neighbours.append((nx, ny, current_wall, opposite_wall))
                # Adicionamos à lista de vizinhos
        return neighbours

# Função geradora do labirinto

    def generate(self) -> None:
        # Resetamos o labirinto
        self._reset()
        # Pegamos na coordenada de entrada introduzida
        start = (self.entry)
        # Criamos a lista onde vamos guardar os vizinhos
        stack: list[tuple[int, int]] = []
        # Assinalamos a celula start como visitada
        self.visited[start[1]][start[0]] = True
        # Colocamos a coordenada de partida na stack
        stack.append(start)
        # Loop até a stack estar vazia
        while stack:
            # -1 examina a ultima coordenada adicionada
            x, y = stack[-1]
            # Recolhemos os vizinhos não visitados da celula atual
            neighbours = self.get_neighbours(x, y)

            # Se houverem neighbours, selecionamos um na sorte,
            # definimos as coordenadas da direção e parede,
            # e usamos bitwise operators para abrir as respetivas portas
            # da celula atual e oposta
            # definimos a celula como visited e damos append na stack,
            # para ser a proxima a ser explorada
            # caso contrário, removemos a cell da stack, e fazemos backtrack

            if neighbours:
                chosen_neighbour = self._rng.choice(neighbours)
                nx, ny, current_wall, opposite_wall = chosen_neighbour
                self.grid[y][x] &= ~current_wall
                self.grid[ny][nx] &= ~opposite_wall
                self.visited[ny][nx] = True
                stack.append((nx, ny))
            else:
                stack.pop()


# def main() -> None:
#    generator = MazeGenerator(5, 5, (0, 0), (4, 4))
#    generator.generate()

#    for row in generator.grid:
#        print(row)
#    print()
#    for row in generator.visited:
#        print(row)


# if __name__ == "__main__":
#    main()
