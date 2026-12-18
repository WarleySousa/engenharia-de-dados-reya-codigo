"""Troca nomes, e-mails e identificadores por valores fictícios antes de mostrar dados a uma IA.

Uso (na pasta Livro):  python -m codigo.cap02.mascarar
Atenção: isto é pseudonimização, não anonimização. Outras colunas, em conjunto,
ainda podem identificar alguém. Quando houver dúvida, não envie.
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def mascarar(origem: Path, destino: Path, linhas: int = 20) -> dict:
    with open(origem, encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        campos = leitor.fieldnames
        amostra = [linha for _, linha in zip(range(linhas), leitor)]

    for numero, linha in enumerate(amostra, start=1):
        linha["id_cliente"] = str(numero)
        linha["nome"] = f"Pessoa {numero}"
        linha["email"] = f"pessoa{numero}@example.com"

    with open(destino, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, campos, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(amostra)
    return {"linhas": len(amostra), "nomes_trocados": len(amostra), "emails_trocados": len(amostra)}


if __name__ == "__main__":
    from codigo.comum.gerar_dados import gerar

    dados = RAIZ / "dados"
    gerar(dados)
    print(mascarar(dados / "clientes.csv", dados / "clientes_amostra.csv", linhas=5))
    print(Path(dados / "clientes_amostra.csv").read_text(encoding="utf-8"))
