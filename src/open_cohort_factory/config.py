from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

from open_cohort_factory.exceptions import ConfigValidationError

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover
    yaml = None


@dataclass(slots=True)
class DatasetConfig:
    role: str
    path: str
    format: str = "csv"
    primary_keys: list[str] = field(default_factory=list)
    read_options: dict[str, Any] = field(default_factory=dict)
    write_options: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class StageConfig:
    name: str
    kind: str
    inputs: list[str]
    output: str
    params: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


@dataclass(slots=True)
class OutputConfig:
    directory: str
    final_dataset: str
    format: str = "csv"
    persist_intermediate: bool = True
    write_quality_report: bool = True


@dataclass(slots=True)
class PipelineConfig:
    name: str
    description: str
    sources: dict[str, DatasetConfig]
    stages: list[StageConfig]
    outputs: OutputConfig

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "PipelineConfig":
        try:
            sources = {
                name: DatasetConfig(**definition)
                for name, definition in payload["sources"].items()
            }
            stages = [StageConfig(**stage) for stage in payload["stages"]]
            outputs = OutputConfig(**payload["outputs"])
        except KeyError as exc:
            raise ConfigValidationError(f"Missing required config section: {exc}") from exc
        except TypeError as exc:
            raise ConfigValidationError(f"Invalid config payload: {exc}") from exc

        config = cls(
            name=payload["name"],
            description=payload.get("description", ""),
            sources=sources,
            stages=stages,
            outputs=outputs,
        )
        config.validate()
        return config

    def validate(self) -> None:
        if not self.name.strip():
            raise ConfigValidationError("Pipeline name cannot be empty.")

        if not self.sources:
            raise ConfigValidationError("At least one source must be declared.")

        if not self.stages:
            raise ConfigValidationError("At least one stage must be declared.")

        source_names = set(self.sources)
        seen_stage_names: set[str] = set()
        available_datasets = set(source_names)

        for source_name, source in self.sources.items():
            if not source.role.strip():
                raise ConfigValidationError(f"Source '{source_name}' has an empty role.")
            if not source.path.strip():
                raise ConfigValidationError(f"Source '{source_name}' has an empty path.")

        for stage in self.stages:
            if stage.name in seen_stage_names:
                raise ConfigValidationError(f"Duplicate stage name: {stage.name}")
            seen_stage_names.add(stage.name)

            if not stage.inputs:
                raise ConfigValidationError(f"Stage '{stage.name}' requires at least one input.")

            missing_inputs = [name for name in stage.inputs if name not in available_datasets]
            if missing_inputs:
                raise ConfigValidationError(
                    f"Stage '{stage.name}' references unknown inputs: {missing_inputs}"
                )

            if stage.output in available_datasets:
                raise ConfigValidationError(
                    f"Stage '{stage.name}' reuses dataset name '{stage.output}'."
                )

            available_datasets.add(stage.output)

        if self.outputs.final_dataset not in available_datasets:
            raise ConfigValidationError(
                f"Final dataset '{self.outputs.final_dataset}' is not produced by the pipeline."
            )


def load_pipeline_config(path: str | Path) -> PipelineConfig:
    config_path = Path(path)
    payload = _load_payload(config_path)
    return PipelineConfig.from_dict(payload)


def _load_payload(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    raw_text = path.read_text(encoding="utf-8")

    if suffix == ".json":
        return json.loads(raw_text)

    if suffix == ".toml":
        if tomllib is None:  # pragma: no cover
            raise ConfigValidationError("TOML support is unavailable in this runtime.")
        return tomllib.loads(raw_text)

    if suffix in {".yaml", ".yml"}:
        if yaml is None:  # pragma: no cover
            raise ConfigValidationError(
                "YAML config requires the optional dependency 'PyYAML'."
            )
        data = yaml.safe_load(raw_text)
        if not isinstance(data, dict):
            raise ConfigValidationError("YAML config must resolve to a mapping.")
        return data

    raise ConfigValidationError(
        f"Unsupported config format '{suffix}'. Use .json, .toml, or .yaml."
    )
