from __future__ import annotations

import asyncio

from open_cohort_factory.stages.base import PipelineStage, StageContext, StageResult


class AsyncMultiplyStage(PipelineStage):
    kind = "async_multiply"

    def run(self, context: StageContext) -> StageResult:
        input_frame = context.get_primary_input_frame().copy()
        source_column = self.config.params["source_column"]
        target_column = self.config.params["target_column"]
        multiplier = self.config.params["multiplier"]
        input_frame[target_column] = input_frame[source_column] * multiplier
        return StageResult(frame=input_frame, metrics={"multiplier": multiplier})

    async def run_async(self, context: StageContext) -> StageResult:
        await asyncio.sleep(0)
        return self.run(context)
