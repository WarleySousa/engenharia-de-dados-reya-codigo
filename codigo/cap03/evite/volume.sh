#!/usr/bin/env bash
# "down" guarda os dados; "down -v" apaga.
set -euo pipefail
export POSTGRES_PASSWORD="somente-para-teste"
compose() { docker compose -p loja_volume -f codigo/cap03/compose.yaml "$@"; }
sql() { compose exec -T banco psql -At -U postgres -d loja_aurora -c "$1"; }
tabelas="select count(*) from pg_tables where schemaname = 'public'"
trap 'compose down -v >/dev/null 2>&1' EXIT

compose up -d --wait >/dev/null 2>&1
sql "create table pedidos (id int)" >/dev/null

compose down >/dev/null 2>&1; compose up -d --wait >/dev/null 2>&1
echo "tabelas depois de down:    $(sql "$tabelas")"

compose down -v >/dev/null 2>&1; compose up -d --wait >/dev/null 2>&1
echo "tabelas depois de down -v: $(sql "$tabelas")"
