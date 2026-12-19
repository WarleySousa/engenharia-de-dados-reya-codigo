"""Lê os pedidos do Kafka e grava os suspeitos. Roda no contêiner do Spark.

Regra 1: valor acima de 5.000. Regra 2: três ou mais pedidos do mesmo cliente em 10 minutos.
"""
from pyspark.sql import SparkSession, functions as F

spark = (SparkSession.builder.appName("alerta_pedidos")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

ESQUEMA = "id_pedido long, id_cliente int, data_hora timestamp, valor int"
pedidos = (spark.readStream.format("kafka")
           .option("kafka.bootstrap.servers", "kafka:9092")
           .option("subscribe", "pedidos")
           .option("startingOffsets", "earliest")          # só vale na primeira execução
           .load()
           .select(F.from_json(F.col("value").cast("string"), ESQUEMA).alias("p")).select("p.*"))


def gravar(dados, nome):
    # O ponto de controle guarda até onde já se leu: reiniciar não repete alerta
    consulta = (dados.writeStream.format("parquet").outputMode("append")
                .option("path", f"/saida/{nome}")
                .option("checkpointLocation", f"/saida/controle_{nome}")
                .trigger(availableNow=True).start())      # processa o que há e termina
    consulta.awaitTermination()
    return consulta


altos = gravar(pedidos.where(F.col("valor") > 5000), "altos")

rajadas = gravar(
    pedidos.withWatermark("data_hora", "10 minutes")       # atraso tolerado
    .groupBy(F.window("data_hora", "10 minutes"), "id_cliente")
    .count().where(F.col("count") >= 3)
    .select(F.col("window.start").alias("inicio"), "id_cliente", F.col("count").alias("pedidos")),
    "rajadas")

for linha in spark.read.parquet("/saida/altos").orderBy("id_pedido").collect():
    print(f"ALTO pedido {linha.id_pedido} cliente {linha.id_cliente} valor {linha.valor}")
for linha in spark.read.parquet("/saida/rajadas").orderBy("inicio").collect():
    print(f"RAJADA cliente {linha.id_cliente} a partir de {linha.inicio:%H:%M} "
          f"com {linha.pedidos} pedidos")
descartados = sum(op.numRowsDroppedByWatermark
                  for progresso in rajadas.recentProgress for op in progresso.stateOperators)
print("ALTOS", spark.read.parquet("/saida/altos").count())
print("RAJADAS", spark.read.parquet("/saida/rajadas").count())
print("DESCARTADOS_POR_ATRASO", descartados)
spark.stop()
