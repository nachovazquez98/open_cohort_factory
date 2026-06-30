from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from open_cohort_factory.stages.base import PipelineStage, StageContext, StageResult


class IdentityStage(PipelineStage):
    kind = "identity"

    def run(self, context: StageContext) -> StageResult:
        input_frame = context.get_primary_input_frame().copy()
        return StageResult(frame=input_frame, metrics={"rows": len(input_frame)})


class SelectColumnsStage(PipelineStage):
    kind = "select_columns"

    def run(self, context: StageContext) -> StageResult:
        selected_columns = self.config.params["columns"]
        input_frame = context.get_primary_input_frame()
        output_frame = input_frame[selected_columns].copy()
        return StageResult(
            frame=output_frame,
            metrics={"rows": len(output_frame), "columns": selected_columns},
        )


class RenameColumnsStage(PipelineStage):
    kind = "rename_columns"

    def run(self, context: StageContext) -> StageResult:
        column_mapping = self.config.params["mapping"]
        input_frame = context.get_primary_input_frame()
        output_frame = input_frame.rename(columns=column_mapping).copy()
        return StageResult(
            frame=output_frame,
            metrics={"rows": len(output_frame), "renamed": column_mapping},
        )


class FilterRowsStage(PipelineStage):
    kind = "filter_rows"

    def run(self, context: StageContext) -> StageResult:
        filter_query = self.config.params["query"]
        input_frame = context.get_primary_input_frame()
        output_frame = input_frame.query(filter_query).copy()
        return StageResult(
            frame=output_frame,
            metrics={"rows": len(output_frame), "query": filter_query},
        )


class JoinStage(PipelineStage):
    kind = "join"

    def run(self, context: StageContext) -> StageResult:
        left_frame, right_frame = context.get_input_frames()
        join_keys = self.config.params["on"]
        join_type = self.config.params.get("how", "inner")
        join_suffixes = tuple(
            self.config.params.get("suffixes", ["_left", "_right"])
        )
        output_frame = left_frame.merge(
            right_frame,
            on=join_keys,
            how=join_type,
            suffixes=join_suffixes,
        ).copy()
        return StageResult(
            frame=output_frame,
            metrics={"rows": len(output_frame), "join_type": join_type},
        )


class AggregateStage(PipelineStage):
    kind = "aggregate"

    def run(self, context: StageContext) -> StageResult:
        input_frame = context.get_primary_input_frame()
        group_by_columns = self.config.params["group_by"]
        aggregation_map = self.config.params["aggregations"]

        aggregated_frame = (
            input_frame.groupby(group_by_columns, dropna=False)
            .agg(aggregation_map)
            .reset_index()
        )
        aggregated_frame.columns = _flatten_aggregated_column_names(
            aggregated_frame.columns
        )
        return StageResult(
            frame=aggregated_frame.copy(),
            metrics={"rows": len(aggregated_frame), "group_by": group_by_columns},
        )


class SortRowsStage(PipelineStage):
    kind = "sort_rows"

    def run(self, context: StageContext) -> StageResult:
        sort_columns = self.config.params["by"]
        ascending_order = self.config.params.get("ascending", True)
        input_frame = context.get_primary_input_frame()
        output_frame = input_frame.sort_values(
            by=sort_columns,
            ascending=ascending_order,
        ).copy()
        return StageResult(
            frame=output_frame,
            metrics={"rows": len(output_frame), "sorted_by": sort_columns},
        )


class FinalizeColumnsStage(PipelineStage):
    kind = "finalize_columns"

    def run(self, context: StageContext) -> StageResult:
        output_frame = context.get_primary_input_frame().copy()
        ordered_columns = self.config.params["columns"]

        for column in ordered_columns:
            if column not in output_frame.columns:
                output_frame[column] = None

        output_frame = output_frame[ordered_columns]
        return StageResult(
            frame=output_frame,
            metrics={"rows": len(output_frame), "final_columns": ordered_columns},
        )


def _flatten_aggregated_column_names(column_index: Iterable) -> list[str]:
    flattened_column_names: list[str] = []
    for column_name in column_index:
        if isinstance(column_name, tuple):
            cleaned_parts = [str(item) for item in column_name if item]
            flattened_column_names.append("_".join(cleaned_parts))
        else:
            flattened_column_names.append(str(column_name))
    return flattened_column_names
