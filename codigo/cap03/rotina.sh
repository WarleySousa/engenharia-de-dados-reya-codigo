#!/usr/bin/env bash
# Copia os arquivos CSV do dia para uma pasta com a data. Pode rodar de novo.
set -euo pipefail

origem="${1:-dados}"
destino="${2:-copias}/$(date +%F)"

mkdir -p "$destino"
cp "$origem"/*.csv "$destino"/
echo "$(ls "$destino"/*.csv | wc -l) arquivos copiados"
