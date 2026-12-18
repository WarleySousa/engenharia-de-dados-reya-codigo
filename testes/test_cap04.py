import csv
import tempfile
import unittest
from pathlib import Path

from codigo.cap04.limpar import limpar
from codigo.cap04.sujar import sujar
from codigo.comum.gerar_dados import gerar


def ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class LimpezaDasVendas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        pasta = Path(cls.tmp.name)
        gerar(pasta)
        cls.originais = ler(pasta / "itens_pedido.csv")
        cls.suja, cls.limpa, cls.de_novo = (pasta / n for n in ("sujas.csv", "limpas.csv", "de_novo.csv"))
        cls.plantado = sujar(pasta, cls.suja)
        cls.contado = limpar(cls.suja, cls.limpa)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_defeitos_plantados_nas_quantidades_previstas(self):
        self.assertEqual(self.plantado["duplicadas"], 40)
        self.assertEqual(self.plantado["datas_convertidas"], 120)
        self.assertEqual(self.plantado["emails_ajustados"], 60)
        self.assertEqual(self.plantado["precos_convertidos"], 200)
        self.assertGreater(self.plantado["cidades_preenchidas"], 0)

    def test_a_limpeza_conta_exatamente_o_que_foi_plantado(self):
        self.assertEqual(self.contado, self.plantado)

    def test_a_saida_tem_as_mesmas_chaves_dos_dados_originais(self):
        chaves = lambda linhas: sorted((int(l["id_pedido"]), int(l["id_produto"])) for l in linhas)
        self.assertEqual(chaves(ler(self.limpa)), chaves(self.originais))

    def test_a_saida_esta_padronizada(self):
        for linha in ler(self.limpa):
            self.assertRegex(linha["data_pedido"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
            self.assertEqual(linha["cliente_email"], linha["cliente_email"].strip().lower())
            self.assertRegex(linha["preco_unitario"], r"^\d+\.\d{2}$")
            self.assertNotEqual(linha["cidade"], "")

    def test_os_precos_nao_mudam_de_valor(self):
        original = {(l["id_pedido"], l["id_produto"]): l["preco_unitario"] for l in self.originais}
        for linha in ler(self.limpa):
            self.assertEqual(linha["preco_unitario"], original[(linha["id_pedido"], linha["id_produto"])])

    def test_limpar_de_novo_nao_muda_nada(self):
        contado = limpar(self.limpa, self.de_novo)
        self.assertEqual(set(contado.values()), {0})
        self.assertEqual(self.de_novo.read_bytes(), self.limpa.read_bytes())


if __name__ == "__main__":
    unittest.main()


class ExemplosDoCapitulo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # os exemplos leem dados/vendas_sujas.csv: cada teste da classe precisa poder rodar sozinho, em uma pasta nova
        from codigo.cap04.rodar import RAIZ
        gerar(RAIZ / "dados")
        sujar(RAIZ / "dados", RAIZ / "dados" / "vendas_sujas.csv")

    def test_as_saidas_gravadas_sao_as_de_agora(self):
        from codigo.cap04.rodar import SAIDAS, executar, roteiro
        for nome, argumentos in roteiro():
            with self.subTest(nome=nome):
                self.assertEqual(executar(argumentos), (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))

    def test_apagar_linhas_com_vazio_perde_vendas(self):
        from codigo.cap04.rodar import executar
        saida = executar(["codigo/cap04/evite/apagar_vazios.py"])
        antes, depois = [int(l.split()[-1]) for l in saida.splitlines()[:2]]
        self.assertLess(depois, antes)
