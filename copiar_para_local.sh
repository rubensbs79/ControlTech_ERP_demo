#!/bin/bash
# Script para copiar aplicação para pasta local
# Uso: ./copiar_para_local.sh /caminho/destino

DESTINO="$1"

if [ -z "$DESTINO" ]; then
    echo "❌ Erro: Caminho de destino não informado"
    echo "Uso: $0 /caminho/destino"
    echo "Exemplo: $0 /Users/pge/Documents/cursor/sis_financeiro"
    exit 1
fi

ORIGEM="/opt/ControlTech_ERP"

echo "════════════════════════════════════════════════════════════"
echo "  📦 CÓPIA INTEGRAL DA APLICAÇÃO"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Origem: $ORIGEM"
echo "Destino: $DESTINO"
echo ""

# Criar diretório de destino se não existir
mkdir -p "$DESTINO"

# Copiar aplicação (excluindo node_modules, venv, etc)
echo "📋 Copiando arquivos..."
rsync -av --progress \
    --exclude='node_modules' \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='dist' \
    --exclude='*.log' \
    --exclude='.env' \
    --exclude='uploads/comprovantes/*' \
    --exclude='uploads/logos/*' \
    "$ORIGEM/" "$DESTINO/"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Cópia concluída com sucesso!"
    echo ""
    echo "📝 Próximos passos:"
    echo "   1. Instalar dependências do backend:"
    echo "      cd $DESTINO/backend"
    echo "      python3 -m venv venv"
    echo "      source venv/bin/activate"
    echo "      pip install -r requirements.txt"
    echo ""
    echo "   2. Instalar dependências do frontend:"
    echo "      cd $DESTINO/frontend"
    echo "      npm install"
    echo ""
    echo "   3. Configurar arquivo .env no backend se necessário"
    echo ""
else
    echo "❌ Erro ao copiar arquivos"
    exit 1
fi
