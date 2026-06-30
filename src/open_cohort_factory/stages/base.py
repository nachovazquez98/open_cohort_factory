from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from open_cohort_factory.config import StageConfig


@dataclass(slots=True)
class StageContext:
    stage: StageConfig
    datasets: dict[str, pd.DataFrame]
    metadata: dict[str, Any] = field(default_factory=dict)

    def get_input_frames(self) -> list[pd.DataFrame]:
        return [self.datasets[name] for name in self.stage.inputs]

    def get_input_frame(self, position: int = 0) -> pd.DataFrame:
        return self.datasets[self.stage.inputs[position]]

    def get_primary_input_frame(self) -> pd.DataFrame:
        return self.get_input_frame(position=0)

    def get_named_input_frame(self, dataset_name: str) -> pd.DataFrame:
        return self.datasets[dataset_name]


@dataclass(slots=True)
class StageResult:
    frame: pd.DataFrame
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def output_frame(self) -> pd.DataFrame:
        return self.frame


class PipelineStage(ABC):
    kind = ""

    def __init__(self, config: StageConfig):
        self.config = config

    @abstractmethod
    def run(self, context: StageContext) -> StageResult:
        raise NotImplementedError

    async def run_async(self, context: StageContext) -> StageResult:
        return await asyncio.to_thread(self.run, context)
