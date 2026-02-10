.PHONY: install dev test lint format clean run

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest

test-unit:
	pytest tests/unit/

test-integration:
	pytest tests/integration/ -m integration

lint:
	ruff check .
	black --check .

format:
	ruff check --fix .
	black .

clean:
	rm -rf build/ dist/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +

run:
	python -m aruba-central
