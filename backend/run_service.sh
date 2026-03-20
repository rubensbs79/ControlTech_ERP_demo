#!/bin/bash

# Script wrapper para systemd - Backend ControlTech ERP
RUNTIME_ENV="/opt/ControlTech_ERP_demo/.runtime.env"
if [ -f "$RUNTIME_ENV" ]; then
  set -a
  . "$RUNTIME_ENV"
  set +a
fi

APP_BASE_DIR="${APP_BASE_DIR:-/opt/ControlTech_ERP_demo}"
BACKEND_PORT="${BACKEND_PORT:-8102}"

cd "${APP_BASE_DIR}/backend"
source venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port "${BACKEND_PORT}"
