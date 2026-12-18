"""Evite: trazer a base inteira para o driver. Funciona com pouco dado e quebra quando cresce."""
import sys

from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("evite_collect").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
itens = spark.read.csv(f"{sys.argv[1]}/itens_pedido.csv", header=True)
try:
    linhas = itens.collect()          # tudo para a memória de um só processo
    print("LINHAS_NO_DRIVER", len(linhas))
except Exception as erro:
    mensagem = str(erro)
    inicio = mensagem.find("Total size of serialized results")
    print("ERRO:", mensagem[inicio:].split("\n")[0])
spark.stop()
