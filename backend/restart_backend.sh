#!/bin/bash

echo "🔄 Reiniciando Backend..."

# Matar processos nas portas 8102 e 8000 (caso haja processo antigo)
lsof -ti:8102 | xargs kill -9 2>/dev/null
lsof -ti:8000 | xargs kill -9 2>/dev/null
sleep 1

cd "$(dirname "$0")"

# Ativar ambiente virtual
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Ambiente virtual não encontrado!"
    exit 1
fi

# Atualizar banco de dados (executar rapidamente)
echo "🔧 Atualizando banco de dados..."
python update_database_fields.py 2>&1 | grep -E "(✅|❌|📦)" || true

# Iniciar backend em background
echo "🚀 Iniciando backend na porta 8102..."
nohup uvicorn app.main:app --reload --host 0.0.0.0 --port 8102 > /opt/sindicato/backend.log 2>&1 &
BACKEND_PID=$!
echo "✅ Backend iniciado (PID: $BACKEND_PID)"
echo "📝 Logs: tail -f /opt/sindicato/backend.log"
sleep 2
echo "✅ Backend pronto!"






