PYTHON ?= python3
VENV ?= .venv
VENV_PYTHON := $(VENV)/bin/python
VENV_PIP := $(VENV)/bin/pip

.PHONY: help venv install test validate demo clean

help:
	@echo "Targets:"
	@echo "  make venv      Create a local virtual environment"
	@echo "  make install   Install the package with dev extras"
	@echo "  make test      Run the stdlib test suite"
	@echo "  make validate  Validate the example config"
	@echo "  make demo      Run the example pipeline"
	@echo "  make clean     Remove example output"

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(VENV_PIP) install --upgrade pip setuptools wheel
	$(VENV_PIP) install -e ".[dev,yaml,parquet]"

test:
	PYTHONPATH=src $(VENV_PYTHON) -m unittest discover -s tests -p "test_*.py" -v

validate:
	PYTHONPATH=src $(VENV_PYTHON) -m open_cohort_factory validate-config examples/pipeline_config.json

demo:
	PYTHONPATH=src $(VENV_PYTHON) -m open_cohort_factory run examples/pipeline_config.json --run-id demo_run

clean:
	rm -rf examples/output
