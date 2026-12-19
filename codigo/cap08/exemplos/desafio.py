from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

from codigo.cap08.coletar_api import coletar_api
from codigo.cap08.servidor import Servidor

produto = pd.read_csv("dados/produtos.csv", dtype=str).iloc[0]

with Servidor([]) as servidor:
    venda = Decimal(str(coletar_api(f"{servidor.url}/api/ptax")[0]["cotacaoVenda"]))

em_dolar = (Decimal(produto["preco"]) / venda).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
print(f"{produto['nome']}: R$ {produto['preco']} equivale a US$ {em_dolar} "
      f"(cotação de venda {venda})")
