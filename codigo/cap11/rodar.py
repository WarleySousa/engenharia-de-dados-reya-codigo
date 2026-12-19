"""Executa os programas do capítulo 11 no contêiner do Spark montado pelo livro (codigo/cap11/spark).

Uso (na pasta Livro, no Windows):  python -m codigo.cap11.rodar
Precisa do Docker no WSL e da imagem aurora-spark:4.3.0 (docker build -t aurora-spark:4.3.0 codigo/cap11/spark).
"""
from pathlib import Path

from codigo.cap10.rodar import _wsl
from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"
IMAGEM = "aurora-spark:4.3.0"


def spark(programa, base="", conf=()):
    """Roda um programa do capítulo com spark-submit e devolve o que ele imprimiu."""
    ajustes = " ".join(f"--conf {c}" for c in conf)
    dados = "/dados/grande" if base == "grande" else "/dados"
    log = _wsl(f"mkdir -p codigo/cap11/saida && docker run --rm --user \"$(id -u):$(id -g)\" -e HOME=/tmp -v /etc/passwd:/etc/passwd:ro "
               f"-v \"$PWD/codigo/cap11:/app:ro\" -v \"$PWD/codigo/cap11/saida:/saida\" "
               f"-v \"$PWD/dados:/dados:ro\" {IMAGEM} spark-submit --master 'local[4]' "
               f"{ajustes} /app/{programa} {dados} /saida/vendas_mensais{base} 2>&1")
    uteis = ("2026-", "TOTAL", "LINHAS_", "PARTICOES", "ERRO:", "Traceback")
    return "\n".join(l for l in log.splitlines() if l.startswith(uteis)) + "\n"


if __name__ == "__main__":
    from codigo.cap11.gerar_grande import ampliar

    SAIDAS.mkdir(exist_ok=True)
    gerar(RAIZ / "dados")
    (SAIDAS / "historico.txt").write_text(spark("historico.py"), encoding="utf-8", newline="\n")
    print("ok historico")
    ampliar(RAIZ / "dados", RAIZ / "dados" / "grande", 100)
    texto = spark("evite/collect.py", "grande", conf=["spark.driver.maxResultSize=5m"])
    (SAIDAS / "collect.txt").write_text(texto, encoding="utf-8", newline="\n")
    print("ok collect")
