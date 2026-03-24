#!/usr/bin/env bash
# Frontend DEMO/produção via build estático (sem HMR).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
RUNTIME_ENV="${PROJECT_ROOT}/.runtime.env"
if [[ -f "$RUNTIME_ENV" ]]; then
  set -a
  # shellcheck source=/dev/null
  . "$RUNTIME_ENV"
  set +a
fi

# DEMO: 8101. Produção: sobrescrever por .runtime.env (ex.: 8001).
PORT="${FRONTEND_PORT:-8101}"
cd "$SCRIPT_DIR"

if [[ ! -f "dist/index.html" ]]; then
  echo "Pasta dist ausente. Execute: npm run build"
  exit 1
fi

# Exposição externa explícita.
exec npx --yes serve -s dist -l "tcp://0.0.0.0:${PORT}"
