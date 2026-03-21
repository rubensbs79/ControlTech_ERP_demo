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
# Portas: demo (*ERP_demo*) → 8101; produção → 8001 (se .runtime.env não definiu)
if [[ "$PROJECT_ROOT" == *"ERP_demo"* ]] || [[ "$PROJECT_ROOT" == *"erp_demo"* ]]; then
  FRONTEND_PORT="${FRONTEND_PORT:-8101}"
else
  FRONTEND_PORT="${FRONTEND_PORT:-8001}"
fi
cd "$SCRIPT_DIR" || exit 1
exec npx serve -s dist -l "tcp://0.0.0.0:${FRONTEND_PORT}"
