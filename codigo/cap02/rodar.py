"""Executa os exemplos SQL do capítulo 2 no PostgreSQL e grava o resultado, inclusive os erros.

Uso (na pasta Livro):  python -m codigo.cap02.rodar
Conexão: variáveis PGHOST, PGPORT, PGUSER, PGDATABASE; PSQL aponta o executável.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from codigo.cap05.rodar import RAIZ, _psql

CAP = Path(__file__).resolve().parent
SAIDAS = CAP / "saidas"


def executar(script: Path) -> str:
    """Devolve a tabela ou, se o banco recusar, a mensagem de erro como o leitor a verá."""
    psql = os.environ.get("PSQL") or shutil.which("psql")
    feito = subprocess.run([psql, "-X", "-q", "-v", "ON_ERROR_STOP=1"], cwd=RAIZ, capture_output=True,
                           input=script.read_bytes(), env={**os.environ, "PGCLIENTENCODING": "UTF8"})
    saida = (feito.stdout + feito.stderr).decode("utf-8", "replace")
    return saida.replace("\r\n", "\n").strip() + "\n"


def mascara() -> str:
    feito = subprocess.run([sys.executable, "-m", "codigo.cap02.mascarar"], cwd=RAIZ, capture_output=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(RAIZ)})
    return feito.stdout.decode("utf-8").replace("\r\n", "\n").strip() + "\n"


def ha_banco():
    try:
        _psql(["-At", "-c", "select 1"])
        return True
    except Exception:
        return False


def roteiro():
    for script in sorted((CAP / "evite").glob("*.sql")) + sorted((CAP / "exemplos").glob("*.sql")):
        yield script.stem, script


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, script in roteiro():
        (SAIDAS / f"{nome}.txt").write_text(executar(script), encoding="utf-8", newline="\n")
        print("ok", nome)
    (SAIDAS / "mascarar.txt").write_text(mascara(), encoding="utf-8", newline="\n")
    print("ok mascarar")
