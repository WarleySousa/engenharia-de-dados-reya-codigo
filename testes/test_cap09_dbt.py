"""Exige o BigQuery (BQ_PROJETO) e o dbt-oss em ferramentas/venv_dbt."""
import os
import re
import unittest
from pathlib import Path

from codigo.cap05.rodar import RAIZ

DBT = RAIZ / "codigo" / "cap09" / "dbt"
PROJETO = os.environ.get("BQ_PROJETO")
TOTAL_PAGO = "4513155.41"


class ProjetoDbt(unittest.TestCase):
    def test_os_modelos_nao_alteram_dados(self):
        for modelo in list(DBT.glob("models/**/*.sql")) + list(DBT.glob("tests/*.sql")):
            sem_comentarios = re.sub(r"--.*", "", modelo.read_text(encoding="utf-8"))
            self.assertNotRegex(sem_comentarios, re.compile(r"\b(INSERT|UPDATE|DELETE|MERGE)\b", re.I), modelo.name)

    def test_o_perfil_nao_guarda_o_projeto_nem_chaves(self):
        perfil = (DBT / "profiles.yml").read_text(encoding="utf-8")
        self.assertIn("env_var('BQ_PROJETO')", perfil)
        self.assertNotIn("gen-lang-client", perfil)
        self.assertNotIn("keyfile", perfil)


@unittest.skipUnless(PROJETO, "defina BQ_PROJETO para testar no BigQuery")
class EltComDbt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap09.elt import construir
        cls.saida_1 = construir(PROJETO)
        cls.saida_2 = construir(PROJETO)          # repetir não pode mudar nada

    @classmethod
    def valor(cls, sql):
        from codigo.cap05.bigquery.carregar import consultar
        return consultar(PROJETO, sql)

    def test_o_dbt_passou_nos_modelos_e_nos_testes(self):
        self.assertEqual(self.saida_2["falhas"], 0, self.saida_2["texto"][-600:])
        self.assertGreaterEqual(self.saida_2["testes"], 8)

    def test_o_total_pago_e_o_de_sempre(self):
        total = self.valor("SELECT SUM(total) FROM gold.vendas_mensais")
        self.assertEqual(float(total), float(TOTAL_PAGO))

    def test_repetidas_e_invalidas_ficam_fora_da_silver(self):
        self.assertEqual(self.valor("SELECT COUNT(*) FROM silver.vendas"), "4997")
        self.assertEqual(self.valor("SELECT COUNT(*) FROM silver.quarentena"), "10")

    def test_os_meses_batem_com_o_etl_e_com_o_capitulo_5(self):
        pg = (RAIZ / "codigo/cap05/saidas/07_cte.txt").read_text(encoding="utf-8")
        esperado = [float(v) for v in re.findall(r"\| +(\d+\.\d+)", pg)]
        meses = self.valor("SELECT STRING_AGG(CAST(total AS STRING), ',' ORDER BY mes) FROM gold.vendas_mensais")
        self.assertEqual([float(v) for v in meses.split(",")], esperado)

    def test_a_saida_gravada_do_dbt_e_a_de_agora(self):
        from codigo.cap09.elt import resumo
        gravada = (RAIZ / "codigo/cap09/saidas/elt_dbt.txt").read_text(encoding="utf-8")
        self.assertEqual(resumo(self.saida_2["texto"]), gravada)

    def test_a_bronze_nao_foi_alterada(self):
        self.assertEqual(self.valor("SELECT COUNT(*) FROM bronze.vendas_sujas"), "5037")


if __name__ == "__main__":
    unittest.main()
