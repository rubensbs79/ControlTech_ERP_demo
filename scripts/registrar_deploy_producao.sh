#!/usr/bin/env bash
# Uso: ./scripts/registrar_deploy_producao.sh v1.1.0
# Rode após build, migrações e restart em produção. Remove solicitação se bater com a versão.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$ROOT/erp_versions.py" register "$@"
