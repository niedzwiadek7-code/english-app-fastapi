.PHONY: help dev prod lint format check install clean test test-unit test-integration

# Default target
help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Development
dev: ## Run the application in development mode with hot reload
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
prod: ## Run the application in production mode
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# Code quality
lint: ## Run linters and fix fixable issues (ruff check)
	ruff check --fix app/

format: ## Format code with ruff
	ruff format app/

check: lint format ## Run all code quality checks (lint and format)

# Dependencies
install: ## Install dependencies from pyproject.toml
	uv sync

# Testing
test-unit: ## Run unit tests
	python -m pytest -v app -m unit

test-integration: ## Run integration tests
	uv run --env-file .env.integration -- python -m pytest -v app -m integration

# Cleanup
clean: ## Remove Python cache files and build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	rm -rf build/ dist/ *.egg
