#!/bin/bash
# Instala os units DEMO com os nomes usados no servidor (backend-demo / frontend-demo).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCMD=(systemctl)
CP=(cp)
if [[ "$(id -u)" -ne 0 ]]; then SCMD=(sudo systemctl); CP=(sudo cp); fi

echo "Copiando units de $ROOT para /etc/systemd/system/ ..."
"${CP[@]}" "$ROOT/controltech-erp-backend-demo.service" /etc/systemd/system/
"${CP[@]}" "$ROOT/controltech-erp-frontend-demo.service" /etc/systemd/system/

"${SCMD[@]}" daemon-reload
echo "OK. Comandos úteis:"
echo "  ${SCMD[*]} restart controltech-erp-backend-demo.service"
echo "  ${SCMD[*]} restart controltech-erp-frontend-demo.service"
echo "  ${SCMD[*]} status controltech-erp-backend-demo.service --no-pager"
