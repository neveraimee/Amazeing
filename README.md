*This project has been created as part of the 42 curriculum by aimdoyle, mpankrat.*

# A-Maze-ing

## Description

A-Maze-ing generates a maze from a configuration file, solves it, saves it
to a text file and displays it in terminal!

- The maze settings can be set to **PERFECT=True** (exactly one path between two cells) or
  **PERFECT=False** (with alternative routes to our goal).
- A 42 is drawn in the center of the maze with fully closed cells.
- The shortest path from the entry to the exit cell is computed and written to
  the output file.
- The same seed will give the same maze.
- The maze generator is a reusable module.

## Instructions

Requirements: Python 3.10 or later.

```
make install      # install VENV and dependencies
make run          # run the program with config.txt
make debug        # run the program in the debugger
make lint         # flake8 & mypy with subject flags
make lint-strict  # flake8 & mypy --strict
make clean        # remove __pycache__ & .mypy_cache
```

To run our program manually:

```
python3 a_maze_ing.py config.txt
```

### Menu

After running "python3 a_maze_ing.py config.txt" our menu will display 4 options:

1. Re-generate a new maze (with a new random seed)
2. Show / Hide the shortest path (from the entry to the exit)
3. Rotate the wall colours
4. Quit

Typing something that is not a number gives a reprompt. Ctrl-C and
Ctrl-D exit cleanly.

## Configuration File

One `KEY=VALUE` per line. Empty lines and lines starting with `#` are
ignored.

| Key | Meaning | Example |
|---|---|---|
| `WIDTH` | Number of columns (whole number, at least 1) | `WIDTH=20` |
| `HEIGHT` | Number of rows (whole number, at least 1) | `HEIGHT=15` |
| `ENTRY` | Entry cell as `x,y` (inside the maze) | `ENTRY=0,0` |
| `EXIT` | Exit cell as `x,y` (inside the maze, different from `ENTRY`) | `EXIT=19,14` |
| `OUTPUT_FILE` | File the maze is written to | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for a perfect maze, `False` for a maze with loops | `PERFECT=True` |
| `SEED` | *(optional)* A whole number, setting the same seed displays the same maze. Default `42` | `SEED=42` |

Example `config.txt`:

```
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

Coordinates are `x,y`, with `0,0` at the top left. A missing key, a bad
value, an entry or exit outside the maze (or within the 42 pattern), or a
file that cannot be read or written all print a clear error message and stop
the program without a crash.

If the maze is too small to fit the 42 pattern, an error message is
printed and the maze is generated without it.

### Output File

Each cell is written as one hexadecimal digit. Each digit
is the sum of its **closed** walls (N = 1, E = 2, S = 4, W = 8), so
`F` (15) is a fully closed cell. We also display the entry
coordinates, the exit coordinates, and the shortest path as a string of the directions
`N`, `E`, `S`, `W`.

## Algorithms

### Generation: recursive backtracker DFS (depth-first search)

Starting from the entry cell, the generator keeps a stack and repeatedly
moves to a random unvisited neighbouring cells, knocking down the wall between the
two. When a cell has no unvisited neighbours left, it backs up one step
along the stack. When the stack is empty, every cell in our maze has been visited.

**Why this algorithm:**

- It always produces a **PERFECT** maze: every cell is reachable and there is
  exactly one path between the two cells.
- It is short, easy to explain and easy to test.
- It makes long, winding corridors, which emulate a classic maze.
- The 42 cells are set to "visited" at the start, so the
  digging goes around them and they stay fully closed.

### `PERFECT=False`

A **PERFECT** maze is always generated first so that every cell is connected. Then
every dead end (a cell with only one open side) gets one more wall opened.
This creates loops and leaves **no dead ends** at all. It never opens a wall
into the 42 cells.

### Solving: breadth-first search (BFS)

BFS explores the maze one step at a time from the entry, remembering where
each cell was reached from. The first time it reaches the exit, it has found
the shortest path. The path is rebuilt by walking back from the exit to the
entry.

## Reusable module (mazegen)

The maze generation lives in a single class, `MazeGenerator`, inside the file `mazegen.py`. It can be reused in another project.

### Install

A built package is at the root of this repository
(`mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz`):

```
pip install mazegen-1.0.0-py3-none-any.whl
```

To build the package again from the sources:

```
pip install build
python3 -m build
```

The files are created in `dist/`.

### Use

```python
from mazegen import MazeGenerator

