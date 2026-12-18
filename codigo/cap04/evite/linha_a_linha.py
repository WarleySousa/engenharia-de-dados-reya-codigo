import pandas as pd

vendas = pd.read_csv("dados/vendas_limpas.csv")

# Evite: percorrer linha por linha
total = 0
for _, linha in vendas.iterrows():
    total += linha["quantidade"]
print("linha a linha:", total)

# Prefira: operar na coluna inteira
print("na coluna:    ", vendas["quantidade"].sum())
