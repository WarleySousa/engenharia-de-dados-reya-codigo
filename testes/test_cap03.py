"""Exige WSL com Ubuntu e Docker; sem isso os testes são pulados."""
import unittest
from pathlib import Path

from codigo.cap03.rodar import CAP, SAIDAS, linux, ha_docker, roteiro

PASTA = Path(__file__).resolve().parents[1].name


@unittest.skipUnless(ha_docker(), "WSL com Docker não disponível")
class Cap03NoLinux(unittest.TestCase):
    def test_as_saidas_gravadas_sao_as_de_agora(self):
        for nome, comando in roteiro():
            with self.subTest(nome=nome):
                obtido = linux(comando).rstrip().replace(PASTA, "Livro") + "\n"   # o nome da pasta muda de máquina para máquina
                self.assertEqual(obtido, (SAIDAS / f"{nome}.txt").read_text(encoding="utf-8"))

    def test_rotina_pode_rodar_duas_vezes(self):
        saida = linux('t=$(mktemp -d); mkdir $t/o; echo a > $t/o/a.csv; '
                      'bash codigo/cap03/rotina.sh $t/o $t/c; bash codigo/cap03/rotina.sh $t/o $t/c; '
                      'find $t/c -name "*.csv" | wc -l; rm -rf $t')
        self.assertEqual(saida.split(), ["1", "arquivos", "copiados", "1", "arquivos", "copiados", "1"])

    def test_rotina_para_se_a_origem_nao_existe(self):
        saida = linux('bash codigo/cap03/rotina.sh /nao/existe /tmp/x >/dev/null 2>&1; echo $?')
        self.assertNotEqual(saida.strip(), "0")

    def test_a_agenda_tem_sintaxe_valida(self):
        self.assertIn("ok", linux('crontab -n codigo/cap03/agenda.cron >/dev/null 2>&1 && echo ok'))

    def test_scripts_usam_fim_de_linha_do_linux(self):
        for arquivo in list(CAP.rglob("*.sh")) + [CAP / "compose.yaml", CAP / "agenda.cron"]:
            self.assertNotIn(b"\r", arquivo.read_bytes(), arquivo.name)


if __name__ == "__main__":
    unittest.main()
