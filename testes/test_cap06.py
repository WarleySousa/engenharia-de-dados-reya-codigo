"""Exige o PostgreSQL local (variáveis PG*)."""
import unittest

from codigo.cap02.rodar import ha_banco
from decimal import Decimal

from codigo.cap05.rodar import RAIZ, consultar, rodar
from codigo.comum.gerar_dados import gerar

PG = RAIZ / "codigo" / "cap06" / "postgres"
TOTAL_PAGO = Decimal("4513155.41")


def valor(sql):
    return consultar(sql).strip()


@unittest.skipUnless(ha_banco(), "PostgreSQL local não disponível")
class ModeloDimensional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gerar(RAIZ / "dados")
        rodar(RAIZ / "codigo/cap05/postgres/01_criar.sql")
        rodar(RAIZ / "codigo/cap05/postgres/02_carregar.sql")
        for script in ("01_dimensoes.sql", "02_fato.sql"):
            rodar(PG / script)

    def test_a_soma_dos_pedidos_pagos_e_a_de_sempre(self):
        total = valor("select sum(valor) from fato_itens where status_pedido = 'pago'")
        self.assertEqual(Decimal(total), TOTAL_PAGO)

    def test_o_grao_e_um_item_de_pedido_sem_repeticao(self):
        self.assertEqual(valor("select count(*) from fato_itens"), "4997")
        self.assertEqual(valor("select count(*) from (select id_pedido, sk_produto from fato_itens "
                               "group by 1, 2 having count(*) > 1) x"), "0")

    def test_toda_chave_das_dimensoes_existe(self):
        for dimensao, chave in (("dim_cliente", "sk_cliente"), ("dim_produto", "sk_produto"), ("dim_data", "sk_data")):
            orfas = valor(f"select count(*) from fato_itens f left join {dimensao} d using ({chave}) "
                          f"where d.{chave} is null")
            self.assertEqual(orfas, "0", dimensao)

    def test_dimensao_nao_tem_atributo_vazio(self):
        self.assertEqual(valor("select count(*) from dim_cliente where cidade is null"), "0")

    def test_montar_de_novo_nao_duplica(self):
        rodar(PG / "02_fato.sql")
        self.assertEqual(valor("select count(*) from fato_itens"), "4997")

    def test_o_historico_preserva_a_cidade_de_cada_epoca(self):
        rodar(PG / "03_historico.sql")
        rodar(PG / "03_historico.sql")          # repetir não cria uma terceira linha
        rodar(PG / "02_fato.sql")
        self.assertEqual(valor("select count(*) from dim_cliente where id_cliente = 79"), "2")
        self.assertEqual(valor("select count(*) from dim_cliente where id_cliente = 79 and atual"), "1")
        cidades = valor("select string_agg(distinct d.cidade, ',' order by d.cidade) from fato_itens f "
                        "join dim_cliente d using (sk_cliente) where d.id_cliente = 79")
        self.assertEqual(cidades.count(","), 1, cidades)
        antes = valor("select c.cidade from fato_itens f join dim_cliente c using (sk_cliente) "
                      "join dim_data t using (sk_data) where c.id_cliente = 79 and t.data < date '2026-04-01' limit 1")
        depois = valor("select c.cidade from fato_itens f join dim_cliente c using (sk_cliente) "
                       "join dim_data t using (sk_data) where c.id_cliente = 79 and t.data >= date '2026-04-01' limit 1")
        self.assertNotEqual(antes, depois)
        total = valor("select sum(valor) from fato_itens where status_pedido = 'pago'")
        self.assertEqual(Decimal(total), TOTAL_PAGO)

    def test_juntar_pela_chave_natural_dobra_o_total_do_cliente(self):
        rodar(PG / "03_historico.sql")
        certo = Decimal(valor("select sum(f.valor) from fato_itens f join dim_cliente c using (sk_cliente) "
                              "where c.id_cliente = 79 and f.status_pedido = 'pago'"))
        errado = Decimal(valor("select sum(f.valor) from fato_itens f join dim_cliente c on c.id_cliente = "
                               "(select id_cliente from dim_cliente x where x.sk_cliente = f.sk_cliente) "
                               "where c.id_cliente = 79 and f.status_pedido = 'pago'"))
        self.assertEqual(errado, certo * 2)


@unittest.skipUnless(ha_banco(), "PostgreSQL local não disponível")
class SaidasDoCapitulo(unittest.TestCase):
    def test_as_saidas_gravadas_sao_as_de_agora(self):
        from codigo.cap06.rodar import SAIDAS, executar
        for nome, saida in executar().items():
            with self.subTest(nome=nome):
                self.assertEqual(saida, (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))

    def test_a_estrela_da_as_mesmas_categorias_do_capitulo_5(self):
        from codigo.cap06.rodar import SAIDAS
        corpo = lambda caminho: caminho.read_text(encoding="utf-8").split("\n")[2:7]
        self.assertEqual(corpo(SAIDAS / "estrela.txt"), corpo(RAIZ / "codigo/cap05/saidas/04_join.txt"))


if __name__ == "__main__":
    unittest.main()
