.PHONY: install dev run test lint format clean help

# Default target
help:
	@echo "Agency Management Platform - Available Commands"
	@echo ""
	@echo "  make install    Install production dependencies"
	@echo "  make dev        Install development dependencies"
	@echo "  make run        Run the Streamlit application"
	@echo "  make test       Run tests with coverage"
	@echo "  make lint       Run linting checks"
	@echo "  make format     Format code with black and isort"
	@echo "  make clean      Remove cache and build files"
	@echo "  make help       Show this help message"
	@echo ""

# Install production dependencies
install:
	pip install -r requirements.txt

# Install development dependencies
dev:
	pip install -e ".[dev]"
	pre-commit install

# Run the application
run:
	streamlit run app.py

# Run with specific port
run-port:
	streamlit run app.py --server.port $(PORT)

# Run tests
test:
	pytest -v --cov=. --cov-report=term-missing --cov-report=html

# Run linting
lint:
	flake8 . --max-line-length=100 --exclude=venv,__pycache__,.git
	mypy . --ignore-missing-imports

# Format code
format:
	black . --line-length=100
	isort . --profile=black --line-length=100

# Check formatting without changes
format-check:
	black . --check --line-length=100
	isort . --check-only --profile=black --line-length=100

# Clean cache and build files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	rm -rf htmlcov/ build/ dist/ 2>/dev/null || true

# Create distribution
build:
	python -m build

# Docker commands (if Dockerfile exists)
docker-build:
	docker build -t agency-management-platform .

docker-run:
	docker run -p 8501:8501 agency-management-platform
