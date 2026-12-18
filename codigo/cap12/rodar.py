"""Sobe o Kafka, envia os pedidos, roda os alertas e desmonta tudo.

Uso (na pasta Livro, no Windows):  python -m codigo.cap12.rodar
"""
import re
from pathlib import Path

from codigo.cap10.rodar import _wsl

CAP = Path(__file__).resolve().parent
SAIDAS = CAP / "saidas"
def executar() -> dict:
    """Devolve, por etapa, só as linhas que os programas do capítulo imprimiram."""
    blocos, atual = {}, None
    for linha in _wsl("bash codigo/cap12/roteiro.sh", 1500).splitlines():
        marca = re.match(r"### (\w+)", linha)
        if marca:
            atual = marca.group(1)
            blocos[atual] = ""
        elif atual and linha.startswith(("ALTO", "RAJADA", "DESCARTADOS", "ALERTAS", "Traceback")):
            blocos[atual] += linha + "\n"
    return blocos


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, texto in executar().items():
        (SAIDAS / f"{nome}.txt").write_text(texto, encoding="utf-8", newline="\n")
        print(f"== {nome}\n{texto}")
