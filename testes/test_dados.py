import csv
import tempfile
import unittest
from collections import Counter
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from codigo.comum.gerar_dados import gerar

COLUNAS = {
    "clientes": ["id_cliente", "nome", "email", "cidade", "uf", "criado_em"],
    "produtos": ["id_produto", "nome", "categoria", "preco"],
    "pedidos": ["id_pedido", "id_cliente", "data_pedido", "status"],
    "itens_pedido": ["id_pedido", "id_produto", "quantidade", "preco_unitario"],
}


def ler(pasta, nome):
    with open(pasta / f"{nome}.csv", encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class DadosDaLojaAurora(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporaria = tempfile.TemporaryDirectory()
        cls.pasta = Path(cls.temporaria.name)
        gerar(cls.pasta)
        cls.t = {nome: ler(cls.pasta, nome) for nome in COLUNAS}

    @classmethod
    def tearDownClass(cls):
        cls.temporaria.cleanup()

    def test_colunas(self):
        for nome, colunas in COLUNAS.items():
            self.assertEqual(list(self.t[nome][0]), colunas, nome)

    def test_quantidades(self):
        self.assertEqual(len(self.t["clientes"]), 200)
        self.assertEqual(len(self.t["produtos"]), 50)
        self.assertEqual(len(self.t["pedidos"]), 2000)

    def test_chaves_unicas(self):
        for nome, chave in [("clientes", "id_cliente"), ("produtos", "id_produto"), ("pedidos", "id_pedido")]:
            self.assertEqual(len({l[chave] for l in self.t[nome]}), len(self.t[nome]), nome)
        pares = [(i["id_pedido"], i["id_produto"]) for i in self.t["itens_pedido"]]
        self.assertEqual(len(pares), len(set(pares)))

    def test_datas_e_status(self):
        for pedido in self.t["pedidos"]:
            dia = datetime.strptime(pedido["data_pedido"], "%Y-%m-%d %H:%M:%S").date()
            self.assertTrue(date(2026, 1, 1) <= dia <= date(2026, 6, 30), dia)
        self.assertEqual({p["status"] for p in self.t["pedidos"]}, {"pago", "cancelado", "pendente"})

    def test_emails_unicos_e_ficticios(self):
        emails = [c["email"] for c in self.t["clientes"]]
        self.assertEqual(len(emails), len(set(emails)))
        for email in emails:
            self.assertRegex(email, r"^[a-z0-9.]+@example\.com$")

    def test_clientes_sem_cidade_e_sem_pedido(self):
        self.assertEqual(sum(1 for c in self.t["clientes"] if c["cidade"] == ""), 5)
        com_pedido = {p["id_cliente"] for p in self.t["pedidos"]}
        todos = {c["id_cliente"] for c in self.t["clientes"]}
        self.assertTrue(com_pedido <= todos)
        self.assertEqual(len(todos - com_pedido), 10)

    def test_itens_validos(self):
        pedidos = {p["id_pedido"] for p in self.t["pedidos"]}
        produtos = {p["id_produto"] for p in self.t["produtos"]}
        self.assertEqual({i["id_pedido"] for i in self.t["itens_pedido"]}, pedidos)
        for item in self.t["itens_pedido"]:
            self.assertIn(item["id_produto"], produtos)
            self.assertGreater(int(item["quantidade"]), 0)
            self.assertGreater(Decimal(item["preco_unitario"]), 0)
        for produto in self.t["produtos"]:
            self.assertRegex(produto["preco"], r"^\d+\.\d{2}$")
            self.assertGreater(Decimal(produto["preco"]), 0)

    def test_ha_acentos_para_testar_a_codificacao(self):
        self.assertTrue(any(not c["nome"].isascii() for c in self.t["clientes"]))

    def test_duas_execucoes_geram_arquivos_identicos(self):
        with tempfile.TemporaryDirectory() as outra:
            gerar(Path(outra))
            for nome in COLUNAS:
                self.assertEqual(
                    (self.pasta / f"{nome}.csv").read_bytes(),
                    (Path(outra) / f"{nome}.csv").read_bytes(),
                    nome,
                )


if __name__ == "__main__":
    unittest.main()
