"""Exige o Docker no WSL com a imagem do Spark e a do PostgreSQL; sem isso os testes são pulados."""
import re
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from codigo.cap10.rodar import ha_docker
from codigo.comum.gerar_dados import gerar

REFERENCIA = Decimal("4513155.41")
RAIZ = Path(__file__).resolve().parents[1]


def meses(texto):
    return {m: Decimal(v) for m, v in re.findall(r"(2026-\d\d)-01[ |]+([\d.]+)", texto)}


class BaseAmpliada(unittest.TestCase):
    def test_copiar_a_base_multiplica_o_total_sem_repetir_pedido(self):
        import csv
        from codigo.cap11.gerar_grande import ampliar
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp) / "o", Path(tmp) / "d"
            gerar(origem)
            self.assertEqual(ampliar(origem, destino, 3), {"pedidos": 6000, "itens_pedido": 14991})
            with open(destino / "pedidos.csv", encoding="utf-8", newline="") as arquivo:
                ids = [l["id_pedido"] for l in csv.DictReader(arquivo)]
            self.assertEqual(len(ids), len(set(ids)))


@unittest.skipUnless(ha_docker(), "Docker no WSL não disponível")
class HistoricoComSpark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap11 import rodar
        cls.rodar = rodar
        gerar(RAIZ / "dados")
        cls.primeira = rodar.spark("historico.py")
        cls.segunda = rodar.spark("historico.py")

    def test_o_total_e_o_de_sempre(self):
        self.assertIn(f"TOTAL {REFERENCIA}", self.primeira)

    def test_os_meses_batem_com_o_capitulo_5(self):
        esperado = meses((RAIZ / "codigo/cap05/saidas/07_cte.txt").read_text(encoding="utf-8"))
        self.assertEqual(len(esperado), 6)
        self.assertEqual(meses(self.primeira), esperado)

    def test_rodar_duas_vezes_nao_duplica(self):
        self.assertIn("LINHAS_GRAVADAS 6", self.segunda)

    def test_na_base_ampliada_o_total_e_o_multiplo_exato(self):
        from codigo.cap11.gerar_grande import ampliar
        ampliar(RAIZ / "dados", RAIZ / "dados" / "grande", 10)
        texto = self.rodar.spark("historico.py", "grande")
        self.assertIn(f"TOTAL {REFERENCIA * 10}", texto)

    def test_trazer_tudo_para_o_driver_estoura_o_limite(self):
        from codigo.cap11.gerar_grande import ampliar
        ampliar(RAIZ / "dados", RAIZ / "dados" / "grande", 100)
        texto = self.rodar.spark("evite/collect.py", "grande", conf=["spark.driver.maxResultSize=5m"])
        self.assertIn("maxResultSize", texto)


if __name__ == "__main__":
    unittest.main()
