#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${ROOT_DIR}/.venv"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required but was not found in PATH." >&2
  exit 1
fi

if [ ! -d "${VENV_DIR}" ]; then
  python3 -m venv "${VENV_DIR}"
fi

"${VENV_DIR}/bin/python" -m pip install --upgrade pip setuptools wheel
"${VENV_DIR}/bin/pip" install -e "${ROOT_DIR}[dev,yaml,parquet]"

cat <<EOF
Environment ready.

Activate it with:
  source "${VENV_DIR}/bin/activate"

Validate the example config with:
  PYTHONPATH="${ROOT_DIR}/src" "${VENV_DIR}/bin/python" -m open_cohort_factory validate-config "${ROOT_DIR}/examples/pipeline_config.json"
EOF
