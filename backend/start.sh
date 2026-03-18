#!/bin/bash

echo "🚀 Iniciando servidor Backend do ERP Sindicato..."

# Verificar se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Instalar dependências se necessário
if [ ! -d "venv/lib/python3"*"/site-packages/fastapi" ]; then
    echo "📥 Instalando dependências..."
    pip install -r requirements.txt
fi

# Verificar se o .env existe
if [ ! -f ".env" ]; then
    echo "⚠️  Arquivo .env não encontrado!"
    echo "📝 Criando .env a partir do exemplo..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✅ Arquivo .env criado. Por favor, configure as variáveis de ambiente."
        echo "   Edite o arquivo .env com suas configurações antes de continuar."
        exit 1
    else
        echo "❌ Arquivo .env.example não encontrado!"
        exit 1
    fi
fi

# Verificar se as tabelas existem
echo "🔍 Verificando banco de dados..."
python3 init_db.py

echo ""
echo "✅ Ambiente configurado!"
echo "🌐 Iniciando servidor na porta 8102..."
echo "📚 Documentação disponível em: http://localhost:8102/docs"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8102






