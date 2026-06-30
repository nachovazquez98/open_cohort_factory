# Extension Points

## Add a custom stage

Create a class that inherits `PipelineStage`:

```python
from open_cohort_factory.stages.base import PipelineStage, StageContext, StageResult


class MyStage(PipelineStage):
    kind = "my_stage"

    def run(self, context: StageContext) -> StageResult:
        frame = context.get_input_frame()
        output = frame.copy()
        return StageResult(frame=output, metrics={"rows": len(output)})
```

Then register it:

```python
from open_cohort_factory.stages.registry import StageRegistry

registry = StageRegistry.with_builtins()
registry.register(MyStage)
```

## Add a new storage backend

Implement reader and writer functions that accept a `DatasetConfig` and return a
tabular frame. The framework currently includes a `pandas`-based open-file adapter
because it is a practical default for open-source use.

## Keep business logic out of the core

A good rule:

- framework repo: generic stages, contracts, orchestration, artifacts
- project repo: business rules, mappings, thresholds, domain data prep
