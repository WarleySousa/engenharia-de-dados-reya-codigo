"""O projeto da Loja Aurora de ponta a ponta, sem banco nem nuvem: dados, conferência e relatório.

Uso (na pasta Livro):  python -m codigo.cap18.projeto_final
Precisa do Python com a biblioteca Pillow (capítulo 4: pip install -r requirements.txt).
"""
import csv
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from codigo.cap15.graficos import NOMES, gerar_figuras
from codigo.cap16.observar import verificar
from codigo.comum.gerar_dados import gerar

RAIZ = Path(__file__).resolve().parents[2]


def _ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def em_reais(valor: Decimal) -> str:
    return f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def vendas(pasta: Path) -> list:
    """Vendas pagas por mês, calculadas dos arquivos."""
    mes_do_pedido = {p["id_pedido"]: int(p["data_pedido"][5:7])
                     for p in _ler(pasta / "pedidos.csv") if p["status"] == "pago"}
    somas = {}
    for item in _ler(pasta / "itens_pedido.csv"):
        if item["id_pedido"] in mes_do_pedido:
            mes = mes_do_pedido[item["id_pedido"]]
            somas[mes] = somas.get(mes, 0) + int(item["quantidade"]) * Decimal(item["preco_unitario"])
    return [(NOMES[mes - 1], somas[mes]) for mes in sorted(somas)]


def executar(pasta: Path) -> dict:
    gerar(pasta)                                                     # 1. coletar
    meses = vendas(pasta)                                            # 2. transformar
    total = sum(valor for _, valor in meses)
    ultimo = max(datetime.fromisoformat(p["data_pedido"]) for p in _ler(pasta / "pedidos.csv"))
    alertas = verificar(pasta, ultimo + timedelta(hours=2))          # 3. conferir
    gerar_figuras(pasta / "figuras")                                 # 4. mostrar
    linhas = ["# Loja Aurora: vendas pagas em 2026", "", f"**Total: R$ {em_reais(total)}**", "",
              "| Mês | R$ |", "|---|---|", *[f"| {nome} | {em_reais(v)} |" for nome, v in meses], "",
              "Conferências: " + ("sem alertas" if not alertas else "; ".join(alertas))]
    (pasta / "relatorio.md").write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")
    return {"total": total, "meses": meses, "alertas": alertas}


if __name__ == "__main__":
    destino = RAIZ / "dados" / "projeto_final"
    executar(destino)
    print((destino / "relatorio.md").read_text(encoding="utf-8"))
