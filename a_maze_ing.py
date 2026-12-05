import os
import sys
from maze_generator import MazeGenerator, NORTH, EAST, SOUTH, WEST


# write maze to .txt file
def write_maze(filename, grid, entry, exit, path) -> None:
    with open(filename, "w") as f:
        for row in grid:
            f.write("".join(format(cell, "X") for cell in row) + "\n")
        f.write("\n")
        f.write(f"{entry[0]},{entry[1]}\n")
        f.write(f"{exit[0]},{exit[1]}\n")
        f.write(path + "\n")


#turn cells into tiles! a width x height maze becomes (2width+1)x(2height+1) tiles
#cell (x, y) lives at tile (2x+1, 2y+1), the tiles between cells are walls or gaps
#1 = wall, 0 = open
def cells_to_tiles(grid, width, height) -> list[list[int]]:
    tiles = [[1 for i in range(2 * width + 1)] for i in range(2 * height + 1)]
    for y in range(height):
        for x in range(width):
            tx, ty = 2 * x + 1, 2 * y + 1
            tiles[ty][tx] = 0 #the cell itself is always open
            #only check east + south, the neighbour handles the other sides
            if not grid[y][x] & EAST:
                tiles[ty][tx + 1] = 0
            if not grid[y][x] & SOUTH:
                tiles[ty + 1][tx] = 0
    return tiles


# ansi background colours! two spaces per tile so the blocks come out square
WALL_TILE = "\033[47m  \033[0m"   # white
PATH_TILE = "  "
ENTRY_TILE = "\033[42m  \033[0m"  # green
EXIT_TILE = "\033[41m  \033[0m"   # red


def draw_maze(grid, width, height, entry, exit) -> None:
    tiles = cells_to_tiles(grid, width, height)
    entry_tile = (2 * entry[0] + 1, 2 * entry[1] + 1)
    exit_tile = (2 * exit[0] + 1, 2 * exit[1] + 1)
    for ty, row in enumerate(tiles):
        line = ""
        for tx, tile in enumerate(row):
            if (tx, ty) == entry_tile:
                line += ENTRY_TILE
            elif (tx, ty) == exit_tile:
                line += EXIT_TILE
            elif tile:
                line += WALL_TILE
            else:
                line += PATH_TILE
        print(line)


















#program must run with: python3 a_maze_ing.py config.txt
def main() -> None:
    if len(sys.argv) < 2:
        print("Error: Please run with 'python3 a_maze_ing.py config.txt'")
        return

    config_filename = sys.argv[1]

    #checking the config file exists (incase someone passes a bs name)
    if not os.path.exists(config_filename):
        print(f"Error: The file '{config_filename}' could not be found")
        return

    #parsing the config file
    print(f"Reading the configuration from {config_filename}...")

    config_settings = {}

    with open(config_filename, "r") as inthefile: #read the config file
        for line in inthefile:
            line = line.strip() #removes whitespace
            if not line or line.startswith("#"): #if the line is empty or a comment
                continue 

            if "=" in line: #we want to split on the = to seperate width from 20
                key, value = line.split("=", 1) #1 incase multiple = are passed!!

                config_settings[key.strip()] = value.strip() #strip whitespace and store

    print(f"Saved settings: {config_settings}")

    #now im converting WIDTH and HEIGHT into actual intergers
    #Row = Vertical stack (Height / Y)
    #Column = Horizontal width (Width / X)
    try:
        width = int(config_settings.get("WIDTH", "0")) #use a 0 to avoid a crash if no width/height available
        height = int(config_settings.get("HEIGHT", "0"))
        print(f"Converted width: {width} (Type: {type(width)})") #type class will display the data type of width
        print(f"Converted height: {height} (Type: {type(height)})")
    except ValueError:
        print("Error: WIDTH and HEIGHT must be of interger type")
        return



    # PARSING ENTRY AND EXIT POINTS
    entry_str = config_settings.get("ENTRY", "0,0")
    entry_x, entry_y = map(int, entry_str.split(","))
    #^map function is like a stamp apply x to x amount of x

    exit_str = config_settings.get("EXIT", "19,14") #20,15
    exit_x, exit_y = map(int, exit_str.split(","))

    # generate maze
    gen = MazeGenerator(width, height, seed=42)
    maze_grid = gen.generate(entry_x, entry_y)

    #print(get_open_neighbours(maze_grid, 0, 0))
    output_file = config_settings.get("OUTPUT_FILE", "maze.txt")
    write_maze(output_file, maze_grid, (entry_x, entry_y), (exit_x, exit_y), "")

    print()
    print("=== Maze preview ===")
    draw_maze(maze_grid, width, height, (entry_x, entry_y), (exit_x, exit_y))









if __name__ == "__main__":
    main()

    
    
