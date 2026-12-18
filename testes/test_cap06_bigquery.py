"""Os testes ao vivo só rodam com a variável BQ_PROJETO definida."""
import os
import re
import unittest
from pathlib import Path

from codigo.cap05.rodar import RAIZ

BQ = RAIZ / "codigo" / "cap06" / "bigquery"
PROJETO = os.environ.get("BQ_PROJETO")
TOTAL_PAGO = os.environ.get("TOTAL_ESPERADO", "4513155.41")


class ScriptsDaEstrela(unittest.TestCase):
    def test_a_estrela_nao_usa_comandos_de_alteracao(self):
        for nome in ("01_dimensoes.sql", "02_fato.sql", "estrela.sql"):
            sem_comentarios = re.sub(r"--.*", "", (BQ / nome).read_text(encoding="utf-8"))
            self.assertNotRegex(sem_comentarios, re.compile(r"\b(INSERT|UPDATE|DELETE|MERGE)\b", re.I), nome)

    def test_o_exemplo_recusado_e_mesmo_um_comando_de_alteracao(self):
        self.assertRegex((BQ / "atualizar_cliente.sql").read_text(encoding="utf-8"), r"\bUPDATE\b")


@unittest.skipUnless(PROJETO, "defina BQ_PROJETO para testar no BigQuery")
class EstrelaNoBigQuery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap06.bigquery.rodar import criar
        criar(PROJETO)
        criar(PROJETO)          # repetir não pode mudar nada

    def valor(self, sql):
        from codigo.cap05.bigquery.carregar import consultar
        return consultar(PROJETO, sql)

    def test_a_fato_tem_o_grao_de_item_de_pedido(self):
        self.assertEqual(self.valor("SELECT COUNT(*) FROM estrela.fato_itens"), "4997")
        self.assertEqual(self.valor("SELECT COUNT(*) FROM (SELECT id_pedido, sk_produto FROM estrela.fato_itens "
                                    "GROUP BY 1, 2 HAVING COUNT(*) > 1)"), "0")

    def test_a_soma_dos_pedidos_pagos_e_a_de_sempre(self):
        total = self.valor("SELECT SUM(valor) FROM estrela.fato_itens WHERE status_pedido = 'pago'")
        self.assertEqual(float(total), float(TOTAL_PAGO))

    def test_toda_chave_existe_nas_dimensoes(self):
        for dim, chave in (("dim_cliente", "sk_cliente"), ("dim_produto", "sk_produto"), ("dim_data", "sk_data")):
            orfas = self.valor(f"SELECT COUNT(*) FROM estrela.fato_itens f LEFT JOIN estrela.{dim} d USING ({chave}) "
                               f"WHERE d.{chave} IS NULL")
            self.assertEqual(orfas, "0", dim)

    def test_as_saidas_gravadas_batem_com_o_postgresql(self):
        pg = (RAIZ / "codigo/cap06/saidas/estrela.txt").read_text(encoding="utf-8")
        bq = (RAIZ / "codigo/cap06/saidas/estrela_bq.txt").read_text(encoding="utf-8")
        numeros = lambda t: re.findall(r"\d+\.\d+", t)
        self.assertEqual(numeros(bq), numeros(pg))

    def test_a_alteracao_e_recusada_no_sandbox(self):
        from codigo.cap06.bigquery.rodar import recusa
        self.assertIn("DML queries are not allowed in the free tier", recusa(PROJETO))


if __name__ == "__main__":
    unittest.main()
