import pandas as pd

texto = "03/04/2026"   # no Brasil: 3 de abril

print("adivinhando:  ", pd.to_datetime(texto).date())
print("dizendo o formato:", pd.to_datetime(texto, format="%d/%m/%Y").date())
