#!/bin/bash
# Script para executar migration de despesas_campanha

echo "Executando migration de campanha_evento_id para despesas..."
mysql -u root -p'..Rubens096' -h 172.16.98.8 erp_sindicato < /opt/sindicato/backend/migration_despesas_campanha.sql

if [ $? -eq 0 ]; then
    echo "Migration executada com sucesso!"
else
    echo "Erro ao executar migration. Verifique os erros acima."
    exit 1
fi




