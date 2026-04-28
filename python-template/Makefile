.PHONY: install run test lint typecheck format clean

install:
	uv sync --all-groups
	uv run pre-commit install

run:
	uv run {{ project_slug_underscore }} run "$(task)"

test:
	uv run pytest

lint:
	uv run ruff check .

typecheck:
	uv run ty check src

format:
	uv run ruff format .

clean:
	rm -rf .venv .pytest_cache .ruff_cache htmlcov dist build artifacts
