from __future__ import annotations

import asyncio
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from open_cohort_factory.config import load_pipeline_config
from open_cohort_factory.stages.registry import StageRegistry


def main() -> None:
    parser = argparse.ArgumentParser(prog="ocf", description="Open Cohort Factory CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate-config", help="Validate a config file.")
    validate_parser.add_argument("config", type=Path)

    describe_parser = subparsers.add_parser("describe-config", help="Print resolved config.")
    describe_parser.add_argument("config", type=Path)
    describe_parser.add_argument(
        "--stage-module",
        action="append",
        default=[],
        help="Import and register custom stage classes from a Python module.",
    )

    list_parser = subparsers.add_parser("list-stage-kinds", help="List built-in generic stage kinds.")
    list_parser.add_argument(
        "--stage-module",
        action="append",
        default=[],
        help="Import and register custom stage classes from a Python module.",
    )

    run_parser = subparsers.add_parser("run", help="Execute a pipeline.")
    run_parser.add_argument("config", type=Path)
    run_parser.add_argument("--run-id", required=True)
    run_parser.add_argument(
        "--async-mode",
        action="store_true",
        help="Run stages through the async execution path.",
    )
    run_parser.add_argument(
        "--stage-module",
        action="append",
        default=[],
        help="Import and register custom stage classes from a Python module.",
    )

    args = parser.parse_args()

    if args.command == "validate-config":
        config = load_pipeline_config(args.config)
        print(f"Config '{config.name}' is valid.")
        return

    if args.command == "describe-config":
        config = load_pipeline_config(args.config)
        print(json.dumps(asdict(config), indent=2))
        return

    if args.command == "list-stage-kinds":
        stage_registry = _build_stage_registry(getattr(args, "stage_module", []))
        for kind in stage_registry.available_kinds():
            print(kind)
        return

    if args.command == "run":
        config = load_pipeline_config(args.config)
        try:
            from open_cohort_factory.pipeline import PipelineRunner
        except ModuleNotFoundError as exc:
            missing = exc.name or "required dependency"
            raise SystemExit(
                f"Cannot run the pipeline because '{missing}' is not installed. "
                "Install runtime dependencies first, for example with "
                "'python -m pip install -e .'."
            ) from exc

        stage_registry = _build_stage_registry(args.stage_module)
        pipeline_runner = PipelineRunner(config, registry=stage_registry)

        if args.async_mode:
            result = asyncio.run(pipeline_runner.run_async(run_id=args.run_id))
        else:
            result = pipeline_runner.run(run_id=args.run_id)
        print(f"Run completed in: {result.run_directory}")
        print(f"Final dataset: {result.final_dataset_path}")
        print(f"Manifest: {result.manifest_path}")
        if result.quality_report_path is not None:
            print(f"Quality report: {result.quality_report_path}")
        return


def _build_stage_registry(custom_stage_modules: list[str]) -> StageRegistry:
    stage_registry = StageRegistry.with_builtins()
    for module_path in custom_stage_modules:
        stage_registry.register_module_stages(module_path)
    return stage_registry


if __name__ == "__main__":
    main()
