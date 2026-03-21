#!/usr/bin/env bash
# Uso: ./scripts/solicitar_atualizacao_producao.sh v1.2.0 [--note "texto"]
# Grava em DESTINO (produção) o pedido de atualização; depois rode atualizar_producao_desde_demo + register.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$ROOT/erp_versions.py" request "$@"
