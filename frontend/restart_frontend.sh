#!/bin/bash

echo "🔄 Reiniciando Frontend..."

# Matar processo na porta 8101
lsof -ti:8101 | xargs kill -9 2>/dev/null
sleep 2

cd "$(dirname "$0")"

# Instalar dependências se necessário
if [ ! -d "node_modules" ]; then
    echo "📦 Instalando dependências..."
    npm install
fi

# Iniciar frontend
echo "🚀 Iniciando frontend na porta 8101..."
npm run dev






