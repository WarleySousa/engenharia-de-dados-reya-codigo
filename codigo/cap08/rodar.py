"""Executa os exemplos do capítulo 8 e grava as saídas.

Uso (na pasta Livro):  python -m codigo.cap08.rodar
"""
import os
import subprocess
import sys
from pathlib import Path

from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"


def executar(script):
    gerar(RAIZ / "dados")
    feito = subprocess.run([sys.executable, str(script)], cwd=RAIZ, capture_output=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(RAIZ)})
    if feito.returncode != 0:
        raise RuntimeError(feito.stderr.decode("utf-8", "replace"))
    return feito.stdout.decode("utf-8").replace("\r\n", "\n").rstrip() + "\n"


def roteiro():
    yield "api", CAP / "exemplos/api.py"
    yield "site", CAP / "exemplos/site.py"
    yield "robots", CAP / "exemplos/robots.py"
    yield "sem_tratamento", CAP / "evite/sem_tratamento.py"
    yield "desafio", CAP / "exemplos/desafio.py"


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, script in roteiro():
        (SAIDAS / f"{nome}.txt").write_text(executar(script), encoding="utf-8", newline="\n")
        print("ok", nome)
