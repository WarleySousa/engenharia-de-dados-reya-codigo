#!/usr/bin/env bash
# O portão de qualidade: testa e só então empacota. O computador e o GitHub rodam este mesmo arquivo.
set -euo pipefail                 # qualquer falha encerra o script na hora
cd "$(dirname "$0")/../.."

rm -rf dist
python3 -m unittest testes.test_dados testes.test_cap12.PedidosDoFluxo
python3 -m codigo.cap13.conferir_total

mkdir -p dist                     # só chega aqui se tudo acima passou
tar --exclude=saida --exclude=ivy --exclude=__pycache__ -czf dist/loja-aurora.tar.gz codigo
echo "PACOTE dist/loja-aurora.tar.gz"
