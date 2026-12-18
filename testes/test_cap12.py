"""Os testes ao vivo exigem o Docker no WSL, com as imagens do Kafka e do Spark."""
import re
import unittest
from collections import Counter

from codigo.cap10.rodar import ha_docker


class PedidosDoFluxo(unittest.TestCase):
    def test_o_primeiro_lote_tem_os_casos_plantados(self):
        from codigo.cap12.produtor import lote
        eventos = lote(1)
        self.assertEqual(sum(e["valor"] > 5000 for e in eventos), 3)
        por_cliente = Counter(e["id_cliente"] for e in eventos)
        self.assertEqual((por_cliente[901], por_cliente[902]), (4, 4))
        self.assertEqual(len({e["id_pedido"] for e in eventos}), len(eventos))
        self.assertEqual(lote(1), eventos)

    def test_o_segundo_lote_tem_atrasados_e_um_valor_alto(self):
        from codigo.cap12.produtor import lote
        primeiro, segundo = lote(1), lote(2)
        ultimo = max(e["data_hora"] for e in primeiro)
        self.assertEqual(sum(e["data_hora"] < ultimo for e in segundo), 3)
        self.assertEqual(sum(e["valor"] > 5000 for e in segundo), 1)


@unittest.skipUnless(ha_docker(), "Docker no WSL não disponível")
class AlertasAoVivo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap12.rodar import executar
        cls.blocos = executar()

    def numero(self, bloco, nome):
        return int(re.search(rf"^{nome} (\d+)$", self.blocos[bloco], re.M).group(1))

    def test_o_primeiro_lote_gera_os_alertas_plantados(self):
        self.assertEqual((self.numero("primeiro", "ALTOS"), self.numero("primeiro", "RAJADAS")), (3, 2))

    def test_reiniciar_sem_dado_novo_nao_repete_alerta(self):
        self.assertEqual((self.numero("reinicio", "ALTOS"), self.numero("reinicio", "RAJADAS")), (3, 2))

    def test_pedido_atrasado_fica_fora_da_janela_mas_nao_do_filtro(self):
        self.assertEqual((self.numero("atrasados", "ALTOS"), self.numero("atrasados", "RAJADAS")), (4, 2))
        self.assertGreaterEqual(self.numero("atrasados", "DESCARTADOS_POR_ATRASO"), 1)

    def test_sem_ponto_de_controle_os_alertas_se_repetem(self):
        self.assertEqual(self.numero("sem_checkpoint", "ALERTAS_GRAVADOS"), 2 * self.numero("atrasados", "ALTOS"))


if __name__ == "__main__":
    unittest.main()
