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
BACKEND_PORT="${BACKEND_PORT:-8102}"
LOG_FILE="${SCRIPT_DIR}/backend.log"

echo "🔄 Reiniciando Backend (porta ${BACKEND_PORT})..."

# Encerrar processos na porta configurada (e 8000 legado)
lsof -ti:"${BACKEND_PORT}" | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
sleep 1

cd "$SCRIPT_DIR"

if [[ -d "venv" ]]; then
  # shellcheck source=/dev/null
  source venv/bin/activate
else
  echo "❌ Ambiente virtual não encontrado!"
  exit 1
fi

echo "🔧 Atualizando banco de dados..."
python update_database_fields.py 2>&1 | grep -E "(✅|❌|📦)" || true

echo "🚀 Iniciando backend na porta ${BACKEND_PORT}..."
nohup uvicorn app.main:app --reload --host 0.0.0.0 --port "${BACKEND_PORT}" > "${LOG_FILE}" 2>&1 &
BACKEND_PID=$!
echo "✅ Backend iniciado (PID: $BACKEND_PID)"
echo "📝 Logs: tail -f ${LOG_FILE}"
sleep 2
echo "✅ Backend pronto!"
