"""Mede o mesmo cálculo no PostgreSQL e no Spark, ambos em contêiner, na base original e na ampliada.

Uso (na pasta Livro, no Windows):  python -m codigo.cap11.medir
Os tempos mudam de computador para computador; o que se compara é a ordem de grandeza.
"""
import re
import sys

from codigo.cap10.rodar import _wsl
from codigo.cap11.gerar_grande import ampliar
from codigo.cap11.rodar import RAIZ, SAIDAS, spark
from codigo.comum.gerar_dados import gerar

SQL = """
\\timing on
CREATE TABLE pedidos (id_pedido bigint, id_cliente int, data_pedido timestamp, status text);
CREATE TABLE itens_pedido (id_pedido bigint, id_produto int, quantidade int, preco_unitario numeric(10,2));
\\copy pedidos FROM '/dados/pedidos.csv' WITH (FORMAT csv, HEADER true)
\\copy itens_pedido FROM '/dados/itens_pedido.csv' WITH (FORMAT csv, HEADER true)
ANALYZE;
SELECT date_trunc('month', p.data_pedido)::date AS mes, SUM(i.quantidade * i.preco_unitario)
FROM pedidos p JOIN itens_pedido i USING (id_pedido) WHERE p.status = 'pago' GROUP BY 1 ORDER BY 1;
"""


def postgres(pasta):
    """Devolve (segundos de carga e consulta, segundos só da consulta)."""
    (RAIZ / "codigo/cap11/saida").mkdir(exist_ok=True)
    (RAIZ / "codigo/cap11/saida/medir.sql").write_text(SQL, encoding="utf-8", newline="\n")
    log = _wsl(
        f"docker run -d --name medir_pg -e POSTGRES_HOST_AUTH_METHOD=trust -v \"$PWD/dados{pasta}:/dados:ro\" "
        f"-v \"$PWD/codigo/cap11/saida:/sql:ro\" postgres:19 >/dev/null; "
        f"for i in $(seq 1 60); do docker exec medir_pg pg_isready -h 127.0.0.1 -q && break; sleep 1; done; "
        f"docker exec medir_pg psql -U postgres -q -f /sql/medir.sql; docker rm -f medir_pg >/dev/null")
    tempos = [float(t) / 1000 for t in re.findall(r"Time: ([\d.]+) ms", log)]
    return sum(tempos), tempos[-1]


def spark_segundos(base):
    """Tempo total do spark-submit, incluindo a subida do Spark, como o leitor o sentiria."""
    import time
    inicio = time.time()
    texto = spark("historico.py", base)
    assert "TOTAL" in texto, texto
    return time.time() - inicio


if __name__ == "__main__":
    gerar(RAIZ / "dados")
    ampliar(RAIZ / "dados", RAIZ / "dados" / "grande", 400)
    linhas = ["segundos          itens    PostgreSQL: consulta   carga + consulta   Spark: total"]
    for nome, pasta, base, itens in (("original", "", "", 4997), ("400 vezes", "/grande", "grande", 4997 * 400)):
        tudo, consulta = postgres(pasta)
        linhas.append(f"{nome:<10}" + f"{itens:>13,}".replace(",", ".") +
                      f"{consulta:>24.3f}{tudo:>19.2f}{spark_segundos(base):>15.1f}")
    texto = "\n".join(linhas) + "\n"
    SAIDAS.mkdir(exist_ok=True)
    (SAIDAS / "medicao.txt").write_text(texto, encoding="utf-8", newline="\n")
    sys.stdout.write(texto)
