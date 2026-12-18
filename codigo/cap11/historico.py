"""Vendas pagas por mês, calculadas com o Spark. Roda dentro do contêiner do Spark.

Argumentos: pasta dos CSVs e pasta de saída.
"""
import sys

from pyspark.sql import SparkSession, functions as F

origem, destino = sys.argv[1], sys.argv[2]
spark = SparkSession.builder.appName("historico_loja").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# Declarar o esquema evita que o Spark leia o arquivo duas vezes só para adivinhar os tipos
PEDIDOS = "id_pedido long, id_cliente int, data_pedido timestamp, status string"
ITENS = "id_pedido long, id_produto int, quantidade int, preco_unitario decimal(10,2)"
pedidos = spark.read.csv(f"{origem}/pedidos.csv", header=True, schema=PEDIDOS)
itens = spark.read.csv(f"{origem}/itens_pedido.csv", header=True, schema=ITENS)

# Transformações: aqui o Spark só monta o plano, nada é calculado
vendas = (pedidos.where(F.col("status") == "pago")
          .join(itens, "id_pedido")
          .groupBy(F.trunc("data_pedido", "month").alias("mes"))
          .agg(F.sum(F.col("quantidade") * F.col("preco_unitario")).alias("total")))

# Ações: agora sim o trabalho é executado
vendas.coalesce(1).write.mode("overwrite").parquet(destino)
gravado = spark.read.parquet(destino).orderBy("mes")
for linha in gravado.collect():                    # são seis linhas: cabem no driver
    print(f"{linha.mes} | {linha.total}")
print("TOTAL", gravado.agg(F.sum("total")).first()[0])
print("LINHAS_GRAVADAS", gravado.count())
print("PARTICOES_DA_LEITURA", itens.rdd.getNumPartitions())
spark.stop()
