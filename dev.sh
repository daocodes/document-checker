#!/usr/bin/env bash
# Run the backend (FastAPI on :8000) and the frontend (Vite on :5173) together.
# Usage, from the repo root:   ./dev.sh        Stop both with Ctrl+C.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"

# --- preflight checks ----------------------------------------------------------
for cmd in uv pnpm; do
  command -v "$cmd" >/dev/null || { echo "error: '$cmd' is not installed." >&2; exit 1; }
done

[ -f "$ROOT/backend/.env" ] || { echo "error: backend/.env is missing (copy backend/.env.example)." >&2; exit 1; }

for port in 8000 5173; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "error: port $port is already in use. Stop the server running there first." >&2
    exit 1
  fi
done

if [ ! -d "$ROOT/frontend/node_modules" ]; then
  echo "Installing frontend dependencies..."
  (cd "$ROOT/frontend" && pnpm install --frozen-lockfile)
fi

# --- run both, with prefixed output --------------------------------------------
# Prefix every line so you can tell which server printed it.
prefix() { while IFS= read -r line; do printf '%s %s\n' "$1" "$line"; done; }

# On Ctrl+C or exit, stop everything this script started.
trap 'trap - INT TERM EXIT; echo; echo "Stopping..."; kill 0' INT TERM EXIT

(cd "$ROOT/backend" && uv run --locked --no-sync uvicorn app.main:create_app --factory --reload --port 8000 2>&1 | prefix "[api]") &
(cd "$ROOT/frontend" && pnpm dev 2>&1 | prefix "[web]") &

echo "API:      http://localhost:8000   (docs: http://localhost:8000/docs)"
echo "Frontend: http://localhost:5173"
echo "Press Ctrl+C to stop both."

wait
