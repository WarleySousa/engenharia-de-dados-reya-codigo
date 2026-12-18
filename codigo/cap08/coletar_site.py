"""Coleta de uma página HTML, respeitando o robots.txt.

Uso (na pasta Livro):  python -m codigo.cap08.coletar_site
"""
from decimal import Decimal
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from codigo.cap08.coletar_api import ColetaFalhou

AGENTE = "LivroDataReya"


def pode_coletar(url: str) -> bool:
    """Pergunta ao robots.txt do site se o nosso robô pode abrir esta página."""
    robots = RobotFileParser(urljoin(url, "/robots.txt"))
    robots.read()
    return robots.can_fetch(AGENTE, url)


def parse_preco(texto: str):
    """'R$ 1.234,56' vira Decimal('1234.56'). Sem número, devolve None."""
    limpo = texto.replace("R$", "").strip().replace(".", "").replace(",", ".")
    try:
        return Decimal(limpo)
    except ArithmeticError:
        return None


def coletar_site(url: str) -> list:
    if not pode_coletar(url):
        raise ColetaFalhou("o robots.txt do site não permite coletar esta página")
    resposta = requests.get(url, timeout=10, headers={"User-Agent": AGENTE})
    resposta.raise_for_status()
    pagina = BeautifulSoup(resposta.text, "html.parser")
    itens = []
    for produto in pagina.select("article.produto"):
        nome, preco = produto.select_one("h2"), produto.select_one(".preco")
        if nome is None:
            continue                               # estrutura inesperada: pula sem derrubar
        itens.append({"nome": nome.get_text(strip=True),
                      "preco": parse_preco(preco.get_text()) if preco is not None else None})
    return itens


if __name__ == "__main__":
    from codigo.cap08.servidor import Servidor

    with Servidor([("Exemplo", Decimal("10.00"))]) as servidor:
        print(coletar_site(f"{servidor.url}/concorrente/"))
