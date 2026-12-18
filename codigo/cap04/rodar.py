"""Executa os exemplos do capítulo 4 e grava as saídas.

Uso (na pasta Livro):  python -m codigo.cap04.rodar
"""
import os
import subprocess
import sys
from pathlib import Path

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"


def executar(argumentos):
    feito = subprocess.run([sys.executable, *argumentos], cwd=RAIZ, capture_output=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(RAIZ)})
    if feito.returncode != 0:
        raise RuntimeError(feito.stderr.decode("utf-8", "replace"))
    return feito.stdout.decode("utf-8").replace("\r\n", "\n").rstrip() + "\n"


def roteiro():
    yield "sujar", ["-m", "codigo.cap04.sujar"]
    yield "ler", ["codigo/cap04/exemplos/ler.py"]
    yield "limpar", ["-m", "codigo.cap04.limpar"]
    yield "somar", ["codigo/cap04/exemplos/somar.py"]
    yield "desafio", ["codigo/cap04/exemplos/desafio.py"]
    for script in sorted((CAP / "evite").glob("*.py")):
        yield script.stem, [f"codigo/cap04/evite/{script.name}"]


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, argumentos in roteiro():
        (SAIDAS / f"{nome}.txt").write_text(executar(argumentos), encoding="utf-8", newline="\n")
        print("ok", nome)
