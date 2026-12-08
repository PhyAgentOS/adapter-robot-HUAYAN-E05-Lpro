#!/usr/bin/env bash
# Verify a platform forge_runtime checkout and run the offline Dora smoke test.
#
#   bash scripts/check_forge_runtime.sh /path/to/forge_runtime
#
# The checkout must be a uv project that provides the dora CLI and a Python with dora-rs.
set -euo pipefail

FR="${1:?usage: check_forge_runtime.sh <forge_runtime>}"
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
FR="$(cd -- "$FR" && pwd)"

echo "[1/4] forge_runtime = $FR"
test -f "$FR/pyproject.toml" || { echo "  ERROR: no pyproject.toml (not a uv project)"; exit 2; }

echo "[2/4] dora version via uv run --project"
cd "$ROOT"
uv run --project "$FR" dora --version

echo "[3/4] resolve the Python interpreter of that environment"
PY="$(uv run --project "$FR" python -c 'import sys; print(sys.executable)')"
echo "  python = $PY"
"$PY" -c "import dora, pyarrow; print('  dora-rs + pyarrow OK')"

echo "[4/4] offline Dora smoke test (fake driver, 4 s)"
DORA_PYTHON="$PY" uv run --project "$FR" dora run \
  examples/02_dora_tests/dataflow.yaml --stop-after 4

echo "OK: forge_runtime is usable for this adapter (Forge 2 / dora 1.0.1 expected)."
