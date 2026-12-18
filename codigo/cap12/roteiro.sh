#!/usr/bin/env bash
# Sobe o Kafka, envia os pedidos, roda os alertas e desmonta tudo. No Ubuntu: bash codigo/cap12/roteiro.sh
cd "$(dirname "$0")"
SPARK=spark:4.3.0-scala2.13-java21-python3-ubuntu
PACOTE=org.apache.spark:spark-sql-kafka-0-10_2.13:4.3.0
C="docker compose -p loja_rt"

rm -rf saida; mkdir -p saida ivy
$C up -d --wait >/dev/null 2>&1
$C exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 \
  --create --topic pedidos --partitions 3 >/dev/null

enviar() {                       # gera o lote e entrega ao produtor do Kafka
  (cd ../.. && python3 -m codigo.cap12.produtor "$1") |
    $C exec -T kafka /opt/kafka/bin/kafka-console-producer.sh \
      --bootstrap-server kafka:9092 --topic pedidos
}
spark() {                        # roda um programa do capítulo no contêiner do Spark
  docker run --rm --network loja_rt_default \
    --user "$(id -u):$(id -g)" -e HOME=/tmp -v /etc/passwd:/etc/passwd:ro \
    -v "$PWD:/app:ro" -v "$PWD/saida:/saida" -v "$PWD/ivy:/tmp/ivy" \
    $SPARK /opt/spark/bin/spark-submit --master 'local[2]' \
    --conf spark.jars.ivy=/tmp/ivy --packages $PACOTE "/app/$1" 2>&1
}

enviar 1; echo "### primeiro";       spark alerta.py
echo "### reinicio";                 spark alerta.py
enviar 2; echo "### atrasados";      spark alerta.py
echo "### primeira_vez";             spark evite/sem_checkpoint.py
echo "### sem_checkpoint";           spark evite/sem_checkpoint.py
$C down -v >/dev/null 2>&1
