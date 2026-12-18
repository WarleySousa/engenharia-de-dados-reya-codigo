#!/usr/bin/env bash
# Sobe um PostgreSQL em contêiner e cria nele as tabelas da loja.
set -euo pipefail
export POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-somente-para-teste}"
compose() { docker compose -p loja_exemplo -f codigo/cap03/compose.yaml "$@"; }
trap 'compose down -v >/dev/null 2>&1' EXIT

compose up -d --wait >/dev/null 2>&1
compose exec -T banco psql -q -U postgres -d loja_aurora < codigo/cap05/postgres/01_criar.sql
compose exec -T banco psql -U postgres -d loja_aurora -c '\dt'
