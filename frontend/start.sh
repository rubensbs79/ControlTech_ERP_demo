#!/bin/bash
# Desenvolvimento local: Vite + HMR (npm run dev). NÃO use este script no servidor público.
# Demo/produção: use ./run_service.sh após npm run build (ou restart_frontend.sh).

echo "🚀 Iniciando servidor Frontend do ERP Sindicato (MODO DEV — Vite/HMR)..."

# Verificar se node_modules existe
if [ ! -d "node_modules" ]; then
    echo "📥 Instalando dependências..."
    npm install
fi

# Verificar se o .env existe
if [ ! -f ".env" ]; then
    echo "⚠️  Arquivo .env não encontrado!"
    echo "📝 Criando .env a partir do exemplo..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✅ Arquivo .env criado."
    else
        echo "❌ Arquivo .env.example não encontrado!"
        exit 1
    fi
fi

echo ""
echo "✅ Ambiente configurado!"
echo "🌐 Iniciando servidor na porta 8101..."
echo ""

npm run dev






