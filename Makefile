.PHONY: help install test test-cov test-unit test-integration test-guardrails test-multilang lint format clean ci-test reports

# Default target
help:
	@echo "WooCommerce AI Support Agent - Evaluation Framework"
	@echo ""
	@echo "Available commands:"
	@echo "  make install           - Install dependencies"
	@echo "  make test              - Run all tests"
	@echo "  make test-cov          - Run tests with coverage report"
	@echo "  make test-unit         - Run component tests only"
	@echo "  make test-integration  - Run integration tests only"
	@echo "  make test-guardrails   - Run guardrail tests only"
	@echo "  make test-multilang    - Run multi-language tests only"
	@echo "  make test-layer1       - Run Layer 1 tests"
	@echo "  make test-layer2       - Run Layer 2 tests"
	@echo "  make test-layer3       - Run Layer 3 tests"
	@echo "  make test-layer4       - Run Layer 4 tests"
	@echo "  make test-layer5       - Run Layer 5 tests"
	@echo "  make lint              - Run linters (ruff, black, mypy)"
	@echo "  make format            - Format code with black and isort"
	@echo "  make clean             - Remove generated files"
	@echo "  make ci-test           - Run full CI suite"
	@echo "  make reports           - Generate HTML reports"

# Installation
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	@echo "✓ Dependencies installed"

install-dev:
	@echo "Installing with Poetry..."
	poetry install
	@echo "✓ Poetry environment ready"

# Testing
test:
	@echo "Running all tests..."
	pytest -v

test-cov:
	@echo "Running tests with coverage..."
	pytest --cov=evals --cov-report=html --cov-report=term -v
	@echo "✓ Coverage report generated in reports/coverage/"

test-unit:
	@echo "Running component tests..."
	pytest tests/component/ -v -m unit

test-integration:
	@echo "Running integration tests..."
	pytest tests/integration/ -v -m integration

test-guardrails:
	@echo "Running guardrail tests..."
	pytest -m guardrail -v

test-multilang:
	@echo "Running multi-language tests..."
	pytest -m multilang -v

test-layer1:
	@echo "Running Layer 1 tests..."
	pytest tests/component/layer1_input/ -v -m layer1

test-layer2:
	@echo "Running Layer 2 tests..."
	pytest tests/component/layer2_processing/ -v -m layer2

test-layer3:
	@echo "Running Layer 3 tests..."
	pytest tests/component/layer3_retrieval/ -v -m layer3

test-layer4:
	@echo "Running Layer 4 tests..."
	pytest tests/component/layer4_generation/ -v -m layer4

test-layer5:
	@echo "Running Layer 5 tests..."
	pytest tests/component/layer5_output/ -v -m layer5

test-core:
	@echo "Running core task tests..."
	pytest tests/integration/test_core_tasks.py -v

test-parallel:
	@echo "Running tests in parallel..."
	pytest -n auto -v

# Code quality
lint:
	@echo "Running linters..."
	@echo "→ ruff..."
	ruff check evals/ tests/
	@echo "→ black..."
	black --check evals/ tests/
	@echo "→ mypy..."
	mypy evals/
	@echo "✓ All linting passed"

format:
	@echo "Formatting code..."
	black evals/ tests/
	isort evals/ tests/
	@echo "✓ Code formatted"

type-check:
	@echo "Running type checks..."
	mypy evals/
	@echo "✓ Type checking passed"

# CI/CD
ci-test:
	@echo "Running full CI suite..."
	@echo "Step 1/5: Linting..."
	make lint
	@echo "Step 2/5: Component tests..."
	make test-unit
	@echo "Step 3/5: Integration tests..."
	make test-integration
	@echo "Step 4/5: Coverage check..."
	pytest --cov=evals --cov-fail-under=80
	@echo "Step 5/5: Regression detection..."
	python evals/pipelines/regression_check.py
	@echo "✓ CI suite passed"

# Reports
reports:
	@echo "Generating reports..."
	pytest --html=reports/test_report.html --self-contained-html
	@echo "✓ Reports generated in reports/"

metrics-report:
	@echo "Generating metrics report..."
	python evals/pipelines/report_generator.py
	@echo "✓ Metrics report available"

# Cleanup
clean:
	@echo "Cleaning up..."
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf htmlcov
	rm -rf reports/coverage
	rm -rf reports/*.html
	rm -rf .coverage
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	@echo "✓ Cleaned"

# Dataset generation
generate-datasets:
	@echo "Generating all test datasets (1,500 cases)..."
	python evals/datasets/generate_all.py
	@echo "✓ All datasets generated in data/"

generate-core:
	@echo "Generating core task datasets..."
	python -m evals.datasets.core_tasks
	@echo "✓ Core tasks generated"

generate-guardrails:
	@echo "Generating guardrail datasets..."
	python -m evals.datasets.guardrails
	@echo "✓ Guardrails generated"

generate-multiturn:
	@echo "Generating multi-turn datasets..."
	python -m evals.datasets.multi_turn
	@echo "✓ Multi-turn generated"

generate-edge:
	@echo "Generating edge case datasets..."
	python -m evals.datasets.edge_cases
	@echo "✓ Edge cases generated"

generate-multilang:
	@echo "Generating multi-language datasets..."
	python -m evals.datasets.multilang
	@echo "✓ Multi-language generated"

generate-stores:
	@echo "Generating store type datasets..."
	python -m evals.datasets.store_types
	@echo "✓ Store types generated"

# Baseline management
update-baseline:
	@echo "Updating baseline metrics..."
	python evals/pipelines/update_baseline.py
	@echo "✓ Baseline updated"

compare-baseline:
	@echo "Comparing against baseline..."
	python evals/pipelines/regression_check.py --verbose
	@echo "✓ Comparison complete"

# Documentation
docs:
	@echo "Building documentation..."
	mkdocs build
	@echo "✓ Documentation built in site/"

docs-serve:
	@echo "Serving documentation..."
	mkdocs serve

# Docker support
docker-build:
	@echo "Building Docker image..."
	docker build -t woo-evals:latest .
	@echo "✓ Docker image built"

docker-test:
	@echo "Running tests in Docker..."
	docker run --rm woo-evals:latest make test
	@echo "✓ Docker tests complete"

# Quick smoke test
smoke:
	@echo "Running smoke tests..."
	pytest tests/component/layer1_input/test_input_guard.py::test_basic_input_validation -v
	@echo "✓ Smoke test passed"
