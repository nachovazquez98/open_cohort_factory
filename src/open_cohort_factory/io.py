from __future__ import annotations

from pathlib import Path

import pandas as pd

from open_cohort_factory.config import DatasetConfig
from open_cohort_factory.exceptions import DatasetIOError


def read_dataset(config: DatasetConfig) -> pd.DataFrame:
    path = Path(config.path)
    fmt = config.format.lower()

    try:
        if fmt == "csv":
            return pd.read_csv(path, **config.read_options)
        if fmt == "json":
            return pd.read_json(path, **config.read_options)
        if fmt == "parquet":
            return pd.read_parquet(path, **config.read_options)
    except Exception as exc:  # pragma: no cover
        raise DatasetIOError(f"Failed to read dataset '{path}': {exc}") from exc

    raise DatasetIOError(f"Unsupported input format '{config.format}' for '{path}'.")


def write_dataset(
    frame: pd.DataFrame,
    path: str | Path,
    fmt: str,
    write_options: dict | None = None,
) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    options = write_options or {}
    fmt = fmt.lower()

    try:
        if fmt == "csv":
            frame.to_csv(output_path, index=False, **options)
            return
        if fmt == "json":
            frame.to_json(output_path, orient="records", indent=2, **options)
            return
        if fmt == "parquet":
            frame.to_parquet(output_path, index=False, **options)
            return
    except Exception as exc:  # pragma: no cover
        raise DatasetIOError(f"Failed to write dataset '{output_path}': {exc}") from exc

    raise DatasetIOError(f"Unsupported output format '{fmt}' for '{output_path}'.")
