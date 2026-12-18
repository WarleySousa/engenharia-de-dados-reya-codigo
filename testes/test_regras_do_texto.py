"""Regras que valem para todos os capítulos."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CAPITULOS = sorted((RAIZ / "texto").glob("cap[0-9][0-9].html"))
OBRIGATORIOS = ['class="abertura"', "data-titulo=", "Não confunda", "Boa prática", "Funciona, mas evite",
                "Deu errado", "No próximo capítulo", "Desafio", "O que você ganhou hoje", "IA no capítulo"]


@unittest.skipUnless(CAPITULOS, "o texto do livro não faz parte deste pacote")
class RegrasDeTodosOsCapitulos(unittest.TestCase):
    def test_ha_capitulos(self):
        self.assertTrue(CAPITULOS)

    def test_partes_obrigatorias(self):
        for capitulo in CAPITULOS:
            texto = capitulo.read_text(encoding="utf-8")
            for parte in OBRIGATORIOS:
                with self.subTest(capitulo=capitulo.name, parte=parte):
                    self.assertIn(parte, texto)

    def test_numero_do_capitulo_bate_com_o_arquivo(self):
        for capitulo in CAPITULOS:
            numero = int(capitulo.stem[3:])
            texto = capitulo.read_text(encoding="utf-8")
            with self.subTest(capitulo=capitulo.name):
                self.assertIn(f'<div class="num">{numero:02d}</div>', texto)
                self.assertIn(f'style="counter-reset: chap {numero} sec"', texto)

    def test_sem_travessao(self):
        for capitulo in CAPITULOS:
            with self.subTest(capitulo=capitulo.name):
                self.assertNotRegex(capitulo.read_text(encoding="utf-8"), "[–—]")

    def test_cartoes_tem_os_cinco_campos(self):
        campos = ["O que é:", "Que problema resolve:", "Use quando:", "Não use quando:", "Na Loja Aurora:"]
        for capitulo in CAPITULOS:
            for cartao in re.findall(r'<div class="box cartao">.*?</div>', capitulo.read_text(encoding="utf-8"), re.S):
                for campo in campos:
                    with self.subTest(capitulo=capitulo.name, cartao=cartao[:60]):
                        self.assertIn(campo, cartao)

    def test_marcadores_apontam_para_arquivos(self):
        for capitulo in CAPITULOS:
            pasta = RAIZ / "codigo" / capitulo.stem
            texto = capitulo.read_text(encoding="utf-8")
            for nome in re.findall(r"\{\{saida:([^}]+)\}\}", texto):
                with self.subTest(saida=nome):
                    self.assertTrue((pasta / "saidas" / f"{nome}.txt").exists())
            for caminho in re.findall(r"\{\{sql:([^}]+)\}\}", texto):
                with self.subTest(codigo=caminho):
                    self.assertTrue((pasta / caminho).exists())
