"""A parte offline roda sempre; a parte do BigQuery exige BQ_PROJETO."""
import csv
import os
import re
import tempfile
import unittest
from pathlib import Path

from codigo.cap05.rodar import RAIZ
from codigo.comum.gerar_dados import gerar

BQ = RAIZ / "codigo" / "cap07" / "bigquery"
PROJETO = os.environ.get("BQ_PROJETO")
TOTAL_PAGO = "4513155.41"


class ParaParquet(unittest.TestCase):
    def test_o_parquet_tem_as_mesmas_linhas_dos_csv_e_so_texto(self):
        import pyarrow.parquet as pq
        from codigo.cap07.para_parquet import para_parquet
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp) / "csv", Path(tmp) / "parquet"
            gerar(origem)
            resumo = para_parquet(origem, destino)
            self.assertEqual(resumo, {"clientes": 200, "produtos": 50, "pedidos": 2000, "itens_pedido": 4997})
            for nome, linhas in resumo.items():
                tabela = pq.read_table(destino / f"{nome}.parquet")
                self.assertEqual(tabela.num_rows, linhas)
                tipos = {str(t) for t in tabela.schema.types}
                self.assertTrue(tipos <= {"string", "large_string"}, tipos)
                self.assertIn("carregado_em", tabela.column_names)

    def test_o_conteudo_nao_muda_so_o_formato(self):
        import pyarrow.parquet as pq
        from codigo.cap07.para_parquet import para_parquet
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp) / "csv", Path(tmp) / "parquet"
            gerar(origem)
            para_parquet(origem, destino)
            with open(origem / "produtos.csv", encoding="utf-8", newline="") as arquivo:
                esperado = [l["nome"] for l in csv.DictReader(arquivo)]
            self.assertEqual(pq.read_table(destino / "produtos.parquet").column("nome").to_pylist(), esperado)


class ExemplosEmPython(unittest.TestCase):
    def test_as_saidas_gravadas_sao_as_de_agora(self):
        from codigo.cap07.rodar import SAIDAS, executar, roteiro
        for nome, argumentos in roteiro():
            with self.subTest(nome=nome):
                self.assertEqual(executar(argumentos), (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))

    def test_o_parquet_compensa_nos_arquivos_grandes_e_nao_nos_minusculos(self):
        from codigo.cap07.rodar import SAIDAS
        tamanhos = {}
        for linha in (SAIDAS / "tamanhos.txt").read_text(encoding="utf-8").splitlines()[:4]:
            csv_bytes, parquet_bytes = [int(x) for x in re.findall(r"(\d+) bytes", linha)]
            tamanhos[linha.split()[0]] = (csv_bytes, parquet_bytes)
        for grande in ("pedidos", "itens_pedido"):
            self.assertLess(tamanhos[grande][1], tamanhos[grande][0], grande)
        # com poucas linhas, a estrutura do formato pesa mais que o ganho
        self.assertGreater(tamanhos["produtos"][1], tamanhos["produtos"][0])


class ScriptsSemAlteracao(unittest.TestCase):
    def test_camadas_nao_usam_comandos_de_alteracao(self):
        for nome in ("silver.sql", "gold.sql"):
            sem_comentarios = re.sub(r"--.*", "", (BQ / nome).read_text(encoding="utf-8"))
            self.assertNotRegex(sem_comentarios, re.compile(r"\b(INSERT|UPDATE|DELETE|MERGE)\b", re.I), nome)


@unittest.skipUnless(PROJETO, "defina BQ_PROJETO para testar no BigQuery")
class CamadasNoBigQuery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap07.bigquery.rodar import construir
        construir(PROJETO)
        cls.contagens = cls.todas_as_contagens()
        construir(PROJETO)          # repetir não pode mudar nada

    @classmethod
    def valor(cls, sql):
        from codigo.cap05.bigquery.carregar import consultar
        return consultar(PROJETO, sql)

    @classmethod
    def todas_as_contagens(cls):
        return {t: cls.valor(f"SELECT COUNT(*) FROM {t}")
                for t in ("bronze.pedidos", "silver.pedidos", "silver.itens_pedido", "gold.vendas_mensais")}

    def test_repetir_nao_muda_as_contagens(self):
        self.assertEqual(self.todas_as_contagens(), self.contagens)

    def test_a_bronze_e_a_silver_tem_as_mesmas_linhas_aqui(self):
        self.assertEqual(self.contagens["bronze.pedidos"], "2000")
        self.assertEqual(self.contagens["silver.pedidos"], "2000")
        self.assertEqual(self.contagens["silver.itens_pedido"], "4997")

    def test_a_silver_tem_tipos_de_verdade(self):
        tipo = self.valor("SELECT data_type FROM silver.INFORMATION_SCHEMA.COLUMNS "
                          "WHERE table_name = 'itens_pedido' AND column_name = 'preco_unitario'")
        self.assertEqual(tipo, "NUMERIC")

    def test_o_gold_soma_o_total_de_sempre(self):
        total = self.valor("SELECT SUM(total) FROM gold.vendas_mensais")
        self.assertEqual(float(total), float(TOTAL_PAGO))

    def test_o_gold_bate_mes_a_mes_com_o_postgresql(self):
        pg = (RAIZ / "codigo/cap05/saidas/07_cte.txt").read_text(encoding="utf-8")
        esperado = [float(v) for v in re.findall(r"\| +(\d+\.\d+)", pg)]
        linhas = self.valor("SELECT STRING_AGG(CAST(total AS STRING), ',' ORDER BY mes) FROM gold.vendas_mensais")
        self.assertEqual([float(v) for v in linhas.split(",")], esperado)

    def test_o_desafio_confere_com_o_capitulo_5(self):
        pg = (RAIZ / "codigo/cap05/saidas/03_agregacao.txt").read_text(encoding="utf-8")
        esperado = re.findall(r"(\w+) +\| +(\d+)", pg)
        saida = self.valor("SELECT STRING_AGG(CONCAT(status, ' ', CAST(n AS STRING)), ',' ORDER BY n DESC) "
                           "FROM (SELECT status, COUNT(*) AS n FROM silver.pedidos GROUP BY status)")
        self.assertEqual([tuple(x.split()) for x in saida.split(",")], [(a, b) for a, b in esperado if a != "status"])

    def test_a_bronze_guarda_o_dado_como_chegou(self):
        tipo = self.valor("SELECT data_type FROM bronze.INFORMATION_SCHEMA.COLUMNS "
                          "WHERE table_name = 'itens_pedido' AND column_name = 'preco_unitario'")
        self.assertEqual(tipo, "STRING")


if __name__ == "__main__":
    unittest.main()
