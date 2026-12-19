"""A seção 'Fontes e leituras' cobre os 18 capítulos e só traz endereços https."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = RAIZ / "texto" / "bibliografia.html"


@unittest.skipUnless(ARQUIVO.exists(), "o texto do livro não está neste pacote")
class TestBibliografia(unittest.TestCase):
    def setUp(self):
        self.html = ARQUIVO.read_text(encoding="utf-8")

    def test_todos_os_capitulos_aparecem(self):
        achados = {int(n) for n in re.findall(r"<span>Capítulo (\d+)</span>", self.html)}
        self.assertEqual(achados, set(range(1, 19)))

    def test_todo_endereco_e_https(self):
        enderecos = re.findall(r'href="([^"]+)"', self.html)
        self.assertGreater(len(enderecos), 150)
        ruins = [e for e in enderecos if not e.startswith("https://")]
        self.assertEqual(ruins, [])

    def test_sem_travessoes(self):
        self.assertNotRegex(self.html, "[\u2013\u2014]")

    def test_entra_no_sumario_e_no_livro(self):
        build = (RAIZ / "build.py").read_text(encoding="utf-8")
        self.assertIn('href="#bibliografia"', build)
        self.assertIn("bibliografia.html", build)


if __name__ == "__main__":
    unittest.main()
