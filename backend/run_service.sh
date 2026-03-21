#!/bin/bash
# Inicia o backend a partir do diretório onde este script está (demo ou produção).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
RUNTIME_ENV="${PROJECT_ROOT}/.runtime.env"
if [ -f "$RUNTIME_ENV" ]; then
  set -a
  # shellcheck source=/dev/null
  . "$RUNTIME_ENV"
  set +a
fi
# Portas: demo (*ERP_demo* / *_demo*) → 8102; produção → 8002 (se .runtime.env não definiu)
if [[ "$PROJECT_ROOT" == *"ERP_demo"* ]] || [[ "$PROJECT_ROOT" == *"erp_demo"* ]]; then
  BACKEND_PORT="${BACKEND_PORT:-8102}"
else
  BACKEND_PORT="${BACKEND_PORT:-8002}"
fi
cd "$SCRIPT_DIR" || exit 1
# shellcheck source=/dev/null
source venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port "${BACKEND_PORT}"
