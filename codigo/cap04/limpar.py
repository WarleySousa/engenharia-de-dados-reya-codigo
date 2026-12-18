"""Limpa o arquivo de vendas e conta cada correção.

Uso (na pasta Livro):  python -m codigo.cap04.limpar
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]


def limpar(origem: Path, destino: Path) -> dict:
    # tudo como texto: o pandas não adivinha tipos, nós decidimos
    vendas = pd.read_csv(origem, dtype=str, keep_default_na=False)
    contagem = {}

    antes = len(vendas)
    vendas = vendas.drop_duplicates()
    contagem["duplicadas"] = antes - len(vendas)

    brasileiras = vendas["data_pedido"].str.contains("/")
    contagem["datas_convertidas"] = int(brasileiras.sum())
    datas = pd.to_datetime(vendas["data_pedido"].where(~brasileiras), format="%Y-%m-%d %H:%M:%S")
    outras = pd.to_datetime(vendas["data_pedido"].where(brasileiras), format="%d/%m/%Y %H:%M:%S")
    vendas["data_pedido"] = datas.fillna(outras).dt.strftime("%Y-%m-%d %H:%M:%S")

    emails = vendas["cliente_email"].str.strip().str.lower()
    contagem["emails_ajustados"] = int((emails != vendas["cliente_email"]).sum())
    vendas["cliente_email"] = emails

    com_virgula = vendas["preco_unitario"].str.contains(",")
    contagem["precos_convertidos"] = int(com_virgula.sum())
    vendas["preco_unitario"] = vendas["preco_unitario"].str.replace(",", ".")

    vazias = vendas["cidade"] == ""
    contagem["cidades_preenchidas"] = int(vazias.sum())
    vendas.loc[vazias, "cidade"] = "não informada"

    vendas = vendas.sort_values(["id_pedido", "id_produto"], key=lambda c: c.astype(int))
    vendas.to_csv(destino, index=False, encoding="utf-8", lineterminator="\n")
    return contagem


if __name__ == "__main__":
    dados = RAIZ / "dados"
    for nome, quantidade in limpar(dados / "vendas_sujas.csv", dados / "vendas_limpas.csv").items():
        print(f"{nome}: {quantidade}")
