#!/usr/bin/env bash
# Alinha o código de PRODUÇÃO ao repositório clonado a partir do mesmo Git do DEMO,
# preservando .env, .runtime.env e uploads no servidor de produção.
#
# Pré-requisito recomendado: backup do MySQL do ambiente de produção.
#
# Uso no SERVIDOR (ajuste os caminhos):
#   chmod +x scripts/atualizar_producao_desde_demo.sh
#   ./scripts/atualizar_producao_desde_demo.sh
#
# Se os caminhos forem diferentes no servidor:
#   export ORIGEM=/opt/ControlTech_ERP_demo
#   export DESTINO=/opt/ControlTech_ERP
#   ./scripts/atualizar_producao_desde_demo.sh

set -euo pipefail

# Caminhos padrão alinhados ao repositório (ControlTech_ERP_demo / ControlTech_ERP).
ORIGEM="${ORIGEM:-/opt/ControlTech_ERP_demo}"
DESTINO="${DESTINO:-/opt/ControlTech_ERP}"

if [[ ! -d "$ORIGEM" ]]; then
  echo "Origem inexistente: $ORIGEM" >&2
  exit 1
fi
if [[ ! -d "$DESTINO" ]]; then
  echo "Destino inexistente: $DESTINO" >&2
  exit 1
fi

echo "== Sincronizando código: $ORIGEM -> $DESTINO (sem sobrescrever env nem uploads) =="
rsync -a \
  --exclude '.git/' \
  --exclude 'backend/venv/' \
  --exclude 'frontend/node_modules/' \
  --exclude 'backend/.env' \
  --exclude '.runtime.env' \
  --exclude 'frontend/.env' \
  --exclude 'frontend/.env.production' \
  --exclude 'backend/uploads/' \
  --exclude '**/uploads/**' \
  --exclude '**/__pycache__/' \
  --exclude '*.pyc' \
  --exclude 'database_backup.sql' \
  --exclude 'database_backup_clean.sql' \
  --exclude 'database_backup*.sql' \
  "$ORIGEM/" "$DESTINO/"

if [[ ! -f "$DESTINO/.runtime.env" ]]; then
  SRC_EXAMPLE=""
  if [[ -f "$DESTINO/runtime.env.producao.example" ]]; then
    SRC_EXAMPLE="$DESTINO/runtime.env.producao.example"
  elif [[ -f "$ORIGEM/runtime.env.producao.example" ]]; then
    SRC_EXAMPLE="$ORIGEM/runtime.env.producao.example"
  fi
  if [[ -n "$SRC_EXAMPLE" ]]; then
    echo "== Criando $DESTINO/.runtime.env a partir de $SRC_EXAMPLE =="
    cp "$SRC_EXAMPLE" "$DESTINO/.runtime.env"
    echo "    Ajuste FRONTEND_URL, APP_DOMAINS e confirme portas 8001/8002 antes do restart."
  else
    echo "AVISO: runtime.env.producao.example não encontrado; crie $DESTINO/.runtime.env manualmente." >&2
  fi
else
  echo "== Mantido $DESTINO/.runtime.env (não sobrescrito pelo rsync) =="
fi

echo "== Portas: demo 8101/8102; produção normalmente 8001/8002 (definidas em .runtime.env) =="
echo "    Frontend: frontend/.env.production → VITE_API_URL (ex.: http://IP:8002/api ou /api) e npm run build"

echo ""
echo "Próximos passos no DESTINO ($DESTINO):"
echo "  1) .runtime.env (veja runtime.env.producao.example) e backend/.env: APP_DOMAINS, FRONTEND_URL, DATABASE_URL."
echo "  2) backend: source venv/bin/activate && pip install -r requirements.txt"
echo "  3) frontend: npm ci && npm run build"
echo "  4) systemctl restart <serviços backend e frontend de produção>"
echo "Feito."
