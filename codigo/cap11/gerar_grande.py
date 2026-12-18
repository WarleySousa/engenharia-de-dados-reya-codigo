"""Amplia a base da loja copiando os pedidos várias vezes, com identificadores novos.

Uso (na pasta Livro):  python -m codigo.cap11.gerar_grande 100
Cada cópia soma o mesmo total: a base ampliada vale o total original vezes o número de cópias.
"""
import csv
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def ampliar(origem: Path, destino: Path, vezes: int) -> dict:
    destino.mkdir(parents=True, exist_ok=True)
    for nome in ("clientes.csv", "produtos.csv"):
        shutil.copyfile(origem / nome, destino / nome)
    with open(origem / "pedidos.csv", encoding="utf-8", newline="") as arquivo:
        salto = max(int(linha["id_pedido"]) for linha in csv.DictReader(arquivo))
    contagem = {}
    for nome in ("pedidos", "itens_pedido"):
        with open(origem / f"{nome}.csv", encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.reader(arquivo))
        cabecalho, linhas = linhas[0], linhas[1:]
        coluna = cabecalho.index("id_pedido")
        with open(destino / f"{nome}.csv", "w", encoding="utf-8", newline="") as arquivo:
            saida = csv.writer(arquivo, lineterminator="\n")
            saida.writerow(cabecalho)
            for copia in range(vezes):
                for linha in linhas:
                    nova = list(linha)
                    nova[coluna] = int(nova[coluna]) + copia * salto
                    saida.writerow(nova)
        contagem[nome] = len(linhas) * vezes
    return contagem


if __name__ == "__main__":
    vezes = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    print(ampliar(RAIZ / "dados", RAIZ / "dados" / "grande", vezes))
