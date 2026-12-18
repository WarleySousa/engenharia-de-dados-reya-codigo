"""Os testes ao vivo exigem o Docker e as ferramentas do capítulo no WSL; a infraestrutura exige BQ_PROJETO."""
import os
import re
import subprocess
import unittest
from pathlib import Path

from codigo.cap10.rodar import _wsl, ha_docker

RAIZ = Path(__file__).resolve().parents[1]
CAP = RAIZ / "codigo" / "cap13"


class FluxoDeEntrega(unittest.TestCase):
    def test_o_ci_roda_o_mesmo_script_e_so_publica_depois_dos_testes(self):
        texto = (CAP / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("bash codigo/cap13/verificar.sh", texto)
        self.assertIn("needs: testar", texto)
        self.assertIn("contents: read", texto)


@unittest.skipUnless(ha_docker(), "WSL não disponível")
class PortaoDeQualidade(unittest.TestCase):
    def rodar(self, preparo):
        return _wsl(f'T=$(mktemp -d); cp -r codigo testes "$T/"; cd "$T"; {preparo} '
                    f'bash codigo/cap13/verificar.sh 2>&1; echo "SAIDA $?"; '
                    f'echo "PACOTES $(ls dist 2>/dev/null | wc -l)"; cd /; rm -rf "$T"')

    def test_com_os_testes_passando_gera_o_pacote(self):
        texto = self.rodar("")
        self.assertIn("SAIDA 0", texto)
        self.assertIn("PACOTES 1", texto)

    def test_um_teste_que_falha_impede_o_pacote(self):
        texto = self.rodar("sed -i 's/semente: int = 42/semente: int = 7/' codigo/comum/gerar_dados.py;")
        self.assertNotIn("SAIDA 0", texto)
        self.assertIn("PACOTES 0", texto)


@unittest.skipUnless(ha_docker() and os.environ.get("BQ_PROJETO"), "defina BQ_PROJETO")
class InfraestruturaEmCodigo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap13.rodar import infra
        cls.blocos = infra(os.environ["BQ_PROJETO"])

    def test_cria_um_recurso_e_o_segundo_plano_nao_muda_nada(self):
        self.assertIn("1 added, 0 changed, 0 destroyed", self.blocos["criar"])
        self.assertIn("No changes", self.blocos["conferir"])

    def test_mudar_o_codigo_muda_o_recurso(self):
        self.assertIn("0 added, 1 changed, 0 destroyed", self.blocos["mudar"])

    def test_destruir_nao_deixa_o_conjunto(self):
        self.assertIn("1 destroyed", self.blocos["destruir"])
        self.assertNotIn("loja_alertas", self.blocos["listar"])


@unittest.skipUnless(ha_docker(), "Docker no WSL não disponível")
class ConferenciaNoKubernetes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from codigo.cap13.rodar import kubernetes
        cls.blocos = kubernetes()

    def test_a_tarefa_confere_o_total(self):
        self.assertIn("TOTAL 4513155.41", self.blocos["certo"])
        self.assertIn("Complete", self.blocos["certo"])

    def test_total_errado_faz_a_tarefa_falhar(self):
        self.assertIn("Failed", self.blocos["errado"])
        self.assertNotIn("Complete", self.blocos["errado"])


if __name__ == "__main__":
    unittest.main()
