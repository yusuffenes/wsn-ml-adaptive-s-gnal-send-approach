#!/usr/bin/env bash
set -euo pipefail

uv sync
uv run python scripts/train_model.py
uv run python scripts/run_experiments.py

echo "Pipeline finished. Check outputs/ directory."
