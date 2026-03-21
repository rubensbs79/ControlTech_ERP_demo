#!/bin/bash
# Serve o build do frontend a partir do diretório onde este script está.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
RUNTIME_ENV="${PROJECT_ROOT}/.runtime.env"
if [ -f "$RUNTIME_ENV" ]; then
  set -a
  # shellcheck source=/dev/null
  . "$RUNTIME_ENV"
  set +a
fi
# Padrão 8101 (demo / Nginx antigo). PRODUÇÃO 8001: FRONTEND_PORT em .runtime.env.
FRONTEND_PORT="${FRONTEND_PORT:-8101}"
cd "$SCRIPT_DIR" || exit 1
exec npx serve -s dist -l "tcp://0.0.0.0:${FRONTEND_PORT}"
