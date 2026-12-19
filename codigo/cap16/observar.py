"""Três perguntas sobre a carga: está em dia? o volume é normal? o total bate?

Uso (na pasta Livro):  python -m codigo.cap16.observar
"""
import csv
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
TOTAL_ESPERADO = Decimal("4513155.41")          # o que o sistema da loja registra
ATRASO_MAXIMO = timedelta(hours=24)
VARIACAO_ACEITA = 0.5                           # 50% para mais ou para menos


def _ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def verificar(pasta: Path, agora: datetime) -> list:
    pedidos = _ler(pasta / "pedidos.csv")
    datas = [datetime.fromisoformat(p["data_pedido"]) for p in pedidos]
    ultimo, alertas = max(datas), []

    if agora - ultimo > ATRASO_MAXIMO:
        alertas.append(f"ATRASO: o pedido mais novo é de {ultimo:%d/%m %H:%M}")

    semana = sum(d > ultimo - timedelta(days=7) for d in datas)
    antes = sum(ultimo - timedelta(days=35) < d <= ultimo - timedelta(days=7) for d in datas) / 4
    if abs(semana - antes) > VARIACAO_ACEITA * antes:
        alertas.append(f"VOLUME: {semana} pedidos na semana; a média anterior é {antes:.0f}")

    pagos = {p["id_pedido"] for p in pedidos if p["status"] == "pago"}
    total = sum(int(i["quantidade"]) * Decimal(i["preco_unitario"])
                for i in _ler(pasta / "itens_pedido.csv") if i["id_pedido"] in pagos)
    if total != TOTAL_ESPERADO:
        alertas.append(f"TOTAL: {total} difere de {TOTAL_ESPERADO}")
    return alertas


if __name__ == "__main__":
    from codigo.comum.gerar_dados import gerar

    gerar(RAIZ / "dados")
    ultimo = max(datetime.fromisoformat(p["data_pedido"])
                 for p in _ler(RAIZ / "dados" / "pedidos.csv"))
    for titulo, agora in (("duas horas depois do último pedido", ultimo + timedelta(hours=2)),
                          ("três dias depois, sem carga nova", ultimo + timedelta(days=3))):
        print(titulo + ":")
        for alerta in verificar(RAIZ / "dados", agora) or ["sem alertas"]:
            print("  " + alerta)
