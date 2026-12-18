"""Gera os dados e confere o total pago. Se alguém mudar o cálculo ou os dados, o portão fecha."""
import csv
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from codigo.comum.gerar_dados import gerar

ESPERADO = Decimal("4513155.41")


def total_pago(pasta: Path) -> Decimal:
    with open(pasta / "pedidos.csv", encoding="utf-8", newline="") as arquivo:
        pagos = {l["id_pedido"] for l in csv.DictReader(arquivo) if l["status"] == "pago"}
    with open(pasta / "itens_pedido.csv", encoding="utf-8", newline="") as arquivo:
        return sum(int(l["quantidade"]) * Decimal(l["preco_unitario"])
                   for l in csv.DictReader(arquivo) if l["id_pedido"] in pagos)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        gerar(Path(tmp))
        total = total_pago(Path(tmp))
    print("TOTAL", total)
    sys.exit(0 if total == ESPERADO else f"total {total} difere do esperado {ESPERADO}")
