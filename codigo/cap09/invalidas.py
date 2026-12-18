"""Cria um arquivo de vendas novas, todas com defeito, para treinar a quarentena.

Uso (na pasta Livro):  python -m codigo.cap09.invalidas
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
COLUNAS = ["id_pedido", "data_pedido", "cliente_email", "cidade", "status",
           "id_produto", "quantidade", "preco_unitario"]


def plantar(destino: Path) -> dict:
    """Grava 10 linhas inválidas: 5 sem cliente, 3 com quantidade negativa e 2 com preço que não é número."""
    base = {"data_pedido": "2026-06-30 10:00:00", "cidade": "Recife", "status": "pago", "id_produto": "1"}
    linhas = []
    for n in range(5):
        linhas.append({**base, "id_pedido": str(90001 + n), "cliente_email": "", "quantidade": "1", "preco_unitario": "10.00"})
    for n in range(3):
        linhas.append({**base, "id_pedido": str(90006 + n), "cliente_email": "ana@example.com", "quantidade": "-2",
                       "preco_unitario": "10.00"})
    for n in range(2):
        linhas.append({**base, "id_pedido": str(90009 + n), "cliente_email": "ana@example.com", "quantidade": "1",
                       "preco_unitario": "caro"})
    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, COLUNAS, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(linhas)
    return {"cliente_ausente": 5, "quantidade_negativa": 3, "preco_invalido": 2}


if __name__ == "__main__":
    print(plantar(RAIZ / "dados" / "vendas_novas.csv"))
