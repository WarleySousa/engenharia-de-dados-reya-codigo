import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CAP = RAIZ / "codigo" / "cap05"
CAMPOS = ["O que é:", "Que problema resolve:", "Use quando:", "Não use quando:", "Na Loja Aurora:"]


@unittest.skipUnless((RAIZ / "texto" / "cap05.html").exists(), "o texto do livro não faz parte deste pacote")
class TextoDoCapitulo5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = (RAIZ / "texto" / "cap05.html").read_text(encoding="utf-8")

    def test_todo_marcador_aponta_para_um_arquivo(self):
        for nome in re.findall(r"\{\{saida:([^}]+)\}\}", self.texto):
            self.assertTrue((CAP / "saidas" / f"{nome}.txt").exists(), nome)
        for caminho in re.findall(r"\{\{sql:([^}]+)\}\}", self.texto):
            self.assertTrue((CAP / caminho).exists(), caminho)

    def test_toda_saida_executada_aparece_no_texto(self):
        usadas = set(re.findall(r"\{\{saida:([^}]+)\}\}", self.texto))
        self.assertEqual(usadas, {p.stem for p in (CAP / "saidas").glob("*.txt")})

    def test_cartoes_tem_os_cinco_campos(self):
        cartoes = re.findall(r'<div class="box cartao">.*?</div>', self.texto, re.S)
        self.assertGreaterEqual(len(cartoes), 10)
        for cartao in cartoes:
            for campo in CAMPOS:
                self.assertIn(campo, cartao, cartao[:80])

    def test_quadros_de_pratica(self):
        self.assertIn("Boa prática", self.texto)
        self.assertIn("Funciona, mas evite", self.texto)

    def test_sem_travessao(self):
        self.assertNotRegex(self.texto, "[–—]")

    def test_quadro_de_confusoes_comuns(self):
        self.assertIn("Não confunda", self.texto)
        for termo in ["Data warehouse", "Armazenamento de arquivos", "Nuvem", "Linguagem",
                      "Amazon Redshift", "Snowflake", "Fabric", "Cloud Storage", "Amazon S3",
                      "Databricks", "dbt", "Dataform", "Apache Airflow", "Power BI"]:
            self.assertIn(termo, self.texto)

    def test_nao_resta_aviso_de_pendencia(self):
        self.assertNotIn("pendente\">", self.texto)
        self.assertNotIn("Rascunho: pendente", self.texto)

    def test_secao_quem_e_o_dono(self):
        self.assertIn("Quem é o dono", self.texto)
        for termo in ["Fivetran", "Cloudera", "Apache Software Foundation", "Python Software Foundation",
                      "PostgreSQL Global Development Group"]:
            self.assertIn(termo, self.texto)
