#!/usr/bin/env bash
# Node launcher: use the Python from the platform forge_runtime uv environment.
# Set DORA_PYTHON to that interpreter, e.g.
#   export DORA_PYTHON=/path/to/forge_runtime/.venv/bin/python
exec "${DORA_PYTHON:-python}" "$@"
