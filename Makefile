PYTHON = python3
VENV = venv
BIN = $(VENV)/bin
CONFIG = config.txt
SOURCE = .

.PHONY: install run debug clean lint lint-strict build

install:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip 
	$(BIN)/pip install flake8 mypy

build: install
	$(SOURCE) $(BIN)/activate
	$(BIN)/pip install build
	$(BIN)/python -m build

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	rm -rf __pycache__ .mypy_cache
	find . -name "*.pyc" -not -path "./$(VENV)/*" -delete

lint:
	$(BIN)/flake8 .
	$(BIN)/mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	$(BIN)/flake8 .
	$(BIN)/mypy . --strict
