"""Os testes ao vivo só rodam com a variável BQ_PROJETO definida."""
import os
import re
import unittest
from pathlib import Path

CAP = Path(__file__).resolve().parents[1] / "codigo" / "cap05"
PROJETO = os.environ.get("BQ_PROJETO")


class ScriptsDoSandbox(unittest.TestCase):
    def test_consultas_nao_usam_dml(self):
        arquivos = sorted((CAP / "bigquery" / "consultas").glob("*.sql"))
        self.assertEqual(len(arquivos), 3)
        for arquivo in arquivos:
            sem_comentarios = re.sub(r"--.*", "", arquivo.read_text(encoding="utf-8"))
            self.assertNotRegex(sem_comentarios, re.compile(r"\b(INSERT|UPDATE|DELETE|MERGE)\b", re.I))


@unittest.skipUnless(PROJETO, "defina BQ_PROJETO para testar no BigQuery")
class Cap05NoBigQuery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap05.bigquery.carregar import carregar
        cls.carregar = staticmethod(carregar)
        carregar(PROJETO)

    def test_recarregar_nao_duplica(self):
        from codigo.cap05.bigquery.carregar import consultar
        self.carregar(PROJETO)
        self.assertEqual(consultar(PROJETO, "SELECT COUNT(*) FROM loja.pedidos"), "2000")

    def test_total_pago_igual_ao_do_postgresql(self):
        from codigo.cap05.bigquery.carregar import consultar
        sql = ("SELECT SUM(i.quantidade * i.preco_unitario) FROM loja.itens_pedido AS i "
               "JOIN loja.pedidos AS pe ON pe.id_pedido = i.id_pedido WHERE pe.status = 'pago'")
        esperado = (CAP / "saidas" / "05_total_pago.txt").read_text(encoding="utf-8").split()[2]
        self.assertEqual(float(consultar(PROJETO, sql)), float(esperado))

    def test_saidas_batem_com_o_postgresql(self):
        def numeros(nome):
            texto = (CAP / "saidas" / f"{nome}.txt").read_text(encoding="utf-8")
            return [float(n) for n in re.findall(r"(?<![\w-])\d+(?:\.\d+)?(?![\w-])", texto.split("\n(")[0])]
        for bq, pg in [("bq_1_categoria", "04_join"), ("bq_2_mes", "07_cte"), ("bq_3_ranking", "08_janela")]:
            esperado = numeros(pg)
            if pg == "08_janela":
                esperado = esperado[1::2]  # descarta a coluna "posicao"
            self.assertEqual(numeros(bq), esperado, bq)

    def test_acentos_chegam_inteiros(self):
        texto = (CAP / "saidas" / "bq_1_categoria.txt").read_text(encoding="utf-8")
        self.assertIn("Escritório", texto)
        self.assertNotIn("�", texto)
