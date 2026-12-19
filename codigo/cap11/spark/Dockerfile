# Imagem de estudo: Spark 4.3.0 com Python 3.12 (o Spark 4.3 pede Python 3.11 ou mais novo).
FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends openjdk-21-jre-headless procps \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pyspark==4.3.0
