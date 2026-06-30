from __future__ import annotations

import importlib
import inspect
from typing import Type

from open_cohort_factory.config import StageConfig
from open_cohort_factory.exceptions import ConfigValidationError
from open_cohort_factory.stages.base import PipelineStage
from open_cohort_factory.stages.builtin import (
    AggregateStage,
    FilterRowsStage,
    FinalizeColumnsStage,
    IdentityStage,
    JoinStage,
    RenameColumnsStage,
    SelectColumnsStage,
    SortRowsStage,
)


class StageRegistry:
    def __init__(self) -> None:
        self._registry: dict[str, Type[PipelineStage]] = {}

    @classmethod
    def with_builtins(cls) -> "StageRegistry":
        registry = cls()
        for stage_class in [
            IdentityStage,
            SelectColumnsStage,
            RenameColumnsStage,
            FilterRowsStage,
            JoinStage,
            AggregateStage,
            SortRowsStage,
            FinalizeColumnsStage,
        ]:
            registry.register(stage_class)
        return registry

    def register(self, stage_class: Type[PipelineStage]) -> None:
        if not stage_class.kind:
            raise ConfigValidationError("Stage class must declare a non-empty 'kind'.")
        self._registry[stage_class.kind] = stage_class

    def register_module_stages(self, module_path: str) -> None:
        module = importlib.import_module(module_path)
        for _, candidate in inspect.getmembers(module, inspect.isclass):
            if not issubclass(candidate, PipelineStage):
                continue
            if candidate is PipelineStage:
                continue
            if not getattr(candidate, "kind", ""):
                continue
            self.register(candidate)

    def build(self, stage_config: StageConfig) -> PipelineStage:
        try:
            stage_class = self._registry[stage_config.kind]
        except KeyError as exc:
            raise ConfigValidationError(
                f"Unknown stage kind '{stage_config.kind}' in stage '{stage_config.name}'."
            ) from exc
        return stage_class(stage_config)

    def available_kinds(self) -> list[str]:
        return sorted(self._registry)
