import sys
from mazegen import MazeGenerator

# write maze to .txt file
def write_maze(filename, grid, entry, exit_, path) -> None:
    with open(filename, "w") as f:
        for row in grid:
            f.write("".join(format(cell, "X") for cell in row) + "\n")
        f.write("\n")
        f.write(f"{entry[0]},{entry[1]}\n")
        f.write(f"{exit_[0]},{exit_[1]}\n")
        f.write(path + "\n")


REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]


def parse_coordinates(key, value) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} must look like x,y (got '{value}')")
    try:
        return int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(f"{key} must contain whole numbers (got '{value}')")


def check_inside(key, coordinates, width, height) -> None:
    x, y = coordinates
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(f"{key} {x},{y} is outside the maze")


def validate_config(settings):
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

    #3x3 checkin
    seed = 42
    if "SEED" in settings:
        try:
            seed = int(settings["SEED"])
        except ValueError:
            raise ValueError("SEED must be a whole number")
    return width, height, entry, exit_, perfect, output_file, seed


# reads the config into a dict of text
def read_config(filename) -> dict[str, str]:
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
                        f"line {line_number}: expected KEY=VALUE, got '{line}'")
                key, value = line.split("=", 1)
                settings[key.strip()] = value.strip()
    # open() can fail
    except OSError as error:
        raise ValueError(f"cannot read '{filename}': {error}")
    return settings







#program must run with: python3 a_maze_ing.py config.txt
def main() -> None:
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

    print("=== Maze preview ===")
    for row in maze.grid:
        print(" ".join(format(cell, "X") for cell in row))








if __name__ == "__main__":
    main()

    
    