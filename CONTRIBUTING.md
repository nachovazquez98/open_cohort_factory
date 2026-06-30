# Contributing

## Development setup

```bash
cd open_cohort_factory
make install
```

If you prefer running the bootstrap script directly:

```bash
./scripts/bootstrap_env.sh
```

## Test workflow

The baseline test suite uses the Python standard library so contributors can run
tests even when `pytest` is not available:

```bash
make test
```

Optional developer extras still include `pytest` for teams that want richer local
workflows.

## Design rules

- keep framework code generic
- do not introduce business rules into the core package
- prefer explicit config over hidden runtime state
- preserve portability across repositories and environments
