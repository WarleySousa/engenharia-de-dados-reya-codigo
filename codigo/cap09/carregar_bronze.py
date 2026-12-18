"""Leva os arquivos de vendas ao BigQuery como chegaram: tudo texto, na camada bronze.

Uso (na pasta Livro):  python -m codigo.cap09.carregar_bronze --projeto SEU_PROJETO
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from codigo.cap04.sujar import sujar
from codigo.cap05.bigquery.carregar import RAIZ, _bq
from codigo.cap09.invalidas import plantar
from codigo.comum.gerar_dados import gerar

ARQUIVOS = {"vendas_sujas": "vendas_sujas.csv", "vendas_novas": "vendas_novas.csv", "produtos": "produtos.csv"}


def carregar_bronze(projeto):
    dados = RAIZ / "dados"
    gerar(dados)
    sujar(dados, dados / "vendas_sujas.csv")
    plantar(dados / "vendas_novas.csv")
    destino = dados / "parquet_cap09"
    destino.mkdir(exist_ok=True)
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    _bq(projeto, "mk", "--force", "--dataset", "bronze")
    for tabela, arquivo in ARQUIVOS.items():
        frame = pd.read_csv(dados / arquivo, dtype=str, keep_default_na=False)
        frame["carregado_em"] = agora
        frame.to_parquet(destino / f"{tabela}.parquet", index=False)
        _bq(projeto, "load", "--replace", "--source_format=PARQUET", f"bronze.{tabela}",
            f"dados/parquet_cap09/{tabela}.parquet")


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    carregar_bronze(opcoes.parse_args().projeto)
    print("bronze carregada")
