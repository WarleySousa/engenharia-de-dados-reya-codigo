import pandas as pd

vendas = pd.read_csv("dados/vendas_sujas.csv").drop_duplicates()
print("vendas antes: ", len(vendas))
print("vendas depois:", len(vendas.dropna()))
