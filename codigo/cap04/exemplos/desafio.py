import pandas as pd

vendas = pd.read_csv("dados/vendas_limpas.csv", dtype=str)

# cada pedido aparece uma vez por item: conte pedidos diferentes
print(vendas.groupby("status")["id_pedido"].nunique().to_string())
