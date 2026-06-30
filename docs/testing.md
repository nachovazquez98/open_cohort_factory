# Testing

## Philosophy

The test suite is meant to prove that the framework core works end to end without
depending on domain-specific logic.

## What is covered

- config validation
- stage dependency resolution
- pipeline execution
- intermediate and final artifact writing
- manifest generation
- quality-report generation
- CLI execution against the example pipeline

## Run tests

```bash
cd open_cohort_factory
make test
```

## Why stdlib tests

The baseline suite uses `unittest` so the framework can be validated in restricted
or minimal environments without requiring `pytest`.
