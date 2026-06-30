# Open Cohort Factory

`open_cohort_factory` is a clean, open-source-friendly framework scaffold for building
cohort-based feature pipelines without carrying proprietary business logic, internal
table names, or vendor runtime dependencies.

This package is intentionally generic:

- it orchestrates stage-based tabular pipelines
- it loads portable config from JSON, TOML, or YAML
- it reads and writes open file formats through `pandas`
- it generates manifests and lightweight quality reports
- it ships built-in reusable stages for common tabular operations

It does not embed domain logic. Teams are expected to add their own stages or compose
the built-in ones in a new repository.

## What this project is and is not

This project is:

- a reusable orchestration layer for cohort-based tabular pipelines
- a clean place to define pipeline contracts, stages, artifacts, and reports
- a scaffold you can publish or fork into another repository

This project is not:

- a migration wrapper around the proprietary code in the parent repository
- a domain implementation of risk, lending, or customer policy rules
- a hidden dependency on internal filesystems, Spark runtimes, or vendor SDKs

## Why this exists

Many internal data projects mix together:

- business rules
- platform adapters
- orchestration
- temporary artifacts
- output contracts

This scaffold separates those concerns. The framework handles the reusable mechanics,
while domain-specific logic stays in independent stages that can live outside the
framework core.

## Project layout

```text
open_cohort_factory/
  pyproject.toml
  README.md
  docs/
  examples/
  src/open_cohort_factory/
  tests/
```

## Included capabilities

- portable pipeline config
- stage registry
- source loading and sink writing
- run manifest generation
- quality profiling
- built-in generic stages:
  - `identity`
  - `select_columns`
  - `rename_columns`
  - `filter_rows`
  - `join`
  - `aggregate`
  - `sort_rows`
  - `finalize_columns`

## Quickstart

Create a local environment and install everything needed for development:

```bash
cd open_cohort_factory
./scripts/bootstrap_env.sh
```

Or do it manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev,yaml,parquet]"
```

Validate config:

```bash
PYTHONPATH=src .venv/bin/python -m open_cohort_factory validate-config examples/pipeline_config.json
```

Run the example pipeline:

```bash
PYTHONPATH=src .venv/bin/python -m open_cohort_factory run examples/pipeline_config.json --run-id demo_run
```

Describe the resolved pipeline:

```bash
PYTHONPATH=src .venv/bin/python -m open_cohort_factory describe-config examples/pipeline_config.json
```

Run the test suite:

```bash
make test
```

## Config model

At a high level, a pipeline config declares:

- metadata about the pipeline
- sources and how to load them
- ordered stages
- output policy

See [examples/pipeline_config.json](examples/pipeline_config.json) for a working
example and [docs/architecture.md](docs/architecture.md) for the design rationale.

## Extension model

To add project-specific logic without contaminating the framework core:

1. create a new stage class that inherits `PipelineStage`
2. register it in `StageRegistry`
3. reference it in pipeline config using a new stage `kind`

This keeps the framework reusable and the business logic isolated.

## Documentation

- [Architecture](docs/architecture.md)
- [Installation](docs/installation.md)
- [Scalability](docs/scalability.md)
- [Adapting To A New Project](docs/adapting_to_new_project.md)
- [Naming Conventions](docs/naming_conventions.md)
- [Testing](docs/testing.md)
- [Extension Points](docs/extension_points.md)
- [Publishing Notes](docs/publishing.md)
