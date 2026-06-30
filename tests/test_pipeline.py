from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import asyncio

import pandas as pd

from open_cohort_factory.config import load_pipeline_config
from open_cohort_factory.pipeline import PipelineRunner
from open_cohort_factory.stages.registry import StageRegistry


class PipelineRunnerTests(unittest.TestCase):
    def test_pipeline_runner_executes_generic_stages_and_writes_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            customers_path = tmp_path / "customers.csv"
            balances_path = tmp_path / "balances.csv"
            output_dir = tmp_path / "output"
            config_path = tmp_path / "pipeline.json"

            pd.DataFrame(
                [
                    {"customer_id": "C1", "segment": "A"},
                    {"customer_id": "C2", "segment": "B"},
                    {"customer_id": "C2", "segment": "B"},
                ]
            ).to_csv(customers_path, index=False)

            pd.DataFrame(
                [
                    {
                        "customer_id": "C1",
                        "as_of_month": "2026-05",
                        "balance_amount": 100.0,
                        "utilization_ratio": 0.20,
                    },
                    {
                        "customer_id": "C2",
                        "as_of_month": "2026-05",
                        "balance_amount": 200.0,
                        "utilization_ratio": 0.40,
                    },
                ]
            ).to_csv(balances_path, index=False)

            config_path.write_text(
                json.dumps(
                    {
                        "name": "demo_pipeline",
                        "description": "generic pipeline test",
                        "sources": {
                            "customers": {
                                "role": "entity_roster",
                                "path": str(customers_path),
                                "format": "csv",
                                "primary_keys": ["customer_id"],
                            },
                            "balances": {
                                "role": "monthly_snapshot",
                                "path": str(balances_path),
                                "format": "csv",
                                "primary_keys": ["customer_id", "as_of_month"],
                            },
                        },
                        "stages": [
                            {
                                "name": "customer_projection",
                                "kind": "select_columns",
                                "inputs": ["customers"],
                                "output": "customer_base",
                                "params": {"columns": ["customer_id", "segment"]},
                            },
                            {
                                "name": "balance_filter",
                                "kind": "filter_rows",
                                "inputs": ["balances"],
                                "output": "current_balances",
                                "params": {"query": "as_of_month == '2026-05'"},
                            },
                            {
                                "name": "feature_join",
                                "kind": "join",
                                "inputs": ["customer_base", "current_balances"],
                                "output": "joined_features",
                                "params": {"how": "left", "on": ["customer_id"]},
                            },
                            {
                                "name": "final_projection",
                                "kind": "finalize_columns",
                                "inputs": ["joined_features"],
                                "output": "final_features",
                                "params": {
                                    "columns": [
                                        "customer_id",
                                        "segment",
                                        "balance_amount",
                                        "utilization_ratio",
                                        "missing_field",
                                    ]
                                },
                            },
                        ],
                        "outputs": {
                            "directory": str(output_dir),
                            "final_dataset": "final_features",
                            "format": "csv",
                            "persist_intermediate": True,
                            "write_quality_report": True,
                        },
                    }
                ),
                encoding="utf-8",
            )

            config = load_pipeline_config(config_path)
            result = PipelineRunner(config).run(run_id="test_run")

            self.assertEqual(len(result.final_dataset), 3)
            self.assertTrue(result.final_dataset_path.exists())
            self.assertTrue(result.manifest_path.exists())
            self.assertIsNotNone(result.quality_report_path)
            self.assertTrue(result.quality_report_path.exists())

            manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["final_dataset"], "final_features")
            self.assertIn("feature_join", manifest["stage_metrics"])
            self.assertIn("final_features", manifest["artifacts"])

            quality_report = json.loads(
                result.quality_report_path.read_text(encoding="utf-8")
            )
            self.assertEqual(
                quality_report["datasets"]["customers"]["dataset_kind"], "source"
            )
            self.assertEqual(
                quality_report["datasets"]["final_features"]["dataset_kind"], "derived"
            )

    def test_pipeline_runner_supports_async_execution_and_custom_stage_modules(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            input_path = tmp_path / "input.csv"
            output_dir = tmp_path / "output"
            config_path = tmp_path / "async_pipeline.json"

            pd.DataFrame(
                [
                    {"customer_id": "C1", "base_value": 2},
                    {"customer_id": "C2", "base_value": 4},
                ]
            ).to_csv(input_path, index=False)

            config_path.write_text(
                json.dumps(
                    {
                        "name": "async_pipeline",
                        "description": "async execution and external stage test",
                        "sources": {
                            "seed": {
                                "role": "input_seed",
                                "path": str(input_path),
                                "format": "csv",
                                "primary_keys": ["customer_id"],
                            }
                        },
                        "stages": [
                            {
                                "name": "multiply",
                                "kind": "async_multiply",
                                "inputs": ["seed"],
                                "output": "enriched",
                                "params": {
                                    "source_column": "base_value",
                                    "target_column": "scaled_value",
                                    "multiplier": 10,
                                },
                            }
                        ],
                        "outputs": {
                            "directory": str(output_dir),
                            "final_dataset": "enriched",
                            "format": "csv",
                            "persist_intermediate": True,
                            "write_quality_report": True,
                        },
                    }
                ),
                encoding="utf-8",
            )

            registry = StageRegistry.with_builtins()
            registry.register_module_stages("tests.custom_stages")
            config = load_pipeline_config(config_path)
            result = asyncio.run(PipelineRunner(config, registry=registry).run_async("async_run"))

            self.assertEqual(result.final_dataset["scaled_value"].tolist(), [20, 40])
            self.assertTrue(result.manifest_path.exists())
            self.assertIn("multiply", result.stage_metrics)


class CliTests(unittest.TestCase):
    def test_cli_lists_stage_kinds(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "open_cohort_factory", "list-stage-kinds"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("join", result.stdout)
        self.assertIn("aggregate", result.stdout)

    def test_cli_runs_example_pipeline(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            example_output_dir = tmp_path / "output"
            config_path = tmp_path / "example_config.json"
            customers_path = tmp_path / "customers.csv"
            balances_path = tmp_path / "balances.csv"

            pd.DataFrame(
                [
                    {"customer_id": "C1", "segment": "A"},
                    {"customer_id": "C2", "segment": "B"},
                ]
            ).to_csv(customers_path, index=False)
            pd.DataFrame(
                [
                    {
                        "customer_id": "C1",
                        "as_of_month": "2026-05",
                        "balance_amount": 100.0,
                        "utilization_ratio": 0.25,
                    },
                    {
                        "customer_id": "C2",
                        "as_of_month": "2026-05",
                        "balance_amount": 300.0,
                        "utilization_ratio": 0.60,
                    },
                ]
            ).to_csv(balances_path, index=False)

            config_path.write_text(
                json.dumps(
                    {
                        "name": "cli_demo_pipeline",
                        "description": "cli execution test",
                        "sources": {
                            "customers": {
                                "role": "entity_roster",
                                "path": str(customers_path),
                                "format": "csv",
                                "primary_keys": ["customer_id"],
                            },
                            "balances": {
                                "role": "monthly_snapshot",
                                "path": str(balances_path),
                                "format": "csv",
                                "primary_keys": ["customer_id", "as_of_month"],
                            },
                        },
                        "stages": [
                            {
                                "name": "customer_projection",
                                "kind": "select_columns",
                                "inputs": ["customers"],
                                "output": "customer_base",
                                "params": {"columns": ["customer_id", "segment"]},
                            },
                            {
                                "name": "balance_filter",
                                "kind": "filter_rows",
                                "inputs": ["balances"],
                                "output": "current_balances",
                                "params": {"query": "as_of_month == '2026-05'"},
                            },
                            {
                                "name": "feature_join",
                                "kind": "join",
                                "inputs": ["customer_base", "current_balances"],
                                "output": "final_features",
                                "params": {"how": "left", "on": ["customer_id"]},
                            },
                        ],
                        "outputs": {
                            "directory": str(example_output_dir),
                            "final_dataset": "final_features",
                            "format": "csv",
                            "persist_intermediate": True,
                            "write_quality_report": True,
                        },
                    }
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [sys.executable, "-m", "open_cohort_factory", "run", str(config_path), "--run-id", "cli_run"],
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertIn("Run completed in:", result.stdout)
            self.assertTrue((example_output_dir / "cli_run" / "manifest.json").exists())
            self.assertTrue(
                (example_output_dir / "cli_run" / "reports" / "quality_report.json").exists()
            )

    def test_cli_supports_async_mode_and_external_stage_module(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            input_path = tmp_path / "input.csv"
            output_dir = tmp_path / "output"
            config_path = tmp_path / "async_config.json"

            pd.DataFrame(
                [
                    {"customer_id": "C1", "base_value": 3},
                    {"customer_id": "C2", "base_value": 5},
                ]
            ).to_csv(input_path, index=False)

            config_path.write_text(
                json.dumps(
                    {
                        "name": "cli_async_pipeline",
                        "description": "cli async mode test",
                        "sources": {
                            "seed": {
                                "role": "input_seed",
                                "path": str(input_path),
                                "format": "csv",
                                "primary_keys": ["customer_id"],
                            }
                        },
                        "stages": [
                            {
                                "name": "multiply",
                                "kind": "async_multiply",
                                "inputs": ["seed"],
                                "output": "final_features",
                                "params": {
                                    "source_column": "base_value",
                                    "target_column": "scaled_value",
                                    "multiplier": 7,
                                },
                            }
                        ],
                        "outputs": {
                            "directory": str(output_dir),
                            "final_dataset": "final_features",
                            "format": "csv",
                            "persist_intermediate": True,
                            "write_quality_report": True,
                        },
                    }
                ),
                encoding="utf-8",
            )

            env = dict(os.environ)
            env["PYTHONPATH"] = f"src:{env.get('PYTHONPATH', '')}".rstrip(":")
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "open_cohort_factory",
                    "run",
                    str(config_path),
                    "--run-id",
                    "cli_async_run",
                    "--async-mode",
                    "--stage-module",
                    "tests.custom_stages",
                ],
                check=True,
                capture_output=True,
                text=True,
                cwd=Path(__file__).resolve().parents[1],
                env=env,
            )

            self.assertIn("Run completed in:", result.stdout)
            self.assertTrue((output_dir / "cli_async_run" / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
