.DEFAULT_GOAL := help

CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RESET := \033[0m

##@ General

.PHONY: help

help: ## Show available targets
	@printf "\n$(CYAN)Usage:$(RESET) make $(CYAN)<goal>$(RESET)\n\n"
	@awk 'BEGIN {FS = ":.*## "} \
		/^##@ / {printf "\n$(YELLOW)%s$(RESET)\n", substr($$0, 5)} \
		/^[a-zA-Z_-]+:.*## / {printf "  $(CYAN)%-15s$(RESET) %s\n", $$1, $$2}' \
		$(MAKEFILE_LIST)

##@ Setup

.PHONY: install install-hooks upgrade

install: ## Install project dependencies
	@printf "$(YELLOW)==>$(RESET) Installing dependencies\n"
	uv sync
ifneq ($(filter install,$(MAKECMDGOALS)),)
	@printf "\nTo run pycalc directly in this shell:\n"
	@printf "  source .venv/bin/activate\n  pycalc\n"
	@printf "\nOr run without activating:\n  uv run pycalc\n"
endif

install-hooks: ## Install the Git pre-commit hook
	@printf "$(YELLOW)==>$(RESET) Installing Git hooks\n"
	./scripts/install-hooks.sh

upgrade: ## Upgrade locked dependencies and sync the environment
	uv lock --upgrade
	uv sync --locked

##@ Development

.PHONY: run calc format version docs

version: ## Print the installed calculator version
	@uv run pycalc --version

run: ## Start the interactive calculator
	@uv run pycalc -i

calc: ## Evaluate a single expression from EXPR
	@uv run pycalc -- "$$EXPR"

format: ## Format Python files with Ruff
	@printf "$(YELLOW)==>$(RESET) Formatting Python files\n"
	uv run ruff format .

# pdoc skips modules that pycalc does not export, so name each one.
MODULES := $(filter-out %.__init__ %.__main__,\
	$(patsubst src/pycalc/%.py,pycalc.%,$(wildcard src/pycalc/*.py)))

docs: ## Generate HTML code reference in site/
	uv run --locked --with 'pdoc>=16,<17' pdoc \
		pycalc pycalc.formatters $(MODULES) --output-directory site
	@printf "Open site/index.html to browse the code reference.\n"

##@ Packaging

.PHONY: build release publish

build: lock-check ## Build the source archive and wheel in dist/
	uv build

release: ## Tag the current version and draft its GitHub release
	@uv run --locked python scripts/release.py draft

publish: ## Publish the drafted GitHub release for the current version
	@uv run --locked python scripts/release.py publish

##@ Checks

.PHONY: check lock-check format-check typecheck lint test coverage

check: export UV_LOCKED := true
check: lock-check format-check typecheck lint coverage ## Run all project checks

lock-check: ## Verify uv.lock without modifying it
	uv lock --check

format-check: install ## Check Python formatting
	@printf "$(GREEN)==>$(RESET) Checking formatting\n"
	uv run ruff format --check .

typecheck: install ## Run mypy type checks
	@printf "$(GREEN)==>$(RESET) Running type checks\n"
	uv run mypy .

lint: install ## Check Python style with Ruff
	@printf "$(GREEN)==>$(RESET) Checking lint\n"
	uv run ruff check .

test: install ## Run the pytest suite
	@printf "$(GREEN)==>$(RESET) Running tests\n"
	uv run pytest

coverage: install ## Run tests with branch coverage and an HTML report
	uv run pytest --cov --cov-report=term-missing --cov-report=html

##@ Cleanup

.PHONY: clean

clean: ## Remove untracked build artifacts and tool caches
	@printf "$(YELLOW)==>$(RESET) Cleaning build artifacts\n"
	git clean -fdx -- \
		':(glob)**/__pycache__' ':(glob)**/*.py[co]' ':(glob)**/*.egg-info' \
		':(top)build' ':(top)dist' ':(top)wheels' ':(top)site' \
		':(top).mypy_cache' ':(top).pytest_cache' ':(top).ruff_cache' \
		':(top).coverage' ':(top)htmlcov' ':(exclude,top).venv'
	find . \( -name .git -o -name .venv \) -prune -o -type d \
		\( -name __pycache__ -o -name '*.egg-info' -o -path ./build \
		-o -path ./dist -o -path ./wheels -o -path ./site -o -path ./.mypy_cache \
		-o -path ./.pytest_cache -o -path ./.ruff_cache -o -path ./htmlcov \) \
		-prune -exec find {} -depth -type d -empty -delete \;

##@ Tools

.PHONY: install-cli uninstall-cli docs-check audit dist-check

install-cli: ## Install the editable CLI in an isolated uv tool environment
	uv tool install --editable .

uninstall-cli: ## Remove the pycalc tool installed by uv
	uv tool uninstall pycalc

docs-check: ## Check local Markdown links and run Python examples
	uv run --locked pytest tests/test_docs.py

audit: ## Audit locked dependencies for known vulnerabilities
	uv audit --locked

dist-check: build ## Check package metadata and the installed wheel
	uv run --locked python scripts/check_dist.py
