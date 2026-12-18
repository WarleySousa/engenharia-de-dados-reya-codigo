"""Os testes ao vivo usam o BigQuery: defina BQ_PROJETO."""
import os
import unittest
from decimal import Decimal

PROJETO = os.environ.get("BQ_PROJETO")


class ContaDoCusto(unittest.TestCase):
    def test_dentro_do_primeiro_tib_nao_ha_cobranca(self):
        from codigo.cap14.custo import custo_no_mes
        self.assertEqual(custo_no_mes(bytes_por_consulta=1024 ** 3, consultas=1000), Decimal("0.00"))

    def test_cobra_so_o_que_passa_de_um_tib(self):
        from codigo.cap14.custo import custo_no_mes
        self.assertEqual(custo_no_mes(bytes_por_consulta=1024 ** 4, consultas=3), Decimal("12.50"))

    def test_respeita_o_minimo_de_10_mb_por_consulta(self):
        from codigo.cap14.custo import custo_no_mes
        milhao = 1_000_000
        self.assertEqual(custo_no_mes(100, milhao), custo_no_mes(10 * 1024 ** 2, milhao))


@unittest.skipUnless(PROJETO, "defina BQ_PROJETO")
class PublicarNaNuvem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap14 import publicar
        cls.publicar = publicar
        publicar.publicar(PROJETO)
        cls.segunda = publicar.publicar(PROJETO)

    @classmethod
    def tearDownClass(cls):
        cls.publicar.apagar(PROJETO)

    def test_o_total_e_o_de_sempre_e_nao_duplica(self):
        self.assertEqual(self.segunda, {"meses": 6, "total": Decimal("4513155.41")})

    def test_pedir_uma_coluna_le_menos_que_pedir_todas(self):
        from codigo.cap14.custo import medir
        bytes_por_nome = medir(PROJETO)
        self.assertLess(bytes_por_nome["uma_coluna"], bytes_por_nome["todas"])


if __name__ == "__main__":
    unittest.main()
