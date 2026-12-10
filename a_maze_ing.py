import os
import sys
import random
from mazegen import MazeGenerator, EAST, SOUTH


REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]

Grid = list[list[int]]


# write maze to .txt file
def write_maze(filename: str, grid: Grid, entry: tuple[int, int],
               exit_: tuple[int, int], path: str) -> None:
    with open(filename, "w") as f:
        for row in grid:
            f.write("".join(format(cell, "X") for cell in row) + "\n")
        f.write("\n")
        f.write(f"{entry[0]},{entry[1]}\n")
        f.write(f"{exit_[0]},{exit_[1]}\n")
        f.write(path + "\n")


def parse_coordinates(key: str, value: str) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} must look like x,y (got '{value}')")
    try:
        return int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(f"{key} must contain whole numbers (got '{value}')")


def check_inside(key: str, coordinates: tuple[int, int],
                 width: int, height: int) -> None:
    x, y = coordinates
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(f"{key} {x},{y} is outside the maze")


def validate_config(settings: dict[str, str]) -> tuple[int, int,
                                                       tuple[int, int],
                                                       tuple[int, int],
                                                       bool, str, int]:
    for key in REQUIRED_KEYS:
        if key not in settings:
            raise ValueError(f"missing key: {key}")
    try:
        width = int(settings["WIDTH"])
        height = int(settings["HEIGHT"])
    except ValueError:
        raise ValueError("WIDTH and HEIGHT must be whole numbers")
    if width < 1 or height < 1:
        raise ValueError("WIDTH and HEIGHT must be at least 1")
    entry = parse_coordinates("ENTRY", settings["ENTRY"])
    exit_ = parse_coordinates("EXIT", settings["EXIT"])
    check_inside("ENTRY", entry, width, height)
    check_inside("EXIT", exit_, width, height)
    if entry == exit_:
        raise ValueError("ENTRY and EXIT must be different")
    if settings["PERFECT"] not in ("True", "False"):
        raise ValueError("PERFECT must be True or False")
    perfect = settings["PERFECT"] == "True"
    output_file = settings["OUTPUT_FILE"]
    if not output_file:
        raise ValueError("OUTPUT_FILE must not be empty")

    # SEED settings
    seed = 42
    if "SEED" in settings:
        try:
            seed = int(settings["SEED"])
        except ValueError:
            raise ValueError("SEED must be a whole number")
    return width, height, entry, exit_, perfect, output_file, seed


# reads the config into a dict of text
def read_config(filename: str) -> dict[str, str]:
    settings = {}
    try:
        with open(filename, "r") as f:
            # counts lines so the error can display the line number
            for line_number, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ValueError(
                        f"line {line_number}: "
                        f"expected KEY=VALUE, got '{line}'")
                key, value = line.split("=", 1)
                settings[key.strip()] = value.strip()
    # open() can fail
    except OSError as error:
        raise ValueError(f"cannot read '{filename}': {error}")
    return settings


#  turn cells into tiles! (2width+1)x(2height+1) tiles
#  cell (x, y) lives at tile (2x+1, 2y+1)
#  1 = wall, 0 = open
def cells_to_tiles(grid: Grid, width: int, height: int) -> list[list[int]]:
    tiles = [[1 for i in range(2 * width + 1)] for i in range(2 * height + 1)]
    for y in range(height):
        for x in range(width):
            tx, ty = 2 * x + 1, 2 * y + 1
            # AIMEE FIX 1
            if grid[y][x] == 15:
                continue
            # the 42 cells should stay whole ^
            # the cell itself is always open
            tiles[ty][tx] = 0
            # only check east + south, the neighbour handles the other sides
            if not grid[y][x] & EAST:
                tiles[ty][tx + 1] = 0
            if not grid[y][x] & SOUTH:
                tiles[ty + 1][tx] = 0
    return tiles


PATH_TILE = "  "


# AIMEE FIX 4
def set_colors(wall: str, entry: str, exit_: str, solution: str) -> list[str]:
    return [wall, entry, exit_, solution]


