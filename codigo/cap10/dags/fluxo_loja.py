"""Fluxo diário da Loja Aurora: coletar, carregar a staging, transformar e conferir."""
import os
from datetime import timedelta
from pathlib import Path

import pendulum
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.sdk import dag, task
from airflow.sdk.exceptions import AirflowFailException

DADOS = Path("/dados")                 # arquivos gerados pelos capítulos 4 e 9
SQL = Path("/opt/airflow/sql")
ESTRUTURA = Path("/opt/airflow/estrutura")
CONTAGEM = Path("/tmp/falhas_simuladas")
TOTAL_ESPERADO = "4513155.41"


def banco():
    return PostgresHook(postgres_conn_id="loja_pg")


@dag(
    dag_id="fluxo_loja",
    schedule="0 6 * * *",                      # todo dia, às 6h
    start_date=pendulum.datetime(2026, 12, 1, tz="America/Sao_Paulo"),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(seconds=1)},
    tags=["loja_aurora"],
)
def fluxo_loja():
    @task
    def coletar() -> int:
        """Confere que os arquivos do dia chegaram e conta as linhas."""
        arquivos = [DADOS / "vendas_sujas.csv", DADOS / "vendas_novas.csv"]
        faltando = [a.name for a in arquivos if not a.exists()]
        if faltando:
            raise AirflowFailException(f"arquivos que não chegaram: {faltando}")
        return sum(len(a.read_text(encoding="utf-8").splitlines()) - 1 for a in arquivos)

    @task
    def carregar_stg(linhas_esperadas: int) -> int:
        """Esvazia e recarrega a staging dentro de uma só transação."""
        simuladas = int(os.environ.get("FALHAS_SIMULADAS", "0"))
        feitas = int(CONTAGEM.read_text()) if CONTAGEM.exists() else 0
        if feitas < simuladas:
            CONTAGEM.write_text(str(feitas + 1))
            raise ConnectionError(f"falha simulada de rede ({feitas + 1} de {simuladas})")
        copia = "COPY stg.vendas FROM STDIN WITH (FORMAT csv, HEADER true)"
        with banco().get_conn() as conexao, conexao.cursor() as cursor:
            cursor.execute((ESTRUTURA / "estrutura_stg.sql").read_text(encoding="utf-8"))
            for arquivo in ("vendas_sujas.csv", "vendas_novas.csv"):
                with cursor.copy(copia) as destino:
                    destino.write((DADOS / arquivo).read_bytes())
            cursor.execute("SELECT COUNT(*) FROM stg.vendas")
            carregadas = cursor.fetchone()[0]
        if carregadas != linhas_esperadas:
            raise AirflowFailException(
                f"esperava {linhas_esperadas} linhas e carreguei {carregadas}")
        return carregadas

    @task
    def transformar_dw(carregadas: int) -> None:
        """Transforma na staging e carrega o warehouse; as linhas ruins vão para a quarentena."""
        banco().run((SQL / "02_dw.sql").read_text(encoding="utf-8"), autocommit=True)

    @task
    def conferir() -> str:
        """Confere o total com o do sistema. Se não bate, repetir não resolve: o fluxo para."""
        total = banco().get_first("SELECT SUM(valor) FROM dw.vendas WHERE status = 'pago'")[0]
        if str(total) != TOTAL_ESPERADO:
            raise AirflowFailException(f"total {total} difere do esperado {TOTAL_ESPERADO}")
        return str(total)

    transformar_dw(carregar_stg(coletar())) >> conferir()


fluxo_loja()
