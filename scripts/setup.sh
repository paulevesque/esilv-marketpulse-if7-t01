#!/usr/bin/env bash
# Crée l'environnement virtuel et installe les dépendances.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
