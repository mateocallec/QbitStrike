#!/bin/bash

# Move to project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "${SCRIPT_DIR}/.."

set -e

echo "Running Ruff tools..."

ruff check . --select I --fix --silent

echo "Formatting code..."
ruff format .

echo "Done! Your code is now clean and standardized."
