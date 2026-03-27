#!/usr/bin/env bash
# Verifica MySQL (contas + master), backend /docs e, se DEMO_MASTER_PASSWORD estiver definida, login + contas-receber.
# Uso:
#   ./scripts/verificar_stack_demo.sh
#   MYSQL_PWD='sua_senha_mysql' ./scripts/verificar_stack_demo.sh
#   DEMO_MASTER_PASSWORD='senha_do_master_no_app' ./scripts/verificar_stack_demo.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACK_PORT="${BACKEND_PORT:-8102}"
DB_NAME="${MYSQL_DATABASE:-controltech_erp_demo}"

echo "== 1) Backend http://127.0.0.1:${BACK_PORT}/docs =="
curl -s -o /dev/null -w "HTTP %{http_code}\n" "http://127.0.0.1:${BACK_PORT}/docs" || echo "Falhou (backend parado ou outra porta?)"

echo ""
echo "== 2) MySQL: contas_receber + usuário master (MYSQL_PWD ou .my.cnf) =="
if command -v mysql >/dev/null 2>&1; then
  mysql -u root --default-character-set=utf8mb4 "${DB_NAME}" -e "
    SELECT 'contas_receber' AS t, COUNT(*) AS n FROM contas_receber
    UNION ALL SELECT 'empresa', COUNT(*) FROM empresa;
    SELECT id, email, tipo_usuario, is_master, empresa_id FROM usuarios WHERE tipo_usuario='master' OR is_master=1 LIMIT 5;
  " 2>/dev/null || echo "Configure MYSQL_PWD ou ajuste usuário/host do MySQL."
else
  echo "mysql cliente não instalado."
fi

echo ""
echo "== 3) API (opcional): export DEMO_MASTER_PASSWORD='senha' =="
if [[ -n "${DEMO_MASTER_PASSWORD:-}" ]]; then
  JSON=$(curl -s -X POST "http://127.0.0.1:${BACK_PORT}/api/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"master@adm.com\",\"senha\":\"${DEMO_MASTER_PASSWORD}\"}")
  TOKEN=$(echo "$JSON" | python3 -c "import sys,json; d=json.load(sys.stdin); t=d.get('token'); print(t.get('access_token','') if isinstance(t,dict) else '')" 2>/dev/null || true)
  if [[ -z "$TOKEN" ]] || [[ "$TOKEN" == "None" ]]; then
    echo "Login falhou ou resposta inesperada. JSON: ${JSON:0:200}"
  else
    N=$(curl -s "http://127.0.0.1:${BACK_PORT}/api/contas-receber?empresa_id=1" -H "Authorization: Bearer $TOKEN" | python3 -c "import sys,json; d=json.load(sys.stdin); print(len(d) if isinstance(d,list) else -1)")
    echo "GET /api/contas-receber?empresa_id=1 → ${N} itens (esperado > 0 se houver dados na empresa 1)"
  fi
else
  echo "Pule ou defina DEMO_MASTER_PASSWORD para testar login + contas."
fi

echo ""
echo "Projeto: ${ROOT}"
echo "Senha padrão do usuário master demo (seed): ver backend/create_master.py e backend/setup_multi_empresa.sh"
