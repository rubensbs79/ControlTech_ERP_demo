#!/usr/bin/env bash
# Mostra tabela de versões, o que está em produção e solicitações pendentes.
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/erp_versions.py" status "$@"
