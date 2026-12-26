PYTHON := python3
VENV := .venv

ifdef VIRTUAL_ENV
  ENV_BIN := $(VIRTUAL_ENV)/bin
  EXTRA_EXCLUDE := |$(notdir $(VIRTUAL_ENV))
  FLAKE8_EXTRA := --extend-exclude=$(notdir $(VIRTUAL_ENV))
else
  ENV_BIN := $(VENV)/bin
  EXTRA_EXCLUDE :=
  FLAKE8_EXTRA :=
endif

ENV_PYTHON = $(if $(wildcard $(ENV_BIN)/python),$(ENV_BIN)/python,$(PYTHON))
ENV_FLAKE8 = $(if $(wildcard $(ENV_BIN)/flake8),$(ENV_BIN)/flake8,flake8)
ENV_MYPY   = $(if $(wildcard $(ENV_BIN)/mypy),$(ENV_BIN)/mypy,mypy)

APP := a_maze_ing.py
CONFIG ?= config.txt

MYPY_FLAGS := --warn-return-any \
              --warn-unused-ignores \
              --ignore-missing-imports \
              --disallow-untyped-defs \
              --check-untyped-defs

MYPY_EXCLUDE := --exclude '(^|/)(\.venv|venv|build|dist$(EXTRA_EXCLUDE))/'

install:
ifndef VIRTUAL_ENV
	@test -d $(VENV) || $(PYTHON) -m venv $(VENV)
endif
	$(ENV_BIN)/pip install --upgrade pip
	$(ENV_BIN)/pip install flake8 mypy pytest build

run:
	$(ENV_PYTHON) $(APP) $(CONFIG)

debug:
	$(ENV_PYTHON) -m pdb $(APP) $(CONFIG)

lint:
	$(ENV_FLAKE8) $(FLAKE8_EXTRA) .
	$(ENV_MYPY) $(MYPY_FLAGS) $(MYPY_EXCLUDE) .

lint-strict:
	$(ENV_FLAKE8) $(FLAKE8_EXTRA) .
	$(ENV_MYPY) --strict $(MYPY_EXCLUDE) .

clean:
	find . \( -path ./$(VENV) -o -path ./.git $(if $(VIRTUAL_ENV),-o -path ./$(notdir $(VIRTUAL_ENV))) \) -prune -o -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist *.egg-info

fclean: clean
	rm -rf $(VENV)

re: fclean install

build: clean install
	$(ENV_PYTHON) -m build --wheel
	cp dist/mazegen-*.whl .
	@$(MAKE) clean

test:
	$(ENV_PYTHON) -m pytest -v

.PHONY: install run debug lint lint-strict clean fclean re build test