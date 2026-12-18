#!/usr/bin/env bash
# Um repositório de treino, criado em uma pasta temporária.
set -euo pipefail
pasta=$(mktemp -d); trap 'rm -rf "$pasta"' EXIT
cd "$pasta"

git init -q -b main
git config user.name "Aluno" ; git config user.email "aluno@example.com"

echo "Loja Aurora" > leia-me.txt
git add leia-me.txt
git commit -qm "inicia o projeto"

git switch -qc relatorio            # nova linha de trabalho
echo "vendas por dia" > relatorio.txt
git add relatorio.txt
git commit -qm "adiciona o relatorio"

git switch -q main
git merge -q --no-ff relatorio -m "junta o relatorio"

git log --graph --format='%s'
