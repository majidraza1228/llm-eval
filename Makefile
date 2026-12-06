PYTHON ?= .venv/bin/python

.PHONY: install lint lint-fix typecheck test test-coverage verify secrets-scan factory-trace

install:
	python3.12 -m venv .venv
	.venv/bin/pip install -e ".[dev]" -q

lint:
	.venv/bin/ruff check .

lint-fix:
	.venv/bin/ruff check --fix .

typecheck:
	.venv/bin/mypy src tests

test:
	.venv/bin/pytest

test-coverage:
	.venv/bin/pytest --cov --cov-report=term-missing

verify:
	node scripts/factory/scan-secrets.mjs --all
	.venv/bin/ruff check .
	.venv/bin/mypy src tests
	.venv/bin/pytest --cov --cov-report=term-missing

secrets-scan:
	node scripts/factory/scan-secrets.mjs --all

factory-trace:
	node scripts/factory/trace-report.mjs $(ARGS)
