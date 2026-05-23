.PHONY: install test clean run report

# Install dependencies
install:
	pip install -r requirements.txt

# Run tests
test:
	pytest tests/ -v --cov=src --cov-report=html

# Run full pipeline
run:
	python scripts/run_pipeline.py

# Generate EDA report
report:
	python scripts/generate_report.py

# Clean cache files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	rm -rf .pytest_cache/
	rm -rf htmlcov/

# Format code
format:
	black src/ tests/ scripts/

# Lint code
lint:
	flake8 src/ tests/ scripts/

# Type checking
typecheck:
	mypy src/

# All checks
check: format lint typecheck test

# Create project structure
create_structure:
	mkdir -p data/raw data/processed models reports notebooks tests src scripts
	touch src/__init__.py tests/__init__.py