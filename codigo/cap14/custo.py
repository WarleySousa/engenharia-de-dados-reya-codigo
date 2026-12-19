"""Mede quanto cada consulta leria, sem executá-la (dry run), e estima o custo do mês.

Uso (na pasta Livro):  python -m codigo.cap14.custo --projeto SEU_PROJETO
Preço sob demanda consultado em 17/12/2026: confira o atual antes de decidir.
"""
import argparse
import json
from decimal import ROUND_HALF_UP, Decimal

from codigo.cap05.bigquery.carregar import _bq
from codigo.cap14.publicar import CONJUNTO

DOLARES_POR_TIB = Decimal("6.25")
TIB = 1024 ** 4
MINIMO_POR_CONSULTA = 10 * 1024 ** 2                    # por tabela lida; aqui, uma tabela

CONSULTAS = {
    "todas": f"SELECT * FROM {CONJUNTO}.itens_pedido",
    "uma_coluna": f"SELECT quantidade FROM {CONJUNTO}.itens_pedido",
}


def custo_no_mes(bytes_por_consulta: int, consultas: int) -> Decimal:
    total = max(bytes_por_consulta, MINIMO_POR_CONSULTA) * consultas
    pago = max(total - TIB, 0)                          # o primeiro TiB do mês não é cobrado
    return (Decimal(pago) / TIB * DOLARES_POR_TIB).quantize(Decimal("0.01"), ROUND_HALF_UP)


def medir(projeto: str) -> dict:
    medidas = {}
    for nome, sql in CONSULTAS.items():
        saida = _bq(projeto, "query", "--use_legacy_sql=false", "--dry_run", "--format=json",
                    entrada=sql)
        inicio = saida.index("{")
        medidas[nome] = int(json.loads(saida[inicio:])["statistics"]["totalBytesProcessed"])
    return medidas


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    for nome, quantos in medir(opcoes.parse_args().projeto).items():
        print(f"{nome:<12}{quantos:>10} bytes")
    print("\nSimulação: cada consulta lê 50 GiB")
    for consultas in (10, 100, 1000):
        print(f"{consultas:>5} consultas no mês: US$ {custo_no_mes(50 * 1024 ** 3, consultas)}")
