#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_PYTHON="${ROOT_DIR}/.venv/bin/python"
CONFIG_PATH="${ROOT_DIR}/examples/pipeline_config.json"

if [ ! -x "${VENV_PYTHON}" ]; then
  echo "Missing virtual environment. Run ./scripts/bootstrap_env.sh first." >&2
  exit 1
fi

PYTHONPATH="${ROOT_DIR}/src" "${VENV_PYTHON}" -m open_cohort_factory run "${CONFIG_PATH}" --run-id demo_run
