from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, UTC
import json
from pathlib import Path
from typing import Any

from open_cohort_factory.config import PipelineConfig


@dataclass(slots=True)
class ArtifactStore:
    base_directory: Path
    run_id: str

    @property
    def run_directory(self) -> Path:
        return self.base_directory / self.run_id

    def prepare(self) -> None:
        self.run_directory.mkdir(parents=True, exist_ok=True)
        (self.run_directory / "intermediate").mkdir(exist_ok=True)
        (self.run_directory / "reports").mkdir(exist_ok=True)

    def dataset_path(self, dataset_name: str, fmt: str, intermediate: bool) -> Path:
        folder = "intermediate" if intermediate else "final"
        target_dir = self.run_directory / folder
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir / f"{dataset_name}.{fmt}"

    def write_manifest(
        self,
        config: PipelineConfig,
        stage_metrics: dict[str, dict[str, Any]],
        final_dataset: str,
        artifact_paths: dict[str, str],
    ) -> Path:
        manifest = {
            "pipeline_name": config.name,
            "description": config.description,
            "run_id": self.run_id,
            "generated_at_utc": datetime.now(UTC).isoformat(),
            "sources": {
                name: asdict(definition) for name, definition in config.sources.items()
            },
            "stages": [asdict(stage) for stage in config.stages],
            "outputs": asdict(config.outputs),
            "stage_metrics": stage_metrics,
            "final_dataset": final_dataset,
            "artifacts": artifact_paths,
        }
        path = self.run_directory / "manifest.json"
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return path

    def write_quality_report(self, report: dict[str, Any]) -> Path:
        path = self.run_directory / "reports" / "quality_report.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return path
