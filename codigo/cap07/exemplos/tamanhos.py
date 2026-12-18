import os

import pandas as pd
import pyarrow

for nome in ("clientes", "produtos", "pedidos", "itens_pedido"):
    csv = os.path.getsize(f"dados/{nome}.csv")
    parquet = os.path.getsize(f"dados/parquet/{nome}.parquet")
    print(f"{nome:<13} csv {csv:>7} bytes   parquet {parquet:>6} bytes")

print(f"pandas {pd.__version__}, pyarrow {pyarrow.__version__}")
