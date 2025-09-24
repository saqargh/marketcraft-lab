.PHONY: setup seed backtest ui test lint


PY := $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || command -v python3)
PYTHON := $(PY)
PIP := $(shell dirname $(PY))/pip
PROJECT_DIR := $(shell pwd)

setup:
	$(PIP) install -U pip
	$(PIP) install -e ".[dev]"

seed:
	$(PY) -m market.simulator.datasets --seed

backtest:
	$(PY) evals/run_backtest.py --config configs/backtest.yaml

ui:
	$(PY) -m streamlit run ui/dashboard/app.py

lint:
	$(PY) -m ruff check .
	$(PY) -m black --check .
	$(PY) -m mypy .

test:
	make lint || true
	$(PY) -m pytest -q
