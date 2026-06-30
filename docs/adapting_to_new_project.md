# Adapting The Framework To A New Project

## The main concept

The framework is not the project logic.

The framework gives you:

- the pipeline contract
- execution flow
- stage lifecycle
- artifacts
- reporting

Your project adds:

- the business meaning
- custom feature rules
- source mappings
- output schema requirements

## What usually changes in a new project

### 1. Source definitions

You will almost always change:

- file paths
- input formats
- primary keys
- column names

Those changes belong in config, not in the framework core.

### 2. Stages

You may:

- replace built-in stages with custom ones
- add new feature stages
- split a large stage into multiple smaller ones
- insert validation stages between transformations

### 3. Output contracts

You can change:

- final dataset name
- column ordering
- output format
- artifact retention policy

## What should stay stable

These parts should remain reusable across projects:

- `PipelineConfig`
- `PipelineRunner`
- `StageRegistry`
- `PipelineStage`
- `StageContext`
- generic artifact and quality-report generation

## Common adaptation workflow

1. Copy `open_cohort_factory` into its own repository or install it as a dependency.
2. Create a project package with its own custom stages.
3. Register those stages with `--stage-module` or directly in Python.
4. Write project-specific configs.
5. Keep project mappings and business rules outside the framework core.

## What can be added

- custom stage libraries
- richer validation rules
- backend adapters for Spark, DuckDB, Polars, or databases
- lineage emitters
- observability hooks
- stronger schema contracts

## What can be modified safely

- built-in docs
- packaging metadata
- CLI ergonomics
- artifact naming conventions
- quality-report detail level

## What should not be personalized inside the core

- domain thresholds
- hardcoded internal identifiers
- specific source-system taxonomies
- model-specific feature names

## If a team asks “what do we need to change?”

The short answer is:

- change config first
- add or replace stages second
- only change the framework core if the change is generic and reusable
