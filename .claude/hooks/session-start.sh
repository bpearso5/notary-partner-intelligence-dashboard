#!/bin/bash
# SessionStart hook — prepares the environment for Claude Code on the web.
# Installs Python dependencies and generates the synthetic sample dataset so the
# Streamlit app (and any checks) are ready to run immediately.
set -euo pipefail

# Only run in the remote (Claude Code on the web) environment.
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "$CLAUDE_PROJECT_DIR"

PY="$(command -v python3 || command -v python)"

echo "[session-start] Installing Python dependencies"
"$PY" -m pip install -q -r requirements.txt

# Idempotent: only build the sample data if it isn't already present.
if [ ! -f data/visits.csv ] || [ ! -f data/clients.csv ]; then
  echo "[session-start] Generating synthetic sample data"
  "$PY" data/generate_data.py
fi

echo "[session-start] Ready."
