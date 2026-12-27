#!/usr/bin/env bash
# Crée l'environnement virtuel et installe les dépendances.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then
  echo "Python 3.12 ou plus récent est nécessaire (commande python3)." >&2
  echo "Version trouvée : $(python3 --version 2>&1 || true)" >&2
  exit 1
fi

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
