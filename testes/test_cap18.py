import tempfile
import unittest
from decimal import Decimal
from pathlib import Path


class ProjetoFinal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap18.projeto_final import executar
        cls.tmp = tempfile.TemporaryDirectory()
        cls.pasta = Path(cls.tmp.name) / "do_zero"
        cls.resultado = executar(cls.pasta)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_roda_do_zero_e_chega_ao_total(self):
        self.assertEqual(self.resultado["total"], Decimal("4513155.41"))
        self.assertEqual(self.resultado["alertas"], [])

    def test_os_meses_calculados_sao_os_do_capitulo_5(self):
        from codigo.cap15.graficos import vendas_por_mes
        self.assertEqual(self.resultado["meses"], vendas_por_mes())

    def test_entrega_relatorio_graficos_e_nada_de_dado_pessoal(self):
        relatorio = (self.pasta / "relatorio.md").read_text(encoding="utf-8")
        self.assertIn("4.513.155,41", relatorio)
        self.assertNotIn("@", relatorio)
        self.assertEqual(len(list(self.pasta.glob("figuras/*.png"))), 3)


if __name__ == "__main__":
    unittest.main()
