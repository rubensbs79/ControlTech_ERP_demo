#!/bin/bash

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

cd "$SCRIPT_DIR" || exit 1

echo "🚀 Iniciando servidor Backend (porta ${BACKEND_PORT})..."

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
echo "🌐 Iniciando servidor na porta ${BACKEND_PORT}..."
echo "📚 Documentação disponível em: http://localhost:${BACKEND_PORT}/docs"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port "${BACKEND_PORT}"






