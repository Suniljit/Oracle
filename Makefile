# Run `make` to list the commands. Works with GNU Make 3.81, which macOS ships.

.DEFAULT_GOAL := help
.PHONY: help setup dev check

help: ## List the commands
	@awk -F ':.*## ' '/^[a-z-]+:.*## / { printf "  make %-7s %s\n", $$1, $$2 }' Makefile

setup: ## Install all dependencies
	cd backend && uv sync
	cd frontend && npm ci

dev: ## Run Oracle, then open http://localhost:5180
	@sh scripts/dev.sh

check: ## Run lint, type checks, tests and the front end build
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest
	cd frontend && npm run build
