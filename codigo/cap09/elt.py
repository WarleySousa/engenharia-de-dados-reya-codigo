"""ELT: carrega a bronze e deixa o dbt construir a silver e a gold, com os testes.

Uso (na pasta Livro):  python -m codigo.cap09.elt --projeto SEU_PROJETO
"""
import argparse
import os
import re
import subprocess
from pathlib import Path

from codigo.cap05.bigquery.carregar import RAIZ
from codigo.cap09.carregar_bronze import carregar_bronze

DBT = Path(__file__).resolve().parent / "dbt"
EXECUTAVEL = RAIZ / "ferramentas" / "venv_dbt" / "Scripts" / "dbt.exe"


def executar_dbt(projeto, *argumentos):
    comando = [os.environ.get("DBT") or str(EXECUTAVEL), *argumentos, "--profiles-dir", str(DBT),
               "--project-dir", str(DBT)]
    feito = subprocess.run(comando, cwd=DBT, capture_output=True, env={**os.environ, "BQ_PROJETO": projeto})
    return feito.returncode, (feito.stdout + feito.stderr).decode("utf-8", "replace")


def resumo(texto):
    """A saída do dbt sem tempos nem ordem de execução (que muda a cada vez), para poder ser gravada."""
    linhas = []
    for linha in texto.replace("\r\n", "\n").splitlines():
        if re.match(r"\s*(Succeeded|Passed|Failed|Warning)", linha):
            linhas.append(re.sub(r"\s*\[\d+ of \d+.*$", "", linha).rstrip())
    return "\n".join(sorted(linhas, key=lambda l: (not l.strip().startswith("Succeeded"), l.strip()))) + "\n"


def construir(projeto):
    """Carrega a bronze, roda 'dbt build' e devolve o texto, as falhas e quantos testes passaram."""
    carregar_bronze(projeto)
    codigo, texto = executar_dbt(projeto, "build")
    testes = len(re.findall(r"Passed test", texto))
    return {"codigo": codigo, "texto": texto, "falhas": 0 if codigo == 0 else 1, "testes": testes}


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    resultado = construir(opcoes.parse_args().projeto)
    print(resultado["texto"])
