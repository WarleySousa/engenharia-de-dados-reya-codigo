"""Recria a análise da loja na nuvem com um comando. Pode repetir: as tabelas são substituídas.

Uso (na pasta Livro):  python -m codigo.cap14.publicar --projeto SEU_PROJETO
Para desfazer:         python -m codigo.cap14.publicar --projeto SEU_PROJETO --apagar
"""
import argparse
from decimal import Decimal

from codigo.cap05.bigquery.carregar import ESQUEMAS, _bq, consultar
from codigo.cap05.rodar import RAIZ
from codigo.comum.gerar_dados import gerar

CONJUNTO = "loja_nuvem"

GOLD = f"""
CREATE OR REPLACE TABLE {CONJUNTO}.vendas_mensais AS
SELECT DATE_TRUNC(DATE(p.data_pedido), MONTH) AS mes,
       SUM(i.quantidade * i.preco_unitario) AS total
FROM {CONJUNTO}.pedidos AS p
JOIN {CONJUNTO}.itens_pedido AS i USING (id_pedido)
WHERE p.status = 'pago'
GROUP BY mes
"""


def publicar(projeto: str) -> dict:
    gerar(RAIZ / "dados")
    _bq(projeto, "mk", "--force", "--dataset", CONJUNTO)
    for tabela in ("pedidos", "itens_pedido"):          # só o necessário: nada de dados de clientes
        _bq(projeto, "load", "--replace", "--source_format=CSV", "--skip_leading_rows=1",
            f"{CONJUNTO}.{tabela}", f"dados/{tabela}.csv", ESQUEMAS[tabela])
    _bq(projeto, "query", "--use_legacy_sql=false", entrada=GOLD)
    return {"meses": int(consultar(projeto, f"SELECT COUNT(*) FROM {CONJUNTO}.vendas_mensais")),
            "total": Decimal(consultar(projeto, f"SELECT SUM(total) FROM {CONJUNTO}.vendas_mensais"))}


def apagar(projeto: str) -> None:
    _bq(projeto, "rm", "--recursive", "--force", "--dataset", CONJUNTO)


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    opcoes.add_argument("--apagar", action="store_true")
    escolha = opcoes.parse_args()
    if escolha.apagar:
        apagar(escolha.projeto)
        print("apagado", CONJUNTO)
    else:
        resultado = publicar(escolha.projeto)
        print("meses", resultado["meses"])
        print("total", resultado["total"])
