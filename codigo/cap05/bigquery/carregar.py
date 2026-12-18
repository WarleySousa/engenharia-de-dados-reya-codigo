"""Carrega a Loja Aurora no BigQuery. Pode repetir: as tabelas são substituídas.

Uso (na pasta Livro):  python -m codigo.cap05.bigquery.carregar --projeto SEU_PROJETO
Antes: gcloud auth login
"""
import argparse
import csv
import io
import locale
import shutil
import subprocess

from codigo.cap05.rodar import RAIZ
from codigo.comum.gerar_dados import gerar

ESQUEMAS = {
    "clientes": "id_cliente:INT64,nome:STRING,email:STRING,cidade:STRING,uf:STRING,criado_em:DATE",
    "produtos": "id_produto:INT64,nome:STRING,categoria:STRING,preco:NUMERIC",
    "pedidos": "id_pedido:INT64,id_cliente:INT64,data_pedido:DATETIME,status:STRING",
    "itens_pedido": "id_pedido:INT64,id_produto:INT64,quantidade:INT64,preco_unitario:NUMERIC",
}


def _bq(projeto, *argumentos, entrada=None):
    bq = shutil.which("bq")
    if not bq:
        raise RuntimeError("bq não encontrado: instale o Google Cloud SDK")
    feito = subprocess.run([bq, f"--project_id={projeto}", *argumentos], cwd=RAIZ, capture_output=True,
                           input=entrada.encode("utf-8") if entrada else None)
    if feito.returncode != 0:
        raise RuntimeError(_texto(feito.stdout + feito.stderr))
    return _texto(feito.stdout)


def _texto(dados):
    """No Windows o bq pode escrever na codificação do sistema em vez de UTF-8."""
    try:
        texto = dados.decode("utf-8")
    except UnicodeDecodeError:
        texto = dados.decode(locale.getpreferredencoding(False))
    return texto.replace("\r\n", "\n")


def consultar(projeto, sql):
    """Devolve o primeiro valor da primeira linha."""
    saida = _bq(projeto, "query", "--use_legacy_sql=false", "--format=csv", sql)
    return list(csv.reader(io.StringIO(saida.strip())))[1][0]


def tabela(projeto, sql):
    """Executa a consulta, lida da entrada padrão, e devolve a tabela formatada."""
    saida = _bq(projeto, "--quiet", "query", "--use_legacy_sql=false", "--format=pretty", entrada=sql)
    return saida.strip() + "\n"


def carregar(projeto):
    gerar(RAIZ / "dados")
    _bq(projeto, "mk", "--force", "--dataset", "loja")
    for tabela, esquema in ESQUEMAS.items():
        _bq(projeto, "load", "--replace", "--source_format=CSV", "--skip_leading_rows=1",
            f"loja.{tabela}", f"dados/{tabela}.csv", esquema)
        print("carregada", tabela)


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--projeto", required=True)
    carregar(opcoes.parse_args().projeto)
