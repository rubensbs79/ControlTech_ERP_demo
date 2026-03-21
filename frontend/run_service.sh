#!/usr/bin/env bash
set -e

cd /opt/ControlTech_ERP_demo/frontend

PORT="${FRONTEND_PORT:-8201}"

if [ ! -d dist ]; then
  echo "Pasta dist não encontrada. Execute: npm run build"
  exit 1
fi

exec npx serve -s dist -l "$PORT"
