"""Os exemplos SQL exigem o PostgreSQL local (variáveis PG*); a máscara roda sem banco."""
import csv
import tempfile
import unittest
from pathlib import Path

from codigo.cap02.mascarar import mascarar
from codigo.comum.gerar_dados import gerar


def ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class MascaraDeDadosPessoais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        pasta = Path(cls.tmp.name)
        gerar(pasta)
        cls.original = ler(pasta / "clientes.csv")
        cls.saida = pasta / "amostra.csv"
        cls.contagem = mascarar(pasta / "clientes.csv", cls.saida, linhas=20)
        cls.mascarado = ler(cls.saida)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_devolve_so_a_quantidade_pedida(self):
        self.assertEqual(len(self.mascarado), 20)
        self.assertEqual(self.contagem, {"linhas": 20, "nomes_trocados": 20, "emails_trocados": 20})

    def test_nenhum_nome_nem_email_original_sobrevive(self):
        texto = self.saida.read_text(encoding="utf-8")
        for cliente in self.original:
            self.assertNotIn(cliente["nome"], texto)
            self.assertNotIn(cliente["email"], texto)

    def test_o_que_sobra_tem_formato_ficticio(self):
        for linha in self.mascarado:
            self.assertRegex(linha["nome"], r"^Pessoa \d+$")
            self.assertRegex(linha["email"], r"^pessoa\d+@example\.com$")

    def test_o_identificador_do_cliente_tambem_e_trocado(self):
        self.assertEqual([l["id_cliente"] for l in self.mascarado], [str(i) for i in range(1, 21)])

    def test_nao_altera_o_arquivo_original(self):
        self.assertEqual(len(ler(Path(self.tmp.name) / "clientes.csv")), 200)

    def test_pedir_mais_linhas_que_existem_nao_falha(self):
        saida = Path(self.tmp.name) / "tudo.csv"
        self.assertEqual(mascarar(Path(self.tmp.name) / "clientes.csv", saida, linhas=999)["linhas"], 200)


class ExemplosSql(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # o teste não pode depender do que outro deixou no banco: carrega a loja antes
        from codigo.cap02.rodar import ha_banco
        from codigo.cap05.rodar import CAP, RAIZ, rodar
        if ha_banco():
            gerar(RAIZ / "dados")
            rodar(CAP / "postgres" / "01_criar.sql")
            rodar(CAP / "postgres" / "02_carregar.sql")

    def test_as_saidas_gravadas_sao_as_de_agora(self):
        from codigo.cap02.rodar import SAIDAS, executar, ha_banco, roteiro
        if not ha_banco():
            self.skipTest("PostgreSQL local não disponível")
        for nome, sql in roteiro():
            with self.subTest(nome=nome):
                self.assertEqual(executar(sql), (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))

    def test_a_saida_da_mascara_confere_e_tem_acentos(self):
        from codigo.cap02.rodar import SAIDAS, mascara
        texto = (SAIDAS / "mascarar.txt").read_text(encoding="utf-8")
        self.assertEqual(mascara(), texto)
        self.assertIn("Goiânia", texto)

    def test_o_erro_da_funcao_inventada_aparece(self):
        from codigo.cap02.rodar import SAIDAS, ha_banco
        if not ha_banco():
            self.skipTest("PostgreSQL local não disponível")
        self.assertIn("month", (SAIDAS / "funcao_errada.txt").read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
