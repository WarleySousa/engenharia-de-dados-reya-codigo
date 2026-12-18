"""Exige um PostgreSQL acessível (variáveis PGHOST, PGPORT, PGUSER, PGDATABASE)."""
import csv
import unittest

from codigo.cap02.rodar import ha_banco
from decimal import Decimal
from pathlib import Path

from codigo.cap05.rodar import CAP, RAIZ, consultar, rodar, scripts_com_saida
from codigo.comum.gerar_dados import gerar

PG = CAP / "postgres"


def valor(sql):
    return consultar(sql).strip()


@unittest.skipUnless(ha_banco(), "PostgreSQL local não disponível")
class Cap05NoPostgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gerar(RAIZ / "dados")
        rodar(PG / "01_criar.sql")
        rodar(PG / "02_carregar.sql")

    def contagens(self):
        return [valor(f"select count(*) from {t}") for t in ("clientes", "produtos", "pedidos")]

    def test_contagens_apos_a_carga(self):
        self.assertEqual(self.contagens(), ["200", "50", "2000"])

    def test_rodar_duas_vezes_nao_falha_nem_duplica(self):
        antes = valor("select count(*) from itens_pedido")
        rodar(PG / "02_carregar.sql")
        rodar(PG / "01_criar.sql")
        rodar(PG / "02_carregar.sql")
        self.assertEqual(self.contagens(), ["200", "50", "2000"])
        self.assertEqual(valor("select count(*) from itens_pedido"), antes)

    def test_nome_acentuado_volta_igual(self):
        with open(RAIZ / "dados" / "clientes.csv", encoding="utf-8", newline="") as arquivo:
            cliente = next(c for c in csv.DictReader(arquivo) if not c["nome"].isascii())
        self.assertEqual(valor(f"select nome from clientes where id_cliente = {cliente['id_cliente']}"),
                         cliente["nome"])

    def test_dez_clientes_sem_pedido(self):
        self.assertIn("(10 ", rodar(PG / "consultas" / "06_sem_pedido.sql"))

    def test_total_pago_igual_ao_calculado_em_python(self):
        def ler(nome):
            with open(RAIZ / "dados" / f"{nome}.csv", encoding="utf-8", newline="") as arquivo:
                return list(csv.DictReader(arquivo))
        pagos = {p["id_pedido"] for p in ler("pedidos") if p["status"] == "pago"}
        esperado = sum(int(i["quantidade"]) * Decimal(i["preco_unitario"])
                       for i in ler("itens_pedido") if i["id_pedido"] in pagos)
        sql = (PG / "consultas" / "05_total_pago.sql").read_text(encoding="utf-8")
        self.assertEqual(Decimal(valor(sql)), esperado)

    def test_todo_script_com_saida_roda_sem_alterar_os_dados(self):
        precos = valor("select sum(preco) from produtos")
        for script in scripts_com_saida():
            self.assertTrue(rodar(script).strip(), script.name)
        self.assertEqual(self.contagens(), ["200", "50", "2000"])
        self.assertEqual(valor("select sum(preco) from produtos"), precos)

    def test_float_erra_e_numeric_acerta(self):
        saida = rodar(CAP / "evite" / "dinheiro_float.sql")
        self.assertRegex(saida, r"f\s*\|\s*t")

    def test_injecao_vaza_tudo_e_parametro_nao(self):
        saida = rodar(CAP / "evite" / "injecao_sql.sql")
        numeros = [l.strip() for l in saida.splitlines() if l.strip().isdigit()]
        self.assertEqual(numeros, ["200", "0"])

    def test_filtro_no_where_perde_clientes(self):
        saida = rodar(CAP / "evite" / "filtro_no_left_join.sql")
        errado, certo = [int(l) for l in (x.strip() for x in saida.splitlines()) if l.isdigit()]
        self.assertLess(errado, certo)
        self.assertEqual(certo, 200)


if __name__ == "__main__":
    unittest.main()