# 1. Create a generator: choose the size and a seed
maze = MazeGenerator(width=20, height=15, seed=42)

# 2. Build the maze, starting the digging from cell (0, 0)
maze.generate(0, 0, perfect=False)

# 3. Look at the maze
print(maze.grid[0][0])      # the walls of the top-left cell

# 4. Get a solution: the shortest path from (0, 0) to (19, 14)
print(maze.solve((0, 0), (19, 14)))   # e.g. "EESENEEE..."
```

What you get:

| You write | What it does |
|---|---|
| `MazeGenerator(width, height, seed)` | Creates an empty maze where every wall is closed. The same `seed` always gives the same maze |
| `generate(x, y, perfect)` | Builds the maze. `perfect=True` (default): exactly one path between any two cells. `perfect=False`: more than one route between cells, and no dead ends |
| `maze.grid[y][x]` | The walls of one cell, as a number: N = 1, E = 2, S = 4, W = 8, added together for every wall that is **closed** (15 = fully closed) |
| `solve(start, goal)` | The shortest path as a string of `N`, `E`, `S`, `W` |
| `maze.blocked` | The cells of the 42 pattern. They stay fully closed |


## Team and project management

### Roles

- *aimdoyle*: maze generation and solving (`mazegen.py`), config file
  parsing and validation, output file, Makefile, packaging, documentation.
- *mpankrat*: terminal display and menu (`a_maze_ing.py`: tiles, colours,
  path drawing, menu loop).



### Planning and how it evolved


The planning was easy, we decided one of us builds the maze generator and solver, the
other builds the display. In practice, the first two weeks went mostly into
the core: the generator, the config validation, the output file, the
shortest-path solver and the non-perfect mode. That part was a lot of work
and went through several versions. For example, the first non-perfect mode
broke random walls and left too many dead ends, so it was replaced by a
method that opens every dead end instead. Along the way we also added the
seed option, a package for the generator, and lint and type checks.

The display was meant to be a later step, but my partner took it over
completely and built the terminal drawing, the colours and the menu, which
let me stay focused on the generator. Near the end we merged both parts,
then cleaned everything up together: docstrings, lint, error handling, the
Makefile, the package and this README.

### What worked well?

- Splitting the work in two: the reusable generator (`mazegen.py`) and the
  program that displays it (`a_maze_ing.py`). We rarely got in each other's way and had minimal merge conflicts throughout!!
- Using a seed, so any maze that had a problem could be reproduced exactly.
- Checking our work with the provided analyzer, `flake8` and `mypy`
  throughout, and not only at the end.
- Building the **PERFECT**=False maze on top of a perfect one, which guarantees
  every cell is connected.

  **What could be improved**

- We could have added lint, type hints and docstrings from the start, instead of as a
  cleanup step at the end.
- Write automated tests, for example for the walls and the solver, and not
  only try seeds by hand.


### Tools used

- Git and GitHub (one branch each, merged together)
- `flake8` and `mypy` for style and type checking
- A Python virtual environment
- `pdb` for debugging
- `maze_analyzer.py`, provided with the subject, to check the mazes


## Resources

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)

- [PEP 257, docstring conventions](https://peps.python.org/pep-0257/)
- [flake8](https://flake8.pycqa.org/) and [mypy](https://mypy.readthedocs.io/)


### How AI was used

AI was used as a
tutor to explain concepts such as bit flags, DFS, BFS and
packaging. All concepts we are fairly new to since neither of us had previous Python experience. The project
design and the code were written, tested and understood by the team.

## License

The code is released under the MIT license, see our LICENSE.md!

## Authors

˚₊‧*Aimée*‧₊˚.𝜗ৎ˚ and ˖*Rivers*⊹ ࣪ ˖