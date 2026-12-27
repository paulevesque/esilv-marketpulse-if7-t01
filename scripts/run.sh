#!/usr/bin/env bash
# Lance le dashboard.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

if [ ! -d .venv ]; then
  echo "Environnement absent : lancez d'abord scripts/setup.sh" >&2
  exit 1
fi

source .venv/bin/activate
python -m src.app.main
