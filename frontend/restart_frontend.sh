#!/bin/bash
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
FRONTEND_PORT="${FRONTEND_PORT:-8101}"
export FRONTEND_PORT

echo "🔄 Reiniciando Frontend (porta ${FRONTEND_PORT})..."

lsof -ti:"${FRONTEND_PORT}" | xargs kill -9 2>/dev/null || true
sleep 2

cd "$SCRIPT_DIR"

if [[ ! -d "node_modules" ]]; then
  echo "📦 Instalando dependências..."
  npm install
fi

echo "🚀 Iniciando frontend na porta ${FRONTEND_PORT} (npm run dev)..."
npm run dev
