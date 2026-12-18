# Reconhecimento do bloco 4 (16/12/2026)

- Spark 4.3.0 (imagem spark:4.3.0-scala2.13-java21-python3-ubuntu) roda `spark-submit` e lê do Kafka 4.4.0 com Structured Streaming
- A imagem traz Python 3.10.12, embora a documentação do 4.3 peça 3.11+: funcionou, mas fica como ressalva
- OpenTofu 1.13.0 com hashicorp/google 8.12.0: `plan` contra o BigQuery pessoal prevê 1 recurso (nada foi criado)
- kind 0.33.0 com kindest/node:v1.37.0 sobe e apaga um cluster
