#!/bin/bash
# Reinicia a DEMO via systemd (nomes: controltech-erp-*-demo.service).
# Portas típicas: ver .runtime.env (ex. 8101/8102 ou 8201/8202).
#
# Se os units não existirem: bash scripts/install_systemd_demo_units.sh

set -euo pipefail

BACK_SVC="${BACK_SVC:-controltech-erp-backend-demo.service}"
FRONT_SVC="${FRONT_SVC:-controltech-erp-frontend-demo.service}"
SCMD=(systemctl)
if [[ "$(id -u)" -ne 0 ]]; then SCMD=(sudo systemctl); fi

if ! "${SCMD[@]}" list-unit-files --type=service 2>/dev/null | grep -q "^${BACK_SVC}"; then
  echo "❌ Unit não encontrada: ${BACK_SVC}"
  echo "   Instale: sudo bash /opt/ControlTech_ERP_demo/scripts/install_systemd_demo_units.sh"
  echo "   Ou copie manualmente os .service do repositório para /etc/systemd/system/"
  exit 1
fi

echo "🔄 Reiniciando ${BACK_SVC} e ${FRONT_SVC}..."
"${SCMD[@]}" restart "${BACK_SVC}"
"${SCMD[@]}" restart "${FRONT_SVC}"
echo ""
"${SCMD[@]}" status "${BACK_SVC}" --no-pager || true
echo ""
"${SCMD[@]}" status "${FRONT_SVC}" --no-pager || true
