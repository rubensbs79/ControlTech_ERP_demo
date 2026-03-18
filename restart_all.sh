#!/bin/bash

echo "🔄 Reiniciando Backend e Frontend do ControlTech ERP..."

# Parar processos existentes
echo "⏹️  Parando processos existentes..."
pkill -f "uvicorn app.main:app" 2>/dev/null
pkill -f "vite" 2>/dev/null
pkill -f "node.*vite" 2>/dev/null
sleep 2

# Reiniciar Backend
echo "🚀 Iniciando Backend na porta 8002..."
cd /opt/ControlTech_ERP/backend
source venv/bin/activate
nohup uvicorn app.main:app --host 0.0.0.0 --port 8002 > backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

# Verificar se o backend iniciou
if ps -p $BACKEND_PID > /dev/null; then
    echo "✅ Backend iniciado (PID: $BACKEND_PID)"
else
    echo "❌ Erro ao iniciar Backend. Verifique o log: tail -20 /opt/ControlTech_ERP/backend/backend.log"
fi

# Reiniciar Frontend
echo "🚀 Iniciando Frontend na porta 8001..."
cd /opt/ControlTech_ERP/frontend
nohup npx vite --host 0.0.0.0 --port 8001 > frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 3

# Verificar se o frontend iniciou
if ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ Frontend iniciado (PID: $FRONTEND_PID)"
else
    echo "❌ Erro ao iniciar Frontend. Verifique o log: tail -20 /opt/ControlTech_ERP/frontend/frontend.log"
fi

# Verificar portas
echo ""
echo "🔍 Verificando portas..."
ss -tlnp 2>/dev/null | grep -E "8001|8002" || netstat -tlnp 2>/dev/null | grep -E "8001|8002"

echo ""
echo "✅ Reinicialização concluída!"
echo "📊 Backend: http://31.97.95.14:8002"
echo "🌐 Frontend: http://31.97.95.14:8001"
echo ""
echo "📝 Para ver os logs:"
echo "   Backend:  tail -f /opt/ControlTech_ERP/backend/backend.log"
echo "   Frontend: tail -f /opt/ControlTech_ERP/frontend/frontend.log"
