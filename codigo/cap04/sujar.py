"""Cria um arquivo de vendas com defeitos conhecidos, para praticar a limpeza.

Uso (na pasta Livro):  python -m codigo.cap04.sujar
"""
import csv
import random
from datetime import datetime
from pathlib import Path

from codigo.comum.gerar_dados import gerar

RAIZ = Path(__file__).resolve().parents[2]
COLUNAS = ["id_pedido", "data_pedido", "cliente_email", "cidade", "status",
           "id_produto", "quantidade", "preco_unitario"]


def _ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def sujar(dados: Path, destino: Path, semente: int = 42) -> dict:
    """Junta os arquivos da loja em um só, planta defeitos e devolve quantos foram."""
    sorteio = random.Random(semente)
    clientes = {c["id_cliente"]: c for c in _ler(dados / "clientes.csv")}
    pedidos = {p["id_pedido"]: p for p in _ler(dados / "pedidos.csv")}
    linhas = []
    for item in _ler(dados / "itens_pedido.csv"):
        pedido = pedidos[item["id_pedido"]]
        cliente = clientes[pedido["id_cliente"]]
        linhas.append({**item, "data_pedido": pedido["data_pedido"], "status": pedido["status"],
                       "cliente_email": cliente["email"], "cidade": cliente["cidade"]})
    sem_cidade = sum(1 for l in linhas if l["cidade"] == "")

    for linha in sorteio.sample(linhas, 120):   # data no formato brasileiro
        momento = datetime.strptime(linha["data_pedido"], "%Y-%m-%d %H:%M:%S")
        linha["data_pedido"] = momento.strftime("%d/%m/%Y %H:%M:%S")
    for linha in sorteio.sample(linhas, 60):    # e-mail com espaços e maiúsculas
        linha["cliente_email"] = f"  {linha['cliente_email'].upper()} "
    for linha in sorteio.sample(linhas, 200):   # vírgula no lugar do ponto
        linha["preco_unitario"] = linha["preco_unitario"].replace(".", ",")
    for linha in sorteio.sample(linhas, 40):    # linhas repetidas
        linhas.insert(sorteio.randrange(len(linhas)), dict(linha))

    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, COLUNAS, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(linhas)
    # linhas repetidas não contam duas vezes: a limpeza as remove antes de corrigir o resto
    unicas = {(l["id_pedido"], l["id_produto"]): l for l in linhas}.values()
    return {"duplicadas": len(linhas) - len(unicas),
            "datas_convertidas": sum(1 for l in unicas if "/" in l["data_pedido"]),
            "emails_ajustados": sum(1 for l in unicas if l["cliente_email"] != l["cliente_email"].strip().lower()),
            "precos_convertidos": sum(1 for l in unicas if "," in l["preco_unitario"]),
            "cidades_preenchidas": sem_cidade}


if __name__ == "__main__":
    gerar(RAIZ / "dados")
    for nome, quantidade in sujar(RAIZ / "dados", RAIZ / "dados" / "vendas_sujas.csv").items():
        print(f"{nome}: {quantidade}")
