#!/usr/bin/env bash
# Alinha o código de PRODUÇÃO ao diretório DEMO, preservando .env, .runtime.env e uploads.
#
# Pré-requisito: backup do MySQL de produção.
#
# --- Uso típico (mesmo servidor, demo já na versão desejada) ---
#   ./scripts/atualizar_producao_desde_demo.sh
#
# --- Atualizar produção a partir de uma VERSÃO (tag) do Git no DEMO ---
#   GIT_REF=v1.1.0 ./scripts/atualizar_producao_desde_demo.sh
#   (o script faz checkout da tag em ORIGEM, rsync, e restaura o commit anterior do demo)
#
# Caminhos alternativos:
#   export ORIGEM=/opt/ControlTech_ERP_demo DESTINO=/opt/ControlTech_ERP
#   ./scripts/atualizar_producao_desde_demo.sh

set -euo pipefail

# Caminhos padrão (ControlTech_ERP_demo → ControlTech_ERP).
ORIGEM="${ORIGEM:-/opt/ControlTech_ERP_demo}"
DESTINO="${DESTINO:-/opt/ControlTech_ERP}"

# Serviços systemd em produção (ajuste se o nome no servidor for outro).
PROD_BACKEND_SVC="${PROD_BACKEND_SVC:-controltech-erp-backend.service}"
PROD_FRONTEND_SVC="${PROD_FRONTEND_SVC:-controltech-erp-frontend.service}"

_saved_demo_ref=""
_git_restore_demo() {
  [[ -n "$_saved_demo_ref" ]] || return 0
  echo "== Restaurando $ORIGEM no commit anterior ao rsync =="
  git -C "$ORIGEM" checkout "$_saved_demo_ref" || true
}

if [[ -n "${GIT_REF:-}" ]] && [[ -d "$ORIGEM/.git" ]]; then
  echo "== DEMO: usando revisão Git '$GIT_REF' em $ORIGEM =="
  _saved_demo_ref=$(git -C "$ORIGEM" rev-parse HEAD)
  trap '_git_restore_demo' EXIT
  git -C "$ORIGEM" fetch origin --tags 2>/dev/null || true
  git -C "$ORIGEM" checkout "$GIT_REF"
fi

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
  --exclude '.deploy_state.json' \
  --exclude '.update_request.json' \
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
echo "Próximos passos no DESTINO ($DESTINO) — mesmo fluxo do demo; só env/portas diferentes:"
echo "  1) Ajuste backend/.env (DATABASE_URL, etc.) — não veio do rsync."
echo "  2) Se .runtime.env for novo ou quiser realinhar portas 8001/8002 + build do front:"
echo "       cd $DESTINO && ./scripts/preparar_ambiente.sh prod"
echo "     (use --overwrite só se quiser sobrescrever .runtime.env e frontend/.env.production)"
echo "  3) cd $DESTINO/backend && source venv/bin/activate && pip install -r requirements.txt"
echo "  4) cd $DESTINO/frontend && npm ci && npm run build"
echo "  5) Reinicie serviços de PRODUÇÃO, por exemplo:"
echo "       sudo systemctl restart $PROD_BACKEND_SVC"
echo "       sudo systemctl restart $PROD_FRONTEND_SVC"
echo "  6) Registre a versão implantada (para a tabela de status / solicitações):"
if [[ -n "${GIT_REF:-}" ]]; then
  echo "       VERSION=$GIT_REF $DESTINO/scripts/registrar_deploy_producao.sh $GIT_REF"
else
  echo "       $DESTINO/scripts/registrar_deploy_producao.sh vX.Y.Z"
fi
echo "     Ver status: python3 $DESTINO/scripts/erp_versions.py status"
echo "Feito."
# Se GIT_REF foi usado, o trap EXIT restaura o commit anterior do diretório ORIGEM.
