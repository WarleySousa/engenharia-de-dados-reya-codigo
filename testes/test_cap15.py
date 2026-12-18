import tempfile
import unittest
from decimal import Decimal
from pathlib import Path


class GraficosDoCapitulo15(unittest.TestCase):
    def test_usa_os_numeros_do_capitulo_5(self):
        from codigo.cap15.graficos import vendas_por_mes
        meses = vendas_por_mes()
        self.assertEqual(len(meses), 6)
        self.assertEqual(sum(v for _, v in meses), Decimal("4513155.41"))

    def test_com_eixo_no_zero_a_altura_e_proporcional_ao_valor(self):
        from codigo.cap15.graficos import alturas
        jan, fev = alturas([Decimal("798484.92"), Decimal("678730.91")], base=0, altura=1000)
        self.assertAlmostEqual(jan / fev, 798484.92 / 678730.91, places=2)

    def test_eixo_cortado_exagera_a_diferenca(self):
        from codigo.cap15.graficos import alturas
        jan, fev = alturas([Decimal("798484.92"), Decimal("678730.91")], base=650000, altura=1000)
        self.assertGreater(jan / fev, 4)

    def test_por_dia_o_melhor_mes_muda(self):
        from codigo.cap15.graficos import media_por_dia, vendas_por_mes
        meses = vendas_por_mes()
        self.assertEqual(max(meses, key=lambda m: m[1])[0], "jan")
        self.assertEqual(max(media_por_dia(meses), key=lambda m: m[1])[0], "jun")

    def test_gera_as_tres_figuras(self):
        from codigo.cap15.graficos import gerar_figuras
        with tempfile.TemporaryDirectory() as tmp:
            nomes = gerar_figuras(Path(tmp))
            self.assertEqual(nomes, ["eixo_cortado.png", "eixo_zero.png", "media_diaria.png"])
            for nome in nomes:
                self.assertGreater((Path(tmp) / nome).stat().st_size, 5000)


if __name__ == "__main__":
    unittest.main()
