from __future__ import annotations

from typing import Any

import pandas as pd

from open_cohort_factory.config import DatasetConfig


def build_quality_report(
    datasets: dict[str, pd.DataFrame],
    source_configs: dict[str, DatasetConfig],
) -> dict[str, Any]:
    report: dict[str, Any] = {"datasets": {}}

    for dataset_name, frame in datasets.items():
        source_definition = source_configs.get(dataset_name)
        primary_keys = source_definition.primary_keys if source_definition else []
        dataset_kind = "source" if source_definition else "derived"
        report["datasets"][dataset_name] = _profile_frame(
            frame,
            primary_keys=primary_keys,
            dataset_kind=dataset_kind,
        )

    return report


def _profile_frame(
    frame: pd.DataFrame,
    primary_keys: list[str],
    dataset_kind: str,
) -> dict[str, Any]:
    null_ratio = {
        column: float(frame[column].isna().mean()) for column in frame.columns
    }

    duplicate_rows = None
    if primary_keys and all(column in frame.columns for column in primary_keys):
        duplicate_rows = int(frame.duplicated(subset=primary_keys).sum())

    return {
        "dataset_kind": dataset_kind,
        "rows": int(len(frame)),
        "columns": list(frame.columns),
        "column_count": int(len(frame.columns)),
        "null_ratio": null_ratio,
        "duplicate_rows_on_primary_keys": duplicate_rows,
    }
