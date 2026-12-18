"""Evite: "anonimizar" o e-mail com um hash simples. Quem tem uma lista de e-mails desfaz."""
import hashlib
import tempfile
from pathlib import Path


def _hash(valor):
    return hashlib.sha256(valor.encode("utf-8")).hexdigest()


def reidentificar(emails: list) -> tuple:
    """Recebe os e-mails de quem ataca e devolve (quantos reconheceu, quantos havia)."""
    publicados = [_hash(e) for e in emails]                  # o que a loja "anonimizado" publicou
    tabela = {_hash(e): e for e in emails}                   # o atacante calcula o mesmo hash
    return sum(h in tabela for h in publicados), len(publicados)


if __name__ == "__main__":
    from codigo.comum.gerar_dados import gerar
    import csv

    with tempfile.TemporaryDirectory() as tmp:
        gerar(Path(tmp))
        with open(Path(tmp) / "clientes.csv", encoding="utf-8", newline="") as arquivo:
            lista = [c["email"] for c in csv.DictReader(arquivo)]
    achados, total = reidentificar(lista)
    print(f"reidentificados {achados} de {total}")
