"""Exige o Docker no WSL com as imagens apache/airflow:3.4.1 e postgres:19; sem isso os testes são pulados."""
import re
import unittest

from codigo.cap10.rodar import CAP, SAIDAS, executar, ha_docker, resumo, roteiro


class DagEstatico(unittest.TestCase):
    def test_o_dag_nao_guarda_senha_e_tem_tentativas(self):
        texto = (CAP / "dags" / "fluxo_loja.py").read_text(encoding="utf-8")
        self.assertIn('"retries": 2', texto)
        self.assertNotRegex(texto, r"postgresql://\w+:\w+@")
        self.assertNotIn("troque-esta-senha", texto)

    def test_o_compose_exige_a_senha_do_ambiente(self):
        self.assertIn("${POSTGRES_PASSWORD:?", (CAP / "compose.yaml").read_text(encoding="utf-8"))


@unittest.skipUnless(ha_docker(), "Docker no WSL não disponível")
class DagNoAirflow(unittest.TestCase):
    def test_o_fluxo_inteiro_termina_com_sucesso(self):
        texto = resumo(executar(falhas=0))
        self.assertEqual([l.split()[0] for l in texto.splitlines()],
                         ["coletar", "carregar_stg", "transformar_dw", "conferir", "fluxo:"])
        self.assertTrue(texto.rstrip().endswith("sucesso"))

    def test_falha_passageira_e_repetida_e_o_fluxo_termina(self):
        texto = resumo(executar(falhas=2))
        self.assertEqual(texto.count("falhou"), 2)
        self.assertTrue(texto.rstrip().endswith("fluxo: sucesso"))

    def test_falha_demais_para_o_fluxo_antes_da_conferencia(self):
        texto = resumo(executar(falhas=5))
        self.assertEqual(texto.count("carregar_stg   falhou"), 3)
        self.assertNotIn("conferir", texto)
        self.assertTrue(texto.rstrip().endswith("fluxo: falhou"))

    def test_rodar_duas_vezes_no_mesmo_banco_nao_duplica(self):
        log = executar(falhas=0, vezes=2)
        self.assertEqual(log.count("==FIM=="), 2)
        self.assertEqual(log.strip().splitlines()[-1], "4997")

    def test_as_saidas_gravadas_sao_as_de_agora(self):
        for nome, opcoes in roteiro():
            with self.subTest(nome=nome):
                self.assertEqual(resumo(executar(**opcoes)), (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
