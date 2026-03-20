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
# Se demo e produção são duas pastas no mesmo host:
#   export ORIGEM=/opt/controltech_erp_demo
#   export DESTINO=/opt/controltech_erp
#   ./scripts/atualizar_producao_desde_demo.sh

set -euo pipefail
# evita falha quando grep não encontra ocorrências
grep_traxx() { grep -RIn --exclude-dir=node_modules --exclude-dir=venv --exclude-dir=.git "$@" 2>/dev/null || true; }

ORIGEM="${ORIGEM:-/opt/controltech_erp_demo}"
DESTINO="${DESTINO:-/opt/controltech_erp}"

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
  "$ORIGEM/" "$DESTINO/"

echo "== Conferência (opcional): referências a traxxtecnologia em $DESTINO =="
grep_traxx 'traxxtecnologia' "$DESTINO" | head -30
echo "(se não apareceu nada acima, ok no código copiado)"

echo ""
echo "Próximos passos no DESTINO ($DESTINO):"
echo "  1) Editar .runtime.env e .env de PRODUÇÃO: APP_DOMAINS, FRONTEND_URL, DATABASE_URL (dados de produção)."
echo "  2) backend: source venv/bin/activate && pip install -r requirements.txt"
echo "  3) frontend: npm ci && npm run build"
echo "  4) systemctl restart <serviços backend e frontend de produção>"
echo "Feito."
