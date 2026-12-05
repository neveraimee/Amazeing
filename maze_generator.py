import random


NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


class MazeGenerator:
    def __init__(self, width: int, height: int, seed: int | None = None) -> None:
        self.width = width
        self.height = height
        self.seed = seed
        self.rng = random.Random(seed)
        # every cell starts with all 4 walls closed (15)
        self.grid = [[15 for _ in range(width)] for _ in range(height)]

    # builds the visited grid, digs the maze, hands back the finished grid
    def generate(self, start_x: int = 0, start_y: int = 0) -> list[list[int]]:
        visited = [[False for _ in range(self.width)] for _ in range(self.height)]
        self.dig_maze(visited, start_x, start_y)
        return self.grid

    # OPENING THE CELL
    def open_north(self, x: int, y: int) -> None:
        self.grid[y][x] -= NORTH
        self.grid[y - 1][x] -= SOUTH

    def open_east(self, x: int, y: int) -> None:
        self.grid[y][x] -= EAST
        self.grid[y][x + 1] -= WEST

    def open_south(self, x: int, y: int) -> None:
        self.grid[y][x] -= SOUTH
        self.grid[y + 1][x] -= NORTH

    def open_west(self, x: int, y: int) -> None:
        self.grid[y][x] -= WEST
        self.grid[y][x - 1] -= EAST

    # neighbours that exist on the grid (N, E, S, W)
    def get_neighbours(self, x: int, y: int) -> list[tuple[int, int]]:
        neighbours = []
        if y - 1 >= 0:
            neighbours.append((x, y - 1))
        if x + 1 < self.width:
            neighbours.append((x + 1, y))
        if y + 1 < self.height:
            neighbours.append((x, y + 1))
        if x - 1 >= 0:
            neighbours.append((x - 1, y))
        return neighbours

    # neighbours WITH NO WALL SEPARATING US
    def get_open_neighbours(self, x: int, y: int) -> list[tuple[int, int, str]]:
        result = []
        if not self.grid[y][x] & NORTH:
            result.append((x, y - 1, "N"))
        if not self.grid[y][x] & EAST:
            result.append((x + 1, y, "E"))
        if not self.grid[y][x] & SOUTH:
            result.append((x, y + 1, "S"))
        if not self.grid[y][x] & WEST:
            result.append((x - 1, y, "W"))
        return result

    def open_passage(self, x: int, y: int, nextx: int, nexty: int) -> None:
        if nexty == y - 1:
            self.open_north(x, y)
        elif nextx == x + 1:
            self.open_east(x, y)
        elif nexty == y + 1:
            self.open_south(x, y)
        elif nextx == x - 1:
            self.open_west(x, y)

    # depth-first search with a stack (recursive backtracker)
    def dig_maze(self, visited: list[list[bool]], start_x: int, start_y: int) -> None:
        visited[start_y][start_x] = True
        stack = [(start_x, start_y)]
        while stack:
            x, y = stack[-1]

            options = []
            for nx, ny in self.get_neighbours(x, y):
                if not visited[ny][nx]:
                    options.append((nx, ny))

            if options:
                nx, ny = self.rng.choice(options)
                self.open_passage(x, y, nx, ny)
                visited[ny][nx] = True
                stack.append((nx, ny))
            # no unvisited neighbours, go back
            else:
                stack.pop()
