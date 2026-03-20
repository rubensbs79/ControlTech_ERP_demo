#!/bin/bash
# Serviço DEMO — usa apenas /opt/ControlTech_ERP_demo (não altera /opt/ControlTech_ERP).

RUNTIME_ENV="/opt/ControlTech_ERP_demo/.runtime.env"
if [ -f "$RUNTIME_ENV" ]; then
  set -a
  . "$RUNTIME_ENV"
  set +a
fi

APP_BASE_DIR="${APP_BASE_DIR:-/opt/ControlTech_ERP_demo}"
FRONTEND_PORT="${FRONTEND_PORT:-8101}"

cd "${APP_BASE_DIR}/frontend"
exec npx serve -s dist -l "tcp://0.0.0.0:${FRONTEND_PORT}"
