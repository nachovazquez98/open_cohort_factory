"""Open Cohort Factory public API."""

from open_cohort_factory.config import PipelineConfig, load_pipeline_config

__all__ = ["PipelineConfig", "PipelineRunResult", "PipelineRunner", "load_pipeline_config"]


def __getattr__(name: str):
    if name in {"PipelineRunResult", "PipelineRunner"}:
        from open_cohort_factory.pipeline import PipelineRunResult, PipelineRunner

        exported = {
            "PipelineRunResult": PipelineRunResult,
            "PipelineRunner": PipelineRunner,
        }
        return exported[name]
    raise AttributeError(name)
