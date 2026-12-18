"""Executa os scripts do capítulo 5 no PostgreSQL e grava as saídas.

Uso (na pasta Livro):  python -m codigo.cap05.rodar
Conexão: variáveis PGHOST, PGPORT, PGUSER e PGDATABASE. PSQL aponta o executável.
"""
import os
import shutil
import subprocess
from pathlib import Path

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"


def _psql(argumentos):
    psql = os.environ.get("PSQL") or shutil.which("psql")
    if not psql:
        raise RuntimeError("psql não encontrado: instale o PostgreSQL ou defina PSQL")
    ambiente = {**os.environ, "PGCLIENTENCODING": "UTF8"}
    feito = subprocess.run([psql, "-X", "-q", "-v", "ON_ERROR_STOP=1", *argumentos],
                           cwd=RAIZ, env=ambiente, capture_output=True)
    saida = feito.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    if feito.returncode != 0:
        raise RuntimeError(feito.stderr.decode("utf-8", "replace"))
    return saida


def rodar(script: Path) -> str:
    return _psql(["-f", str(script)]).rstrip() + "\n"


def consultar(sql: str) -> str:
    return _psql(["-At", "-c", sql])


def scripts_com_saida():
    return sorted((CAP / "postgres" / "consultas").glob("*.sql")) + sorted((CAP / "evite").glob("*.sql")) \
        + [CAP / "postgres" / "04_alterar.sql"]


if __name__ == "__main__":
    from codigo.comum.gerar_dados import gerar

    gerar(RAIZ / "dados")
    rodar(CAP / "postgres" / "01_criar.sql")
    rodar(CAP / "postgres" / "02_carregar.sql")
    SAIDAS.mkdir(exist_ok=True)
    for script in scripts_com_saida():
        (SAIDAS / f"{script.stem}.txt").write_text(rodar(script), encoding="utf-8", newline="\n")
        print("ok", script.stem)
