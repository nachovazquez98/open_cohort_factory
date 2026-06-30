# Scalability And Modularity

## Core idea

The framework is meant to scale by separating three layers:

1. framework core
2. project-specific stage packages
3. environment-specific runtime configuration

If those layers stay separate, the same orchestration model can move from a local
prototype to a larger production repository without rewriting the framework.

## How it scales

### Stage boundaries

Each stage should do one clear thing:

- load-ready projection
- filtering
- joining
- aggregation
- feature derivation
- final schema enforcement

This makes pipelines easier to parallelize conceptually, test independently, and
replace incrementally.

### Async execution

`PipelineRunner` now supports both:

- `run(...)`
- `run_async(...)`

Why that matters:

- synchronous execution is enough for simple local pipelines
- async execution gives a clean path for I/O-heavy stages
- custom stages can implement `run_async(...)` when they need concurrent calls to
  APIs, storage systems, or remote services

Important:

- the framework still executes stages in dependency order
- async support does not magically parallelize dependent stages
- it does make the contract ready for larger runtimes and non-blocking integrations

### External stage modules

The framework supports registering stage classes from another module:

```bash
PYTHONPATH=src .venv/bin/python -m open_cohort_factory run config.json \
  --run-id demo \
  --stage-module my_project.stages
```

That means:

- the framework package stays generic
- your domain logic can live in a separate repository or package
- changing business rules does not require editing the framework core

## Recommended scaling pattern

### Keep the framework package stable

Only place reusable code here:

- config contracts
- stage interfaces
- generic stage library
- artifacts
- validation
- reports

### Move domain logic out

Create a second package such as:

```text
my_project_pipeline/
  stages/
  mappings/
  configs/
  tests/
```

That project can depend on `open_cohort_factory` and register its own stage module.

### Version your contracts

When a project evolves, the main things that should be versioned are:

- source dataset contracts
- output schema contracts
- stage parameters
- artifact format expectations

## What to avoid

- mixing source-table names into the framework core
- putting thresholds or business policies into built-in stages
- making one stage do many unrelated transformations
- hiding project behavior inside untracked notebooks or shell glue
