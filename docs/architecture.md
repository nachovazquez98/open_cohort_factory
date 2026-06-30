# Architecture

## Goal

`open_cohort_factory` exists to provide reusable orchestration for cohort-oriented
feature pipelines without embedding proprietary logic.

## Core principles

- framework logic and business logic are different things
- pipeline structure must be explicit and inspectable
- sources, stages, outputs, and artifacts should be portable
- feature generation should be reproducible from config plus source data

## Main building blocks

### 1. Pipeline config

Defines:

- sources
- stages
- outputs
- runtime metadata

### 2. Source loader

Converts open file formats into in-memory tabular frames.

### 3. Stage runner

Executes ordered transformations using a stage registry and a shared context.

### 4. Artifact store

Writes:

- intermediate outputs
- final output
- run manifest
- quality report

### 5. Quality profiler

Generates lightweight observability for each dataset:

- row count
- column count
- null ratios
- duplicate counts on primary keys

## What is intentionally missing

- domain taxonomies
- internal table names
- vendor filesystem SDKs
- hidden mutable runtime state
- notebook-only orchestration

The expectation is that teams compose this scaffold with their own domain stages in a
separate repository.
