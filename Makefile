.PHONY: help install check test coverage analysis notebooks

help:
	@echo "install    Sync the locked Python environment"
	@echo "check      Run Ruff, mypy and the test suite"
	@echo "test       Run the offline tests"
	@echo "coverage   Measure statement and branch coverage"
	@echo "analysis   Rebuild metrics and figures"
	@echo "notebooks  Execute each notebook in a fresh kernel"

install:
	uv sync --locked --python 3.12

check:
	uv run --locked ruff check .
	uv run --locked mypy src
	uv run --locked pytest

test:
	uv run --locked pytest

coverage:
	uv run --locked pytest --cov=pi3k --cov-report=term-missing --cov-report=html --cov-fail-under=95

analysis:
	uv run --locked pi3k-evaluate

notebooks:
	uv run --locked python notebooks/check.py
