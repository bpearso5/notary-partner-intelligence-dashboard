#!/usr/bin/env bash
# The Notary PM — one-command launcher.
# Installs dependencies, generates the sample data if missing, and starts the app.
#
#   ./run.sh            # normal launch
#   FRESH=1 ./run.sh    # regenerate the sample data first
#
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"

echo "==> Installing dependencies"
"$PY" -m pip install -q -r requirements.txt

if [[ "${FRESH:-0}" == "1" || ! -f data/visits.csv ]]; then
  echo "==> Generating synthetic sample data"
  "$PY" data/generate_data.py
fi

echo "==> Starting The Notary PM at http://localhost:8501"
exec "$PY" -m streamlit run src/app.py
