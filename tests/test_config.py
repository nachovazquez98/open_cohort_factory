from __future__ import annotations

import unittest

from open_cohort_factory.config import PipelineConfig
from open_cohort_factory.exceptions import ConfigValidationError


class PipelineConfigTests(unittest.TestCase):
    def test_pipeline_config_validates_stage_dependencies(self) -> None:
        config = PipelineConfig.from_dict(
            {
                "name": "demo",
                "description": "demo pipeline",
                "sources": {
                    "customers": {
                        "role": "entity_roster",
                        "path": "customers.csv",
                        "format": "csv",
                        "primary_keys": ["customer_id"],
                    }
                },
                "stages": [
                    {
                        "name": "projection",
                        "kind": "select_columns",
                        "inputs": ["customers"],
                        "output": "customer_base",
                        "params": {"columns": ["customer_id"]},
                    }
                ],
                "outputs": {
                    "directory": "output",
                    "final_dataset": "customer_base",
                    "format": "csv",
                },
            }
        )

        self.assertEqual(config.name, "demo")
        self.assertEqual(config.outputs.final_dataset, "customer_base")

    def test_pipeline_config_rejects_missing_stage_input(self) -> None:
        with self.assertRaises(ConfigValidationError):
            PipelineConfig.from_dict(
                {
                    "name": "broken",
                    "description": "broken pipeline",
                    "sources": {
                        "customers": {
                            "role": "entity_roster",
                            "path": "customers.csv",
                            "format": "csv",
                        }
                    },
                    "stages": [
                        {
                            "name": "projection",
                            "kind": "select_columns",
                            "inputs": ["balances"],
                            "output": "customer_base",
                            "params": {"columns": ["customer_id"]},
                        }
                    ],
                    "outputs": {
                        "directory": "output",
                        "final_dataset": "customer_base",
                        "format": "csv",
                    },
                }
            )


if __name__ == "__main__":
    unittest.main()
