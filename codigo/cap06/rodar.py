"""Executa o modelo dimensional e os exemplos do capítulo 6 no PostgreSQL e grava as saídas.

Uso (na pasta Livro):  python -m codigo.cap06.rodar
Conexão: variáveis PGHOST, PGPORT, PGUSER, PGDATABASE; PSQL aponta o executável.
"""
from pathlib import Path

from codigo.cap05.rodar import RAIZ, rodar
from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
PG = CAP / "postgres"
SAIDAS = CAP / "saidas"


def preparar():
    gerar(RAIZ / "dados")
    rodar(RAIZ / "codigo/cap05/postgres/01_criar.sql")
    rodar(RAIZ / "codigo/cap05/postgres/02_carregar.sql")
    rodar(PG / "01_dimensoes.sql")
    rodar(PG / "02_fato.sql")


def etapas():
    """(nome, script) na ordem em que o leitor os executa. Roda preparar() antes."""
    yield "tabela_unica", CAP / "exemplos/tabela_unica.sql"
    yield "estrela", CAP / "exemplos/estrela.sql"
    yield "cliente_antes", CAP / "exemplos/cliente.sql"
    yield "sem_grao", CAP / "evite/sem_grao.sql"
    yield None, PG / "03_historico.sql"
    yield None, PG / "02_fato.sql"
    yield "cliente_depois", CAP / "exemplos/cliente.sql"
    yield "vendas_cliente", CAP / "exemplos/vendas_cliente.sql"
    yield "fan_out", CAP / "evite/fan_out.sql"
    yield "desafio", CAP / "exemplos/desafio.sql"


def executar():
    preparar()
    saidas = {}
    for nome, script in etapas():
        saida = rodar(script)
        if nome:
            saidas[nome] = saida
    return saidas


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    preparar()
    for nome, script in etapas():
        saida = rodar(script)
        if nome:
            (SAIDAS / f"{nome}.txt").write_text(saida, encoding="utf-8", newline="\n")
            print("ok", nome)
