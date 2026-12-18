# Prova do sandbox do BigQuery (15/12/2026, não entra no livro)

Projeto pessoal, faturamento desligado, região US.

| Teste | Resultado |
|---|---|
| `CREATE OR REPLACE TABLE ... AS SELECT` | funciona (2000 linhas copiadas) |
| `bq load` de um arquivo Parquet (pandas + pyarrow) | funciona; inteiros viram INTEGER, textos viram STRING |
| `bq query --dry_run` | informa bytes sem custo: `SELECT *` em itens_pedido = 199880; uma coluna = 39976 |
| `INSERT` | recusado: "DML queries are not allowed in the free tier" |

As tabelas de teste foram apagadas.
