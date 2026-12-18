"""Leva a loja ao BigQuery em três camadas e grava as saídas do capítulo 7.

Uso (na pasta Livro):  python -m codigo.cap07.bigquery.rodar --projeto SEU_PROJETO
Pode repetir: tudo é recriado.
"""
import argparse
import re
from pathlib import Path

from codigo.cap05.bigquery.carregar import RAIZ, _bq, tabela
from codigo.cap07.para_parquet import TABELAS, para_parquet
from codigo.comum.gerar_dados import gerar

BQ = Path(__file__).resolve().parent
SAIDAS = BQ.parent / "saidas"


def carregar_bronze(projeto):
    gerar(RAIZ / "dados")
    para_parquet(RAIZ / "dados", RAIZ / "dados" / "parquet")
    _bq(projeto, "mk", "--force", "--dataset", "bronze")
    for nome in TABELAS:
        _bq(projeto, "load", "--replace", "--source_format=PARQUET", f"bronze.{nome}",
            f"dados/parquet/{nome}.parquet")


def construir(projeto):
    carregar_bronze(projeto)
    for script in ("silver.sql", "gold.sql"):
        tabela(projeto, (BQ / script).read_text(encoding="utf-8"))


def bytes_lidos(projeto, sql):
    """Simula a consulta, sem custo, e devolve quantos bytes ela leria."""
    saida = _bq(projeto, "query", "--use_legacy_sql=false", "--dry_run", sql)
    return int(re.search(r"process (\d+) bytes", saida).group(1))


def saidas(projeto):
    dados = {}
    dados["tipos"] = tabela(projeto, """
        SELECT 'bronze' AS camada, column_name AS coluna, data_type AS tipo
        FROM bronze.INFORMATION_SCHEMA.COLUMNS
        WHERE table_name = 'itens_pedido' AND column_name IN ('quantidade', 'preco_unitario')
        UNION ALL
        SELECT 'silver', column_name, data_type
        FROM silver.INFORMATION_SCHEMA.COLUMNS
        WHERE table_name = 'itens_pedido' AND column_name IN ('quantidade', 'preco_unitario')
        ORDER BY camada, coluna""")
    dados["gold_mensal"] = tabela(projeto, "SELECT mes, total, pedidos FROM gold.vendas_mensais ORDER BY mes")
    todas = bytes_lidos(projeto, "SELECT * FROM silver.itens_pedido")
    uma = bytes_lidos(projeto, "SELECT id_pedido FROM silver.itens_pedido")
    dados["bytes_lidos"] = (f"SELECT *               : {todas:>7} bytes\n"
                            f"SELECT id_pedido       : {uma:>7} bytes\n")
    dados["desafio"] = tabela(projeto, (BQ / "desafio.sql").read_text(encoding="utf-8"))
    return dados


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    projeto = opcoes.parse_args().projeto
    SAIDAS.mkdir(exist_ok=True)
    construir(projeto)
    for nome, texto in saidas(projeto).items():
        (SAIDAS / f"{nome}.txt").write_text(texto, encoding="utf-8", newline="\n")
        print("ok", nome)
