import pandas as pd

vendas = pd.read_csv("dados/vendas_sujas.csv", dtype=str, keep_default_na=False)

print("linhas e colunas:", vendas.shape)
print(vendas[["id_pedido", "data_pedido", "preco_unitario"]].head(3).to_string(index=False))
