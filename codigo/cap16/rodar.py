"""Executa os programas do capítulo 16 e grava as saídas."""
import os
import subprocess
import sys
from pathlib import Path

CAP = Path(__file__).resolve().parent
SAIDAS = CAP / "saidas"


def _rodar(modulo, **ambiente):
    env = {k: v for k, v in os.environ.items() if k != "CHAVE_PSEUDONIMO"}
    env.update(ambiente, PYTHONIOENCODING="utf-8")
    feito = subprocess.run([sys.executable, "-m", modulo], cwd=CAP.parents[1], env=env, capture_output=True)
    return (feito.stdout + feito.stderr).decode("utf-8").replace("\r\n", "\n")


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    casos = {"observar": ("codigo.cap16.observar", {}),
             "sem_chave": ("codigo.cap16.pseudonimizar", {}),
             "com_chave": ("codigo.cap16.pseudonimizar", {"CHAVE_PSEUDONIMO": "somente-para-este-teste-local"}),
             "hash": ("codigo.cap16.evite.hash_sem_chave", {})}
    for nome, (modulo, ambiente) in casos.items():
        (SAIDAS / f"{nome}.txt").write_text(_rodar(modulo, **ambiente), encoding="utf-8", newline="\n")
        print("==", nome, "\n" + (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))
