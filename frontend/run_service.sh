#!/bin/bash
# Serve o build ESTÁTICO (sem Vite dev / sem HMR / sem @vite/client).
# NÃO use "npm run dev" atrás de Nginx/domínio público — isso injeta HMR e parece "loop".
# Uso: systemd → ExecStart=.../run_service.sh  (ver controltech-erp-demo-frontend.service)
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
RUNTIME_ENV="${PROJECT_ROOT}/.runtime.env"
if [ -f "$RUNTIME_ENV" ]; then
  set -a
  # shellcheck source=/dev/null
  . "$RUNTIME_ENV"
  set +a
fi
# Padrão 8101 (demo). Produção típica 8001: FRONTEND_PORT em .runtime.env.
FRONTEND_PORT="${FRONTEND_PORT:-8101}"
cd "$SCRIPT_DIR" || exit 1

if [ ! -f "${SCRIPT_DIR}/dist/index.html" ]; then
  echo "run_service: dist/ ausente — executando npm run build..."
  if [ ! -d "${SCRIPT_DIR}/node_modules" ]; then
    npm install
  fi
  npm run build
fi

# --yes evita prompt interativo do npx em systemd
exec npx --yes serve -s dist -l "tcp://0.0.0.0:${FRONTEND_PORT}"
