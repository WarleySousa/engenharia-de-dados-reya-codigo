#!/usr/bin/env bash
# Sem "set -e", o script continua mesmo depois de um erro.
cd /pasta/que/nao/existe
echo "continuei, e estou apagando arquivos em: $(basename "$PWD")"
