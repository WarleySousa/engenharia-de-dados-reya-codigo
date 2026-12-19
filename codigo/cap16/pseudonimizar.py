"""Troca quem é o cliente por um código calculado com uma chave secreta (HMAC).

Uso (na pasta Livro):  defina CHAVE_PSEUDONIMO e rode  python -m codigo.cap16.pseudonimizar
A chave nunca vai para o código nem para o Git. Quem a tem consegue refazer a ligação.
"""
import csv
import hashlib
import hmac
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def codigo_de(valor: str, chave: str) -> str:
    return hmac.new(chave.encode("utf-8"), valor.encode("utf-8"), hashlib.sha256).hexdigest()[:32]


def pseudonimizar(origem: Path, destino: Path, chave: str) -> int:
    if not chave or len(chave) < 16:
        raise ValueError("defina CHAVE_PSEUDONIMO com pelo menos 16 caracteres")
    with open(origem, encoding="utf-8", newline="") as entrada:
        clientes = list(csv.DictReader(entrada))
    with open(destino, "w", encoding="utf-8", newline="") as arquivo:
        saida = csv.writer(arquivo, lineterminator="\n")
        saida.writerow(["pseudonimo", "uf"])              # só o que a análise precisa
        for cliente in clientes:
            saida.writerow([codigo_de(cliente["email"], chave), cliente["uf"]])
    return len(clientes)


if __name__ == "__main__":
    try:
        quantos = pseudonimizar(RAIZ / "dados" / "clientes.csv",
                                RAIZ / "dados" / "clientes_pseudonimos.csv",
                                os.environ.get("CHAVE_PSEUDONIMO"))
    except ValueError as erro:
        sys.exit(f"ERRO: {erro}")
    print(f"{quantos} clientes pseudonimizados")
