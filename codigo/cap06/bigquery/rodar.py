"""Cria a estrela no BigQuery e grava as saídas do capítulo 6.

Uso (na pasta Livro):  python -m codigo.cap06.bigquery.rodar --projeto SEU_PROJETO
Antes: carregue a loja (python -m codigo.cap05.bigquery.carregar --projeto SEU_PROJETO)
"""
import argparse
import os
import re
import shutil
import subprocess
from pathlib import Path

from codigo.cap05.bigquery.carregar import RAIZ, _texto, tabela

BQ = Path(__file__).resolve().parent
SAIDAS = BQ.parent / "saidas"


def criar(projeto):
    for script in ("01_dimensoes.sql", "02_fato.sql"):
        tabela(projeto, (BQ / script).read_text(encoding="utf-8"))


def recusa(projeto):
    """Tenta o comando de alteração no sandbox e devolve só a mensagem, sem o projeto nem o número do trabalho."""
    bq = shutil.which("bq")
    feito = subprocess.run([bq, f"--project_id={projeto}", "--quiet", "query", "--use_legacy_sql=false"], cwd=RAIZ,
                           capture_output=True, input=(BQ / "atualizar_cliente.sql").read_bytes())
    texto = _texto(feito.stdout + feito.stderr)
    corpo = texto[texto.index("Billing has not"):]
    return re.sub(r"\s+", " ", corpo).strip() + "\n"


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    projeto = opcoes.parse_args().projeto
    SAIDAS.mkdir(exist_ok=True)
    criar(projeto)
    (SAIDAS / "estrela_bq.txt").write_text(tabela(projeto, (BQ / "estrela.sql").read_text(encoding="utf-8")),
                                           encoding="utf-8", newline="\n")
    (SAIDAS / "dml_recusado.txt").write_text(recusa(projeto), encoding="utf-8", newline="\n")
    print("ok")
