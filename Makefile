.PHONY: install run test lint format security docker

install:
	python -m pip install -e ".[dev]"

run:
	uvicorn apps.api.app.main:app --reload

test:
	pytest

lint:
	ruff check .
	mypy apps connectors

format:
	ruff format .

security:
	bandit -r apps connectors

docker:
	docker compose up --build
