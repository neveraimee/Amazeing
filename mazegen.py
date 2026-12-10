from collections import deque
from random import Random


# OPENING THE CELL
NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

PATTERN_42 = [
    "X...XXX",
    "X.....X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
]

Grid = list[list[int]]


def open_north(grid: Grid, x: int, y: int) -> None:
    grid[y][x] -= NORTH
    grid[y - 1][x] -= SOUTH


def open_east(grid: Grid, x: int, y: int) -> None:
    grid[y][x] -= EAST
    grid[y][x + 1] -= WEST


def open_south(grid: Grid, x: int, y: int) -> None:
    grid[y][x] -= SOUTH
    grid[y + 1][x] -= NORTH


def open_west(grid: Grid, x: int, y: int) -> None:
    grid[y][x] -= WEST
    grid[y][x - 1] -= EAST


# check if neighbouring cells exists!!!! will it fall off the grid
def get_neighbours(x: int, y: int, width: int,
                   height: int) -> list[tuple[int, int]]:
    neighbours = []
    if y - 1 >= 0:
        neighbours.append((x, y - 1))  # append takes one thing so (()) N
    if x + 1 < width:
        neighbours.append((x + 1, y))  # E
    if y + 1 < height:
        neighbours.append((x, y + 1))  # S
    if x - 1 >= 0:
        neighbours.append((x - 1, y))  # W
    return neighbours


def open_passage(grid: Grid, x: int, y: int,
                 nextx: int, nexty: int) -> None:
    if nexty == y - 1:
        open_north(grid, x, y)
    elif nextx == x + 1:
        open_east(grid, x, y)
    elif nexty == y + 1:
        open_south(grid, x, y)
    elif nextx == x - 1:
        open_west(grid, x, y)


# neighbours WITH NO WALL SEPARATING US!!!!
def get_open_neighbours(grid: Grid,
                        x: int, y: int) -> list[tuple[int, int, str]]:
    result = []
    if not grid[y][x] & NORTH:
        result.append((x, y - 1, "N"))
    if not grid[y][x] & EAST:
        result.append((x + 1, y, "E"))
    if not grid[y][x] & SOUTH:
        result.append((x, y + 1, "S"))
    if not grid[y][x] & WEST:
        result.append((x - 1, y, "W"))
    return result


# takes the grid, visted cells, random gen, maze size, start cell
def dig_maze(grid: Grid, visited: list[list[bool]], rng: Random,
             width: int, height: int, start_x: int, start_y: int) -> None:
    visited[start_y][start_x] = True
    stack = [(start_x, start_y)]
    while stack:
        x, y = stack[-1]

        options = []  # find the not visited options!!
        for nx, ny in get_neighbours(x, y, width, height):
            if not visited[ny][nx]:
                options.append((nx, ny))

        if options:
            nx, ny = rng.choice(options)
            open_passage(grid, x, y, nx, ny)
            visited[ny][nx] = True
            stack.append((nx, ny))
        # if there are no unvisted neighbours go back
        else:
            stack.pop()


def find_path(grid: Grid,
              start: tuple[int, int], goal: tuple[int, int]) -> str:
    # cells waiting to be explored
    queue = deque([start])
    # came from stores holds the current cell and where we
    # came from and which direction
    # eg (2,0) = (1,0), "E"
    came_from: dict[tuple[int, int],
                    tuple[tuple[int, int], str] | None] = {start: None}
    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break
        for nx, ny, letter in get_open_neighbours(grid, x, y):
            if (nx, ny) not in came_from:
                came_from[(nx, ny)] = ((x, y), letter)
                queue.append((nx, ny))

    letters = []
    current = goal
    step = came_from[current]
    while step is not None:
        current, letter = step
        letters.append(letter)
    letters.reverse()
    return "".join(letters)


def get_42(width: int, height: int) -> set[tuple[int, int]]:
    rows = len(PATTERN_42)
    columns = len(PATTERN_42[0])

    if width < columns + 2 or height < rows + 2:
        print("Error: Maze too small for the 42 pattern")
        return set()

    center_x = (width - columns) // 2
    center_y = (height - rows) // 2

    cells = set()

    for r in range(rows):
        for c in range(columns):
            if PATTERN_42[r][c] == "X":
                cells.add((center_x + c, center_y + r))
    return cells


def remove_dead_ends(grid: Grid, rng: Random, width: int, height: int,
                     blocked: set[tuple[int, int]]) -> None:
    for y in range(height):
        for x in range(width):
            # we dont touch the 42 walls
            if (x, y) in blocked:
                continue
            open_cells = {(nx, ny) for nx, ny, letter
                          in get_open_neighbours(grid, x, y)}
            # a dead end has exactly 1
            if len(open_cells) != 1:
                continue
            # we list the neighbours that exist and have a wall in the way
            # these are the walls we COULD knock down
            closed = [(nx, ny)
                      for nx, ny in get_neighbours(x, y, width, height)
                      if (nx, ny) not in open_cells
                      and (nx, ny) not in blocked]

            # if we found one we can open, chose a random
            if closed:
                nx, ny = rng.choice(closed)
                open_passage(grid, x, y, nx, ny)


class MazeGenerator:
    def __init__(self, width: int, height: int, seed: int) -> None:
        self.width = width
        self.height = height
        self.grid = [[15 for i in range(width)] for i in range(height)]
        self.rng = Random(seed)
        self.blocked = get_42(width, height)

    def generate(self, start_x: int, start_y: int,
                 perfect: bool = True) -> None:

        # set all cells to false first
        visited = [[False for i in range(self.width)]
                   for i in range(self.height)]
        # mark 42 as visited
        for x, y in self.blocked:
            visited[y][x] = True
        dig_maze(self.grid, visited, self.rng, self.width, self.height,
                 start_x, start_y)

        if not perfect:
            remove_dead_ends(self.grid, self.rng, self.width, self.height,
                             self.blocked)

    def solve(self, start: tuple[int, int], goal: tuple[int, int]) -> str:
        return find_path(self.grid, start, goal)
