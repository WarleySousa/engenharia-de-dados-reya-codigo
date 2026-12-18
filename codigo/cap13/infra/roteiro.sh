#!/usr/bin/env bash
# Cria, confere, muda e destrói o conjunto de dados. Precisa de PROJETO e GOOGLE_APPLICATION_CREDENTIALS.
set -e
cd "$(dirname "$0")"
export PATH="$HOME/livro-ferramentas/bin:$PATH" TF_DATA_DIR="$HOME/.loja-tofu"
V="-no-color -var projeto=$PROJETO"

tofu init -no-color >/dev/null
echo "### criar";    tofu apply $V -auto-approve          # no dia a dia: sem -auto-approve
echo "### conferir"; tofu plan $V
echo "### mudar";    tofu apply $V -auto-approve -var "descricao=Alertas em tempo real"
echo "### destruir"; tofu destroy $V -auto-approve
