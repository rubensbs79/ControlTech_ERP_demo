#!/usr/bin/env bash
# Deixa DEMO e PRODUÇÃO iguais em código; só mudam portas e arquivos locais (.runtime.env, .env, build).
#
# Uso (na RAIZ do projeto, ex.: /opt/ControlTech_ERP_demo ou /opt/ControlTech_ERP):
#   ./scripts/preparar_ambiente.sh demo
#   ./scripts/preparar_ambiente.sh prod
#
# Opções:
#   --overwrite          sobrescreve .runtime.env e frontend/.env.production
#   --vite-api-relative  VITE_API_URL=/api (Nginx no mesmo host)
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$SCRIPT_DIR")"
cd "$ROOT"

MODE=""
OVERWRITE=0
VITE_RELATIVE=0

for arg in "$@"; do
  case "$arg" in
    demo|prod) MODE="$arg" ;;
    --overwrite) OVERWRITE=1 ;;
    --vite-api-relative) VITE_RELATIVE=1 ;;
  esac
done

if [[ "$MODE" != "demo" && "$MODE" != "prod" ]]; then
  echo "Uso: $0 demo|prod [--overwrite] [--vite-api-relative]" >&2
  echo "  demo → portas 8101/8102 + .runtime.env a partir de .runtime.env.example" >&2
  echo "  prod → portas 8001/8002 + .runtime.env a partir de runtime.env.producao.example" >&2
  exit 1
fi

if [[ "$VITE_RELATIVE" -eq 1 ]]; then
  VITE_LINE="VITE_API_URL=/api"
else
  if [[ "$MODE" == "demo" ]]; then
    VITE_LINE="VITE_API_URL=http://127.0.0.1:8102/api"
  else
    VITE_LINE="VITE_API_URL=http://127.0.0.1:8002/api"
  fi
fi

write_runtime() {
  local src="$1"
  local dst="$ROOT/.runtime.env"
  if [[ ! -f "$src" ]]; then
    echo "Arquivo modelo não encontrado: $src" >&2
    exit 1
  fi
  if [[ -f "$dst" && "$OVERWRITE" -eq 0 ]]; then
    echo "Mantido $dst (use --overwrite para substituir pelo modelo)."
    return 0
  fi
  cp "$src" "$dst"
  echo "Criado/atualizado: $dst (a partir de $src)"
}

write_vite_prod() {
  local f="$ROOT/frontend/.env.production"
  if [[ -f "$f" && "$OVERWRITE" -eq 0 ]]; then
    echo "Mantido $f (use --overwrite para regenerar)."
    return 0
  fi
  cat >"$f" <<EOF
# Gerado por scripts/preparar_ambiente.sh ($MODE). Ajuste o host se acesso for externo.
$VITE_LINE
EOF
  echo "Criado/atualizado: $f"
}

if [[ "$MODE" == "demo" ]]; then
  write_runtime "$ROOT/.runtime.env.example"
else
  write_runtime "$ROOT/runtime.env.producao.example"
fi
write_vite_prod

echo ""
echo "== Ambiente '$MODE' alinhado (código igual; só portas e env locais diferem) =="
echo "Próximos comandos (rode na RAIZ ou nas pastas indicadas):"
echo "  1) backend/.env — copie de .env.example se precisar; DATABASE_URL do banco DESTE ambiente."
echo "  2) cd $ROOT/backend && source venv/bin/activate && pip install -r requirements.txt"
echo "  3) cd $ROOT/frontend && npm ci && npm run build"
echo "  4) Reinicie backend e frontend (run_service.sh, systemd ou o que você usa)."
echo "  5) Nginx: proxy /api → 127.0.0.1:\$(grep BACKEND_PORT $ROOT/.runtime.env | cut -d= -f2) e mesma lógica SPA do deploy/nginx-spa-exemplo.conf"
echo "Feito."
