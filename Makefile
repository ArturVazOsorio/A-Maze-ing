PYTHON := python3
VENV := .venv
VENV_BIN := $(VENV)/bin
VENV_PYTHON := $(VENV_BIN)/python
VENV_PIP := $(VENV_BIN)/pip

APP := a_maze_ing.py
CONFIG ?= config.txt

MYPY_FLAGS  := --warn-return-any \
               --warn-unused-ignores \
               --ignore-missing-imports \
               --disallow-untyped-defs \
               --check-untyped-defs



install:
	$(PYTHON) -m venv $(VENV)
	$(VENV_PIP) install --upgrade pip
	$(VENV_PIP) install flake8 mypy pytest build

run:
	$(VENV_PYTHON) $(APP) $(CONFIG)

debug:
	$(VENV_PYTHON) -m pdb $(APP) $(CONFIG)

lint:
	$(VENV_BIN)/flake8 .
	$(VENV_BIN)/mypy $(MYPY_FLAGS) --exclude '(^|/)(\.venv|venv|build|dist)/' .

lint-strict:
	$(VENV_BIN)/flake8 .
	$(VENV_BIN)/mypy $(MYPY_FLAGS) --strict --exclude '(^|/)(\.venv|venv|build|dist)/' .

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist *.egg-info

fclean: clean
	rm -rf $(VENV)

re: fclean install

build: clean
	$(VENV_PYTHON) -m build --wheel
	cp dist/mazegen-1.0.0-py3-none-any.whl .
	
teste:
	$(VENV_PYTHON) -m pytest -v

.PHONY: install run debug lint lint-strict clean fclean re teste build
