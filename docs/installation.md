# Installation

## Supported runtime

- Python 3.11 or newer

## Recommended local setup

```bash
cd open_cohort_factory
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev,yaml,parquet]"
```

## One-command bootstrap

```bash
./scripts/bootstrap_env.sh
```

The bootstrap script:

- creates `.venv` if missing
- upgrades core packaging tools
- installs the package in editable mode
- includes optional extras for testing and broader file-format support

## Minimal install

If you only need runtime support for CSV and JSON:

```bash
python -m pip install -e .
```

## Validation

```bash
PYTHONPATH=src .venv/bin/python -m open_cohort_factory validate-config examples/pipeline_config.json
```
