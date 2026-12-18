from decimal import Decimal

import pandas as pd

from codigo.cap08.coletar_site import coletar_site
from codigo.cap08.servidor import Servidor

produtos = pd.read_csv("dados/produtos.csv", dtype=str)
nossos = produtos.assign(preco=produtos["preco"].astype(float))

with Servidor([(l.nome, Decimal(l.preco)) for l in produtos.itertuples()]) as servidor:
    itens = coletar_site(f"{servidor.url}/concorrente/")

concorrente = pd.DataFrame(itens)
print("produtos coletados:", len(concorrente))
print("sem preço:", int(concorrente["preco"].isna().sum()))
print(concorrente.head(3).to_string(index=False))

junto = nossos.merge(concorrente.dropna(), on="nome", suffixes=("_nosso", "_concorrente"))
junto["preco_concorrente"] = junto["preco_concorrente"].astype(float)
print("produtos comparados:", len(junto))
print("concorrente mais barato em:", int((junto["preco_concorrente"] < junto["preco_nosso"]).sum()))
