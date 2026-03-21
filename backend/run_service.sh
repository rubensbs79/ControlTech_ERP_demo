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
# Padrão 8102 (demo / instalações antigas com Nginx apontando para 8102).
# PRODUÇÃO com portas 8002: defina BACKEND_PORT em .runtime.env (veja runtime.env.producao.example).
BACKEND_PORT="${BACKEND_PORT:-8102}"
cd "$SCRIPT_DIR" || exit 1
# shellcheck source=/dev/null
source venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port "${BACKEND_PORT}"