DIRECTIONS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def path_to_tiles(entry: tuple[int, int], path: str) -> set[tuple[int, int]]:
    tx, ty = 2 * entry[0] + 1, 2 * entry[1] + 1
    tiles = {(tx, ty)}
    for letter in path:
        dx, dy = DIRECTIONS[letter]
        tiles.add((tx + dx, ty + dy))
        tx, ty = tx + 2 * dx, ty + 2 * dy
        tiles.add((tx, ty))
    return tiles


def draw_maze(grid: Grid, w: int, h: int, entry: tuple[int, int],
              exit_: tuple[int, int], colors: list[str],
              path: str = "") -> None:
    tiles = cells_to_tiles(grid, w, h)
    entry_tile = (2 * entry[0] + 1, 2 * entry[1] + 1)
    exit_tile = (2 * exit_[0] + 1, 2 * exit_[1] + 1)
    path_tiles = path_to_tiles(entry, path) if path else set()
    for ty, row in enumerate(tiles):
        line = ""
        for tx, tile in enumerate(row):
            if (tx, ty) == entry_tile:
                line += colors[1]
            elif (tx, ty) == exit_tile:
                line += colors[2]
            elif (tx, ty) in path_tiles:
                line += colors[3]
            elif tile:
                line += colors[0]
            else:
                line += PATH_TILE
        print(line)


#  program must run with: python3 a_maze_ing.py config.txt
def main() -> None:
    CURR_SEED = 42
    CURR_DECISION = 0
    if len(sys.argv) < 2:
        print("Error: Please run with 'python3 a_maze_ing.py config.txt'")
        return
    try:
        settings = read_config(sys.argv[1])
        width, height, entry, exit_, perfect, output_file, seed = \
            validate_config(settings)
    except ValueError as error:
        print(f"Error: {error}")
        return

    maze = MazeGenerator(width, height, seed)
    if entry in maze.blocked or exit_ in maze.blocked:
        print("Error: ENTRY and EXIT must not be inside the '42' pattern")
        return
    maze.generate(entry[0], entry[1], perfect)
    path = maze.solve(entry, exit_)
    write_maze(output_file, maze.grid, entry, exit_, path)

    WHITE = "\033[47m  \033[0m"
    GREEN = "\033[42m  \033[0m"
    RED = "\033[41m  \033[0m"
    BLUE = "\033[44m  \033[0m"
    PURPLE = "\033[46m  \033[0m"
    colors = set_colors(WHITE, GREEN, RED, BLUE)

    while True:
        os.system("clear")
        print("=== Maze ===")
        if CURR_DECISION == 0:
            draw_maze(maze.grid, width, height, entry, exit_, colors)
        elif CURR_DECISION == 2:
            draw_maze(maze.grid, width, height, entry, exit_, colors, path)

        print("1. Generate new maze")
        print("2. Show/hide shortest path from start to exit")
        print("3. Change maze wall colors")
        print("4. Exit")
        # AIMEE FIX 2
        # user input should be in a try
        try:
            next_decision = int(input("What would you like to do? "))
        except (ValueError, EOFError):
            continue
        if next_decision == 1:
            os.system("clear")
            CURR_SEED = random.randint(0, 5000)
            CURR_DECISION = 0
            maze = MazeGenerator(width, height, CURR_SEED)
            maze.generate(entry[0], entry[1], perfect)
            path = maze.solve(entry, exit_)
            write_maze(output_file, maze.grid, entry, exit_, path)
            draw_maze(maze.grid, width, height, entry, exit_, colors)
        elif next_decision == 2:
            # regenerate a maze with the same seed but it will
            # print it out with the path displayed
            # AIMEE FIX 3 SHOW/HIDE PATH
            CURR_DECISION = 0 if CURR_DECISION == 2 else 2
        elif next_decision == 3:
            if colors[0] == PURPLE:
                colors = set_colors(WHITE, GREEN, RED, BLUE)
            else:
                colors = set_colors(PURPLE, GREEN, RED, BLUE)

        elif next_decision == 4:
            os.system("clear")
            break


if __name__ == "__main__":
    main()
