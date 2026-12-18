"""Executa as consultas do capítulo no BigQuery e grava as saídas.

Uso (na pasta Livro):  python -m codigo.cap05.bigquery.rodar --projeto SEU_PROJETO
"""
import argparse

from codigo.cap05.bigquery.carregar import tabela
from codigo.cap05.rodar import CAP, SAIDAS

if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    projeto = opcoes.parse_args().projeto
    for script in sorted((CAP / "bigquery" / "consultas").glob("*.sql")):
        saida = tabela(projeto, script.read_text(encoding="utf-8"))
        (SAIDAS / f"bq_{script.stem}.txt").write_text(saida, encoding="utf-8", newline="\n")
        print("ok", script.stem)
