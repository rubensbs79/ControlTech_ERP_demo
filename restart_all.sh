#!/bin/bash
# Uso em DEMO (portas 8101/8102). Produção: systemctl + portas 8001/8002 — ver runtime.env.producao.example

set -e

RUNTIME_ENV="/opt/ControlTech_ERP_demo/.runtime.env"
if [ -f "$RUNTIME_ENV" ]; then
  set -a
  . "$RUNTIME_ENV"
  set +a
fi

APP_BASE_DIR="${APP_BASE_DIR:-/opt/ControlTech_ERP_demo}"
FRONTEND_PORT="${FRONTEND_PORT:-8101}"
BACKEND_PORT="${BACKEND_PORT:-8102}"

echo "🔄 Reiniciando Backend e Frontend do ControlTech ERP..."

# Parar processos existentes
echo "⏹️  Parando processos existentes..."
pkill -f "uvicorn app.main:app" 2>/dev/null
pkill -f "vite" 2>/dev/null
pkill -f "node.*vite" 2>/dev/null
sleep 2

# Reiniciar Backend
echo "🚀 Iniciando Backend na porta ${BACKEND_PORT}..."
cd "${APP_BASE_DIR}/backend"
source venv/bin/activate
nohup uvicorn app.main:app --host 0.0.0.0 --port "${BACKEND_PORT}" > backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

# Verificar se o backend iniciou
if ps -p $BACKEND_PID > /dev/null; then
    echo "✅ Backend iniciado (PID: $BACKEND_PID)"
else
    echo "❌ Erro ao iniciar Backend. Verifique o log: tail -20 ${APP_BASE_DIR}/backend/backend.log"
fi

# Reiniciar Frontend
echo "🚀 Iniciando Frontend na porta ${FRONTEND_PORT}..."
cd "${APP_BASE_DIR}/frontend"
nohup npx vite --host 0.0.0.0 --port "${FRONTEND_PORT}" > frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 3

# Verificar se o frontend iniciou
if ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ Frontend iniciado (PID: $FRONTEND_PID)"
else
    echo "❌ Erro ao iniciar Frontend. Verifique o log: tail -20 ${APP_BASE_DIR}/frontend/frontend.log"
fi

# Verificar portas
echo ""
echo "🔍 Verificando portas..."
ss -tlnp 2>/dev/null | grep -E "${FRONTEND_PORT}|${BACKEND_PORT}" || netstat -tlnp 2>/dev/null | grep -E "${FRONTEND_PORT}|${BACKEND_PORT}"

echo ""
echo "✅ Reinicialização concluída!"
echo "📊 Backend: http://127.0.0.1:${BACKEND_PORT}"
echo "🌐 Frontend: http://127.0.0.1:${FRONTEND_PORT}"
echo ""
echo "📝 Para ver os logs:"
echo "   Backend:  tail -f ${APP_BASE_DIR}/backend/backend.log"
echo "   Frontend: tail -f ${APP_BASE_DIR}/frontend/frontend.log"
