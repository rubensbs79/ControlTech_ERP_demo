#!/bin/bash

echo "════════════════════════════════════════════════════════════"
echo "  🚀 CONFIGURAÇÃO MULTI-EMPRESA"
echo "════════════════════════════════════════════════════════════"
echo ""

cd "$(dirname "$0")"

# Ativar ambiente virtual
if [ ! -d "venv" ]; then
    echo "❌ Ambiente virtual não encontrado!"
    exit 1
fi

source venv/bin/activate

# 1. Executar migration SQL
echo "📊 PASSO 1: Executando migration do banco de dados..."
if [ -f "migration_multi_empresa.sql" ]; then
    mysql -u root -p'..Rubens096' -h 172.16.98.8 erp_sindicato < migration_multi_empresa.sql
    if [ $? -eq 0 ]; then
        echo "✅ Migration executada com sucesso!"
    else
        echo "⚠️  Erro ao executar migration. Verifique manualmente."
    fi
else
    echo "⚠️  Arquivo migration_multi_empresa.sql não encontrado!"
fi

echo ""
echo "👤 PASSO 2: Criando usuário master..."
python3 create_master.py

echo ""
echo "🏢 PASSO 3: Criando empresa demo..."
python3 create_empresa_demo.py

echo ""
echo "════════════════════════════════════════════════════════════"
echo "  ✅ CONFIGURAÇÃO CONCLUÍDA!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📋 Credenciais criadas:"
echo "   Master: master@adm.com / ..suporte096"
echo "   Demo Admin: admin@demo.com.br / demo123456"
echo ""
echo "⚠️  IMPORTANTE: Execute a migration SQL se ainda não executou!"
echo "   mysql -u root -p'..Rubens096' -h 172.16.98.8 erp_sindicato < migration_multi_empresa.sql"
echo ""






