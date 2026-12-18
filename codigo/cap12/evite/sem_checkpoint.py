"""Evite: ponto de controle em uma pasta temporária, que se perde a cada execução."""
import uuid

from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("evite_sem_controle").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
ESQUEMA = "id_pedido long, id_cliente int, data_hora timestamp, valor int"
pedidos = (spark.readStream.format("kafka").option("kafka.bootstrap.servers", "kafka:9092")
           .option("subscribe", "pedidos").option("startingOffsets", "earliest").load()
           .select(F.from_json(F.col("value").cast("string"), ESQUEMA).alias("p")).select("p.*"))
pasta_nova = f"/tmp/controle_{uuid.uuid4()}"              # o erro está aqui


def acrescentar(lote, _numero):
    lote.write.mode("append").parquet("/saida/sem_controle")


(pedidos.where(F.col("valor") > 5000).writeStream.foreachBatch(acrescentar)
 .option("checkpointLocation", pasta_nova).trigger(availableNow=True).start().awaitTermination())
print("ALERTAS_GRAVADOS", spark.read.parquet("/saida/sem_controle").count())
spark.stop()
