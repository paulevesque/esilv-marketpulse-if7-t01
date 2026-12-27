#!/usr/bin/env bash
# Lance les mêmes contrôles que la CI.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

if [ ! -d .venv ]; then
  echo "Environnement absent : lancez d'abord scripts/setup.sh" >&2
  exit 1
fi

source .venv/bin/activate
ruff check .
ruff format --check .
pytest -q
