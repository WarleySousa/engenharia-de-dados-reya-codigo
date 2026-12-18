"""Usam um servidor local; a chamada à API real só roda com REDE=1."""
import csv
import os
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from codigo.cap08.coletar_api import ColetaFalhou, coletar_api
from codigo.cap08.coletar_site import coletar_site, parse_preco, pode_coletar
from codigo.cap08.servidor import Servidor
from codigo.comum.gerar_dados import gerar


def produtos():
    with tempfile.TemporaryDirectory() as tmp:
        gerar(Path(tmp))
        with open(Path(tmp) / "produtos.csv", encoding="utf-8", newline="") as arquivo:
            return [(l["nome"], Decimal(l["preco"])) for l in csv.DictReader(arquivo)]


class ColetaDeApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = Servidor(produtos())
        cls.servidor.iniciar()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.parar()

    def test_devolve_os_registros_da_resposta(self):
        registros = coletar_api(f"{self.servidor.url}/api/ptax")
        self.assertEqual(len(registros), 1)
        self.assertEqual(Decimal(str(registros[0]["cotacaoVenda"])), Decimal("5.7407"))

    def test_tenta_de_novo_e_acerta_na_terceira(self):
        avisos = []
        registros = coletar_api(f"{self.servidor.url}/api/instavel?id=a&falhas=2", tentativas=3, espera=0.01,
                                avisar=avisos.append)
        self.assertEqual(len(registros), 1)
        self.assertEqual(len(avisos), 2)

    def test_desiste_com_mensagem_clara(self):
        with self.assertRaises(ColetaFalhou) as erro:
            coletar_api(f"{self.servidor.url}/api/fora", tentativas=2, espera=0.01, avisar=lambda _: None)
        self.assertIn("2 tentativas", str(erro.exception))

    def test_erro_do_cliente_nao_e_repetido(self):
        antes = self.servidor.contagem("/api/inexistente")
        with self.assertRaises(ColetaFalhou) as erro:
            coletar_api(f"{self.servidor.url}/api/inexistente", tentativas=3, espera=0.01)
        self.assertIn("404", str(erro.exception))
        self.assertEqual(self.servidor.contagem("/api/inexistente") - antes, 1)

    @unittest.skipUnless(os.environ.get("REDE"), "defina REDE=1 para chamar a API real")
    def test_api_real_do_banco_central(self):
        url = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
               "CotacaoDolarDia(dataCotacao=@dataCotacao)?@dataCotacao='12-11-2026'&$format=json")
        self.assertTrue(1 < coletar_api(url)[0]["cotacaoVenda"] < 20)


class ColetaDeSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogo = produtos()
        cls.servidor = Servidor(cls.catalogo)
        cls.servidor.iniciar()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.parar()

    def test_devolve_os_cinquenta_produtos_e_um_sem_preco(self):
        itens = coletar_site(f"{self.servidor.url}/concorrente/")
        self.assertEqual(len(itens), 50)
        self.assertEqual(sum(1 for i in itens if i["preco"] is None), 1)
        self.assertTrue(all(isinstance(i["preco"], Decimal) for i in itens if i["preco"] is not None))

    def test_pagina_fora_do_esperado_nao_derruba(self):
        self.assertEqual(coletar_site(f"{self.servidor.url}/concorrente/quebrada/"), [])

    def test_respeita_o_robots_txt(self):
        self.assertTrue(pode_coletar(f"{self.servidor.url}/concorrente/"))
        self.assertFalse(pode_coletar(f"{self.servidor.url}/concorrente/privado/"))

    def test_nao_coleta_o_que_o_robots_proibe(self):
        with self.assertRaises(ColetaFalhou):
            coletar_site(f"{self.servidor.url}/concorrente/privado/")

    def test_preco_em_formato_brasileiro(self):
        self.assertEqual(parse_preco("R$ 1.234,56"), Decimal("1234.56"))
        self.assertEqual(parse_preco("R$ 89,90"), Decimal("89.90"))
        self.assertIsNone(parse_preco("Indisponível"))


class SaidasDoCapitulo(unittest.TestCase):
    def test_as_saidas_gravadas_sao_as_de_agora(self):
        from codigo.cap08.rodar import SAIDAS, executar, roteiro
        for nome, script in roteiro():
            with self.subTest(nome=nome):
                self.assertEqual(executar(script), (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
