#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
uv sync
uv pip install -e .
uv run pytest tests/test_package.py
echo "Package installs. Validate, smoke, and reported numbers land in later stages."
