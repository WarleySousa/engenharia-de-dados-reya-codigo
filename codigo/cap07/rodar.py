"""Executa os exemplos em Python do capítulo 7 e grava as saídas.

Uso (na pasta Livro):  python -m codigo.cap07.rodar
"""
import os
import subprocess
import sys
from pathlib import Path

from codigo.cap07.para_parquet import RAIZ, para_parquet
from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
SAIDAS = CAP / "saidas"


def executar(argumentos):
    gerar(RAIZ / "dados")
    para_parquet(RAIZ / "dados", RAIZ / "dados" / "parquet")
    feito = subprocess.run([sys.executable, *argumentos], cwd=RAIZ, capture_output=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(RAIZ)})
    if feito.returncode != 0:
        raise RuntimeError(feito.stderr.decode("utf-8", "replace"))
    return feito.stdout.decode("utf-8").replace("\r\n", "\n").rstrip() + "\n"


def roteiro():
    yield "parquet", ["-m", "codigo.cap07.para_parquet"]
    yield "tamanhos", ["codigo/cap07/exemplos/tamanhos.py"]


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, argumentos in roteiro():
        (SAIDAS / f"{nome}.txt").write_text(executar(argumentos), encoding="utf-8", newline="\n")
        print("ok", nome)
