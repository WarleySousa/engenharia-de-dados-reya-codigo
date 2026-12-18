"""Exige o PostgreSQL local (variáveis PG*)."""
import unittest

from codigo.cap02.rodar import ha_banco
from decimal import Decimal

from codigo.cap05.rodar import RAIZ, consultar, rodar
from codigo.cap09.invalidas import plantar
from codigo.cap04.sujar import sujar
from codigo.comum.gerar_dados import gerar

ETL = RAIZ / "codigo" / "cap09" / "etl"
TOTAL_PAGO = Decimal("4513155.41")


def valor(sql):
    return consultar(sql).strip()


def executar_etl():
    dados = RAIZ / "dados"
    gerar(dados)
    sujar(dados, dados / "vendas_sujas.csv")
    plantar(dados / "vendas_novas.csv")
    for script in ("01_stg.sql", "02_dw.sql"):
        rodar(ETL / script)


@unittest.skipUnless(ha_banco(), "PostgreSQL local não disponível")
class EtlComStagingEDw(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        executar_etl()

    def test_o_total_pago_e_o_de_sempre(self):
        total = valor("select sum(valor) from dw.vendas where status = 'pago'")
        self.assertEqual(Decimal(total), TOTAL_PAGO)

    def test_as_linhas_repetidas_ficam_so_na_staging(self):
        self.assertEqual(valor("select count(*) from stg.vendas"), "5047")
        self.assertEqual(valor("select count(*) from dw.vendas"), "4997")

    def test_as_dez_linhas_invalidas_vao_para_a_quarentena_com_motivo(self):
        self.assertEqual(valor("select count(*) from dw.quarentena"), "10")
        motivos = valor("select string_agg(motivo || ':' || n, ',' order by motivo) from "
                        "(select motivo, count(*) n from dw.quarentena group by 1) x")
        self.assertEqual(motivos, "cliente ausente:5,preço inválido:2,quantidade não positiva:3")

    def test_o_dw_tem_tipos_e_padroes_corretos(self):
        self.assertEqual(valor("select data_type from information_schema.columns where table_schema = 'dw' "
                               "and table_name = 'vendas' and column_name = 'preco_unitario'"), "numeric")
        self.assertEqual(valor("select count(*) from dw.vendas where cliente_email <> lower(trim(cliente_email))"), "0")
        self.assertEqual(valor("select count(*) from dw.vendas where cidade = ''"), "0")

    def test_rodar_de_novo_nao_duplica(self):
        for script in ("01_stg.sql", "02_dw.sql"):
            rodar(ETL / script)
        self.assertEqual(valor("select count(*) from dw.vendas"), "4997")
        self.assertEqual(valor("select count(*) from dw.quarentena"), "10")

    def test_vendas_por_mes_batem_com_o_capitulo_5(self):
        pg = (RAIZ / "codigo/cap05/saidas/07_cte.txt").read_text(encoding="utf-8")
        import re
        esperado = [Decimal(v) for v in re.findall(r"\| +(\d+\.\d+)", pg)]
        mensal = valor("select string_agg(total::text, ',' order by mes) from dw.vendas_mensais")
        self.assertEqual([Decimal(v) for v in mensal.split(",")], esperado)


if __name__ == "__main__":
    unittest.main()
