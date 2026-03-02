#!/bin/bash

# Move to project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "${SCRIPT_DIR}/.."

echo "Cleaning up project folders..."

rm -rf outputs/
rm -rf .venv/
rm -rf .ruff_cache/
echo "Removed: /outputs, /.venv, /.ruff_cache"

find . -type d -name "__pycache__" -exec rm -rf {} +
echo "Removed: All __pycache__ directories recursively"

find . -type f -name "*.py[co]" -delete
echo "Removed: All compiled Python files (.pyc, .pyo)"

echo "Project is clean!"
