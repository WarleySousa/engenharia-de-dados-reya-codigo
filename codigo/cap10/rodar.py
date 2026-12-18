"""Executa o DAG do capítulo 10 em contêineres (Airflow e PostgreSQL) e resume o resultado.

Uso (na pasta Livro, no Windows):  python -m codigo.cap10.rodar
Precisa do Docker no WSL (capítulo 3) e das imagens apache/airflow:3.4.1 e postgres:19.
"""
import re
import subprocess
from pathlib import Path

from codigo.cap04.sujar import sujar
from codigo.cap09.invalidas import plantar
from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"
PROJETO = "loja_airflow_teste"


def preparar_dados():
    dados = RAIZ / "dados"
    gerar(dados)
    sujar(dados, dados / "vendas_sujas.csv")
    plantar(dados / "vendas_novas.csv")


def _wsl(comando, tempo=900):
    feito = subprocess.run(["wsl", "-d", "Ubuntu", "--cd", str(RAIZ), "--exec", "bash", "-c", comando],
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=tempo)
    return feito.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


def ha_docker():
    try:
        return "Server" in _wsl("docker version 2>&1", 60)
    except (subprocess.TimeoutExpired, OSError):
        return False


def executar(falhas=0, vezes=1):
    """Roda 'airflow dags test' (uma ou mais vezes no mesmo banco) e devolve o log e as linhas do warehouse."""
    preparar_dados()
    rodadas = "; ".join(
        "airflow dags test fluxo_loja 2026-12-15 2>&1 | grep -E 'DAG TEST\\] (starting|end)|Task failed|"
        "falha simulada|DagRun (Finished|failed)|DagRun Finished' ; echo ==FIM=="
        for _ in range(vezes))
    comando = f"""
cd codigo/cap10
export POSTGRES_PASSWORD=somente-para-teste FALHAS_SIMULADAS={falhas}
docker compose -p {PROJETO} run --rm airflow bash -c "airflow db migrate >/dev/null 2>&1; {rodadas}"
docker compose -p {PROJETO} exec -T banco psql -U postgres -d loja_aurora -At -c 'select count(*) from dw.vendas' 2>/dev/null
docker compose -p {PROJETO} down -v >/dev/null 2>&1
"""
    return _wsl(comando)


def resumo(log):
    """Resume o log do Airflow em uma linha por acontecimento."""
    linhas, atual, falhou, final = [], None, False, None
    for linha in log.splitlines():
        achou = re.search(r"starting task_id=(\w+)", linha)
        if achou:
            atual, falhou = achou.group(1), False
        elif "Task failed" in linha:
            falhou = True
        elif "ConnectionError:" in linha:
            linhas.append(f"{atual:<15}falhou: {linha.split('ConnectionError: ')[1].strip()}")
        elif re.search(r"end task task_id=", linha) and not falhou:
            linhas.append(f"{atual:<15}ok")
        elif re.search(r"end task task_id=", linha):
            falhou = False
        elif "DagRun Finished" in linha:
            final = "sucesso" if "state=success" in linha else "falhou"
        elif "DagRun failed" in linha:
            final = "falhou"
    if final:
        linhas.append(f"fluxo: {final}")
    return "\n".join(linhas) + "\n"


def roteiro():
    yield "dag_ok", {"falhas": 0}
    yield "dag_repete", {"falhas": 2}
    yield "dag_para", {"falhas": 5}


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, opcoes in roteiro():
        (SAIDAS / f"{nome}.txt").write_text(resumo(executar(**opcoes)), encoding="utf-8", newline="\n")
        print("ok", nome)
