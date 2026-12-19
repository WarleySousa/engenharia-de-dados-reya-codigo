"""O Spark 4.3 não suporta Python 3.10: a imagem do livro precisa trazer 3.11 ou mais novo."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


class ImagemDoSpark(unittest.TestCase):
    def test_a_imagem_parte_de_um_python_suportado_pelo_spark_4_3(self):
        base = re.search(r"^FROM python:(\d+)\.(\d+)", ler("codigo/cap11/spark/Dockerfile"), re.M)
        self.assertIsNotNone(base, "o Dockerfile deve partir de uma imagem python:X.Y")
        self.assertGreaterEqual((int(base[1]), int(base[2])), (3, 11))

    def test_a_versao_do_spark_do_pip_e_a_do_livro(self):
        self.assertIn("pyspark==4.3.0", ler("codigo/cap11/spark/Dockerfile"))

    def test_os_capitulos_11_e_12_usam_a_imagem_do_livro(self):
        for arq in ("codigo/cap11/rodar.py", "codigo/cap12/roteiro.sh"):
            texto = ler(arq)
            self.assertIn("aurora-spark:4.3.0", texto, arq)
            self.assertNotIn("python3-ubuntu", texto, arq)
            self.assertNotIn("/opt/spark/bin", texto, arq)

    def test_o_livro_nao_manda_usar_a_imagem_com_python_3_10(self):
        arquivos = [a for a in ("texto/cap11.html", "texto/fim.html", "versoes.md", "pacote/versoes.md")
                    if (RAIZ / a).exists()]     # no pacote do código só existe o versoes.md
        self.assertTrue(arquivos)
        for arq in arquivos:
            texto = ler(arq)
            self.assertNotIn("com Python 3.10 dentro da imagem", texto, arq)
            self.assertNotIn("trazia o 3.10", texto, arq)
            self.assertNotIn("python3-ubuntu", texto, arq)


if __name__ == "__main__":
    unittest.main()
