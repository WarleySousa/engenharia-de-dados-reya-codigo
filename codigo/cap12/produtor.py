"""Gera pedidos de exemplo, um JSON por linha, para enviar ao Kafka.

Uso:  python -m codigo.cap12.produtor 1      (ou 2)
"""
import json
import sys
from datetime import datetime, timedelta

INICIO = datetime(2026, 7, 1, 8, 0)


def _pedido(numero, cliente, momento, valor):
    return {"id_pedido": numero, "id_cliente": cliente,
            "data_hora": momento.strftime("%Y-%m-%d %H:%M:%S"), "valor": valor}


def lote(qual: int) -> list:
    if qual == 1:
        # pedidos comuns, um por minuto, sem cliente repetido em uma mesma janela
        eventos = [_pedido(3000 + i, 1 + i % 150, INICIO + timedelta(minutes=i), 50 + (i * 37) % 900)
                   for i in range(200)]
        for numero, posicao in ((3020, 20), (3095, 95), (3170, 170)):        # valores muito altos
            eventos[posicao] = _pedido(numero, eventos[posicao]["id_cliente"],
                                       INICIO + timedelta(minutes=posicao), 9000)
        for cliente, hora in ((901, 9), (902, 10)):                          # rajadas: 4 pedidos seguidos
            eventos += [_pedido(cliente * 10 + n, cliente, INICIO.replace(hour=hora, minute=n), 120)
                        for n in range(4)]
        eventos.append(_pedido(3999, 1, INICIO.replace(hour=12), 80))         # faz o relógio do fluxo avançar
        return eventos
    atrasados = [_pedido(9030 + n, 903, INICIO.replace(hour=9, minute=n), 110) for n in range(3)]
    return atrasados + [_pedido(4000, 7, INICIO.replace(hour=12, minute=30), 7500)]


if __name__ == "__main__":
    for evento in lote(int(sys.argv[1]) if len(sys.argv) > 1 else 1):
        print(json.dumps(evento))
