# Versões usadas (conferidas entre 14 e 18/12/2026)

| Ferramenta | Versão |
|---|---|
| Windows | 11 |
| WSL 2 com Ubuntu | 26.04 |
| Python | 3.14.0 (os testes rodaram nela; as versões de correção 3.14.x devem funcionar, mas não foram testadas) |
| PostgreSQL | 19.0 |
| Docker Engine e Compose | 29.10.2 e 5.8.1 |
| Google Cloud SDK | 575.0.0 (bq 2.1.33) |
| dbt-oss | 2.0.15 |
| Apache Airflow (imagem) | 3.4.1 |
| Apache Spark (imagem) | 4.3.0, instalado pelo pip numa imagem própria com Python 3.12 e Java 21 |
| Apache Kafka (imagem) | 4.4.0 |
| OpenTofu e provedor google | 1.13.0 e 8.12 |
| kind e Kubernetes | 0.33.0 e 1.37.0 |
| Power BI Desktop | 2.161 |

Bibliotecas Python: `requirements.txt`. O BigQuery foi executado no modo gratuito (sandbox), região US.
Versões mudam: confira a documentação oficial antes de atualizar.
