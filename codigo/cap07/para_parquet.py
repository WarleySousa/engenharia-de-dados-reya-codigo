"""Converte os CSV da loja em arquivos Parquet, como chegam: tudo texto, mais a hora da carga.

Uso (na pasta Livro):  python -m codigo.cap07.para_parquet
"""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
TABELAS = ("clientes", "produtos", "pedidos", "itens_pedido")


def para_parquet(origem: Path, destino: Path) -> dict:
    """Devolve quantas linhas cada arquivo tem."""
    destino.mkdir(parents=True, exist_ok=True)
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    resumo = {}
    for nome in TABELAS:
        # tudo como texto: a bronze guarda o dado como chegou; os tipos ficam para a silver
        dados = pd.read_csv(origem / f"{nome}.csv", dtype=str, keep_default_na=False)
        dados["carregado_em"] = agora
        dados.to_parquet(destino / f"{nome}.parquet", index=False)
        resumo[nome] = len(dados)
    return resumo


if __name__ == "__main__":
    print(para_parquet(RAIZ / "dados", RAIZ / "dados" / "parquet"))
