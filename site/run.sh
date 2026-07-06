#!/usr/bin/env bash
# HistOracle site launcher
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "→ Creating venv..."
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -U pip
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
  echo "⚠️  No .env — copying .env.example. Edit it and add your NVIDIA key."
  cp .env.example .env
  exit 1
fi

PORT="${PORT:-8000}"
echo "→ Starting on http://127.0.0.1:${PORT}"
exec uvicorn server:app --host 0.0.0.0 --port "${PORT}" --reload
