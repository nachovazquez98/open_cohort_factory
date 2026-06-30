from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from open_cohort_factory.artifacts import ArtifactStore
from open_cohort_factory.config import PipelineConfig
from open_cohort_factory.exceptions import StageExecutionError
from open_cohort_factory.io import read_dataset, write_dataset
from open_cohort_factory.reporting import build_quality_report
from open_cohort_factory.stages import StageContext
from open_cohort_factory.stages.registry import StageRegistry


@dataclass(slots=True)
class PipelineRunResult:
    final_dataset: pd.DataFrame
    final_dataset_path: Path
    run_directory: Path
    manifest_path: Path
    quality_report_path: Path | None
    stage_metrics: dict[str, dict[str, Any]]


class PipelineRunner:
    def __init__(self, config: PipelineConfig, registry: StageRegistry | None = None):
        self.config = config
        self.registry = registry or StageRegistry.with_builtins()

    def run(self, run_id: str) -> PipelineRunResult:
        dataset_catalog = self._load_sources()
        stage_execution_metrics: dict[str, dict[str, Any]] = {}
        generated_artifact_paths: dict[str, str] = {}

        artifact_store = ArtifactStore(
            base_directory=Path(self.config.outputs.directory),
            run_id=run_id,
        )
        artifact_store.prepare()

        for stage_config in self.config.stages:
            if not stage_config.enabled:
                continue

            stage_instance = self.registry.build(stage_config)
            stage_context = self._build_stage_context(
                stage_config=stage_config,
                dataset_catalog=dataset_catalog,
                run_id=run_id,
            )
            stage_result = self._execute_stage_sync(stage_instance, stage_context)

            dataset_catalog[stage_config.output] = stage_result.output_frame
            stage_execution_metrics[stage_config.name] = self._build_stage_metrics(
                stage_config=stage_config,
                stage_result=stage_result,
            )

            if self.config.outputs.persist_intermediate:
                intermediate_output_path = artifact_store.dataset_path(
                    dataset_name=stage_config.output,
                    fmt=self.config.outputs.format,
                    intermediate=True,
                )
                self._write_dataset_output(
                    output_frame=stage_result.output_frame,
                    output_path=intermediate_output_path,
                )
                generated_artifact_paths[stage_config.output] = str(
                    intermediate_output_path
                )

        return self._finalize_run(
            run_id=run_id,
            artifact_store=artifact_store,
            dataset_catalog=dataset_catalog,
            stage_execution_metrics=stage_execution_metrics,
            generated_artifact_paths=generated_artifact_paths,
        )

    async def run_async(self, run_id: str) -> PipelineRunResult:
        dataset_catalog = self._load_sources()
        stage_execution_metrics: dict[str, dict[str, Any]] = {}
        generated_artifact_paths: dict[str, str] = {}

        artifact_store = ArtifactStore(
            base_directory=Path(self.config.outputs.directory),
            run_id=run_id,
        )
        artifact_store.prepare()

        for stage_config in self.config.stages:
            if not stage_config.enabled:
                continue

            stage_instance = self.registry.build(stage_config)
            stage_context = self._build_stage_context(
                stage_config=stage_config,
                dataset_catalog=dataset_catalog,
                run_id=run_id,
            )
            stage_result = await self._execute_stage_async(stage_instance, stage_context)

            dataset_catalog[stage_config.output] = stage_result.output_frame
            stage_execution_metrics[stage_config.name] = self._build_stage_metrics(
                stage_config=stage_config,
                stage_result=stage_result,
            )

            if self.config.outputs.persist_intermediate:
                intermediate_output_path = artifact_store.dataset_path(
                    dataset_name=stage_config.output,
                    fmt=self.config.outputs.format,
                    intermediate=True,
                )
                await asyncio.to_thread(
                    self._write_dataset_output,
                    output_frame=stage_result.output_frame,
                    output_path=intermediate_output_path,
                )
                generated_artifact_paths[stage_config.output] = str(
                    intermediate_output_path
                )

        return self._finalize_run(
            run_id=run_id,
            artifact_store=artifact_store,
            dataset_catalog=dataset_catalog,
            stage_execution_metrics=stage_execution_metrics,
            generated_artifact_paths=generated_artifact_paths,
        )

    def _finalize_run(
        self,
        run_id: str,
        artifact_store: ArtifactStore,
        dataset_catalog: dict[str, pd.DataFrame],
        stage_execution_metrics: dict[str, dict[str, Any]],
        generated_artifact_paths: dict[str, str],
    ) -> PipelineRunResult:
        final_dataset_name = self.config.outputs.final_dataset
        final_dataset_frame = dataset_catalog[final_dataset_name]
        final_dataset_path = artifact_store.dataset_path(
            dataset_name=final_dataset_name,
            fmt=self.config.outputs.format,
            intermediate=False,
        )
        self._write_dataset_output(
            output_frame=final_dataset_frame,
            output_path=final_dataset_path,
        )
        generated_artifact_paths[final_dataset_name] = str(final_dataset_path)

        quality_report_path = None
        if self.config.outputs.write_quality_report:
            quality_report = build_quality_report(dataset_catalog, self.config.sources)
            quality_report_path = artifact_store.write_quality_report(quality_report)
            generated_artifact_paths["quality_report"] = str(quality_report_path)

        manifest_path = artifact_store.write_manifest(
            config=self.config,
            stage_metrics=stage_execution_metrics,
            final_dataset=final_dataset_name,
            artifact_paths=generated_artifact_paths,
        )

        return PipelineRunResult(
            final_dataset=final_dataset_frame,
            final_dataset_path=final_dataset_path,
            run_directory=artifact_store.run_directory,
            manifest_path=manifest_path,
            quality_report_path=quality_report_path,
            stage_metrics=stage_execution_metrics,
        )

    def _load_sources(self) -> dict[str, pd.DataFrame]:
        return {
            dataset_name: read_dataset(dataset_config)
            for dataset_name, dataset_config in self.config.sources.items()
        }

    def _build_stage_context(
        self,
        stage_config,
        dataset_catalog: dict[str, pd.DataFrame],
        run_id: str,
    ) -> StageContext:
        return StageContext(
            stage=stage_config,
            datasets=dataset_catalog,
            metadata={"pipeline_name": self.config.name, "run_id": run_id},
        )

    def _execute_stage_sync(self, stage_instance, stage_context: StageContext):
        try:
            return stage_instance.run(stage_context)
        except Exception as exc:
            raise StageExecutionError(
                f"Stage '{stage_context.stage.name}' failed: {exc}"
            ) from exc

    async def _execute_stage_async(self, stage_instance, stage_context: StageContext):
        try:
            return await stage_instance.run_async(stage_context)
        except Exception as exc:
            raise StageExecutionError(
                f"Stage '{stage_context.stage.name}' failed: {exc}"
            ) from exc

    def _build_stage_metrics(self, stage_config, stage_result) -> dict[str, Any]:
        return {
            "kind": stage_config.kind,
            "inputs": list(stage_config.inputs),
            "output": stage_config.output,
            "row_count": int(len(stage_result.output_frame)),
            "column_count": int(len(stage_result.output_frame.columns)),
            **stage_result.metrics,
        }

    def _write_dataset_output(
        self,
        output_frame: pd.DataFrame,
        output_path: Path,
    ) -> None:
        write_dataset(output_frame, output_path, self.config.outputs.format)
