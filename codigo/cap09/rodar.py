"""Executa o ETL no PostgreSQL e o ELT com dbt no BigQuery e grava as saídas do capítulo 9.

Uso (na pasta Livro):  python -m codigo.cap09.rodar --projeto SEU_PROJETO
Variáveis do PostgreSQL: PGHOST, PGPORT, PGUSER, PGDATABASE; PSQL aponta o executável.
"""
import argparse
import os
import shutil
import subprocess
from pathlib import Path

from codigo.cap04.sujar import sujar
from codigo.cap05.bigquery.carregar import tabela
from codigo.cap05.rodar import RAIZ, rodar
from codigo.cap09.elt import construir, resumo
from codigo.cap09.invalidas import plantar
from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
SAIDAS = CAP / "saidas"
ETL = CAP / "etl"


def preparar_etl():
    dados = RAIZ / "dados"
    gerar(dados)
    sujar(dados, dados / "vendas_sujas.csv")
    plantar(dados / "vendas_novas.csv")
    rodar(RAIZ / "codigo/cap05/postgres/01_criar.sql")
    for script in ("01_stg.sql", "02_dw.sql"):
        rodar(ETL / script)


def sessao(script):
    """Roda um script que pode terminar em erro, na mesma sessão, e devolve o que o leitor veria."""
    psql = os.environ.get("PSQL") or shutil.which("psql")
    feito = subprocess.run([psql, "-X", "-q"], cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           input=script.read_bytes(), env={**os.environ, "PGCLIENTENCODING": "UTF8"})
    return feito.stdout.decode("utf-8", "replace").replace("\r\n", "\n").strip() + "\n"


def saidas_etl():
    preparar_etl()
    dados = {nome: rodar(CAP / f"exemplos/{nome}.sql") for nome in ("etl_contagens", "etl_quarentena", "etl_mensal", "etl_desafio")}
    dados["null_vazio"] = rodar(CAP / "evite/null_vazio.sql")
    dados["carga_que_apaga"] = sessao(CAP / "evite/carga_que_apaga.sql")
    dados["carga_segura"] = sessao(CAP / "evite/carga_segura.sql")
    return dados


def saidas_elt(projeto):
    resultado = construir(projeto)
    return {"elt_dbt": resumo(resultado["texto"]),
            "elt_mensal": tabela(projeto, "SELECT mes, total, pedidos FROM gold.vendas_mensais ORDER BY mes"),
            "elt_quarentena": tabela(projeto, "SELECT motivo, COUNT(*) AS linhas FROM silver.quarentena "
                                              "GROUP BY motivo ORDER BY motivo")}


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    projeto = opcoes.parse_args().projeto
    SAIDAS.mkdir(exist_ok=True)
    for nome, texto in {**saidas_etl(), **saidas_elt(projeto)}.items():
        (SAIDAS / f"{nome}.txt").write_text(texto, encoding="utf-8", newline="\n")
        print("ok", nome)
