import numpy as np
import pandas as pd

vendas = pd.read_csv("dados/vendas_limpas.csv", dtype=str)
pagas = vendas[vendas["status"] == "pago"]

# dinheiro em centavos, com números inteiros: a soma fica exata
quantidade = pagas["quantidade"].to_numpy(dtype=np.int64)
centavos = pagas["preco_unitario"].str.replace(".", "").to_numpy(dtype=np.int64)
total = int((quantidade * centavos).sum())

print("total pago:", f"{total // 100}.{total % 100:02d}")
