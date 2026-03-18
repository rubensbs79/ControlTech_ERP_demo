#!/bin/bash
# Script para copiar aplicação - Execute no seu Mac
# Este script deve ser executado na sua máquina local (Mac)

SERVIDOR="usuario@servidor"  # AJUSTE: substitua pelo seu usuário e IP do servidor
DESTINO="/Users/pge/Documents/cursor/sis_financeiro"
ORIGEM="/opt/ControlTech_ERP"

echo "════════════════════════════════════════════════════════════"
echo "  📦 CÓPIA DA APLICAÇÃO PARA MÁQUINA LOCAL"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "⚠️  ATENÇÃO: Este script deve ser executado no seu Mac!"
echo ""
echo "Servidor: $SERVIDOR"
echo "Destino: $DESTINO"
echo ""

# Verificar se está no Mac
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "⚠️  Este script é para macOS. Executando método alternativo..."
fi

# Criar diretório de destino
mkdir -p "$DESTINO"

echo "📋 Copiando arquivos do servidor..."
echo ""

# Copiar usando rsync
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
    "$SERVIDOR:$ORIGEM/" "$DESTINO/"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Cópia concluída com sucesso!"
    echo ""
    echo "📝 Próximos passos:"
    echo ""
    echo "1. Instalar dependências do backend:"
    echo "   cd $DESTINO/backend"
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
    echo "   pip install -r requirements.txt"
    echo ""
    echo "2. Instalar dependências do frontend:"
    echo "   cd $DESTINO/frontend"
    echo "   npm install"
    echo ""
    echo "3. Configurar arquivo .env no backend se necessário"
    echo ""
else
    echo "❌ Erro ao copiar arquivos"
    echo ""
    echo "💡 Alternativa: Baixe o arquivo compactado:"
    echo "   scp $SERVIDOR:/opt/ControlTech_ERP_completo_*.tar.gz ~/Downloads/"
    echo "   cd /Users/pge/Documents/cursor/"
    echo "   tar -xzf ~/Downloads/ControlTech_ERP_completo_*.tar.gz"
    echo "   mv ControlTech_ERP sis_financeiro"
    exit 1
fi
