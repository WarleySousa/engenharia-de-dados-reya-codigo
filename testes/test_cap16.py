import csv
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from codigo.comum.gerar_dados import gerar


def ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pasta = Path(self.tmp.name)
        gerar(self.pasta)
        self.ultimo = max(datetime.fromisoformat(p["data_pedido"]) for p in ler(self.pasta / "pedidos.csv"))


class Vigia(Base):
    def verificar(self, **kw):
        from codigo.cap16.observar import verificar
        return verificar(self.pasta, agora=kw.get("agora", self.ultimo + timedelta(hours=2)))

    def reescrever(self, nome, linhas):
        with open(self.pasta / nome, "w", encoding="utf-8", newline="") as arquivo:
            saida = csv.DictWriter(arquivo, fieldnames=linhas[0].keys(), lineterminator="\n")
            saida.writeheader()
            saida.writerows(linhas)

    def test_carga_saudavel_nao_gera_alerta(self):
        self.assertEqual(self.verificar(), [])

    def test_acusa_carga_atrasada(self):
        alertas = self.verificar(agora=self.ultimo + timedelta(days=3))
        self.assertTrue(any(a.startswith("ATRASO") for a in alertas), alertas)

    def test_acusa_semana_com_volume_muito_baixo(self):
        corte = self.ultimo - timedelta(days=7)
        pedidos = ler(self.pasta / "pedidos.csv")
        recentes = [p for p in pedidos if datetime.fromisoformat(p["data_pedido"]) > corte]
        ficam = {p["id_pedido"] for p in recentes[-5:]}
        self.reescrever("pedidos.csv", [p for p in pedidos if p not in recentes or p["id_pedido"] in ficam])
        self.assertTrue(any(a.startswith("VOLUME") for a in self.verificar()))

    def test_acusa_total_que_nao_bate(self):
        itens = ler(self.pasta / "itens_pedido.csv")
        for item in itens[:200]:
            item["quantidade"] = str(int(item["quantidade"]) + 1)
        self.reescrever("itens_pedido.csv", itens)
        self.assertTrue(any(a.startswith("TOTAL") for a in self.verificar()))


class Pseudonimos(Base):
    CHAVE = "uma-chave-de-teste-com-mais-de-16"

    def rodar(self, chave=CHAVE, destino="saida.csv"):
        from codigo.cap16.pseudonimizar import pseudonimizar
        pseudonimizar(self.pasta / "clientes.csv", self.pasta / destino, chave)
        return ler(self.pasta / destino)

    def test_nenhum_nome_nem_email_sobrevive(self):
        self.rodar()
        texto = (self.pasta / "saida.csv").read_text(encoding="utf-8")
        for cliente in ler(self.pasta / "clientes.csv"):
            self.assertNotIn(cliente["email"], texto)
            self.assertNotIn(cliente["nome"], texto)

    def test_mesma_chave_repete_e_outra_chave_muda(self):
        a = self.rodar()
        self.assertEqual(a, self.rodar(destino="b.csv"))
        self.assertNotEqual(a, self.rodar(chave=self.CHAVE + "x", destino="c.csv"))
        self.assertEqual(len({l["pseudonimo"] for l in a}), 200)

    def test_o_codigo_guarda_128_bits_do_resultado(self):
        from codigo.cap16.pseudonimizar import codigo_de
        codigo = codigo_de("ana@exemplo.com", self.CHAVE)
        self.assertEqual(len(codigo), 32)          # 32 caracteres hexadecimais = 128 bits
        int(codigo, 16)

    def test_recusa_chave_ausente_ou_curta(self):
        for chave in (None, "", "curta"):
            with self.assertRaises(ValueError):
                self.rodar(chave=chave)

    def test_hash_sem_chave_e_revertido_por_quem_tem_a_lista(self):
        from codigo.cap16.evite.hash_sem_chave import reidentificar
        emails = [c["email"] for c in ler(self.pasta / "clientes.csv")]
        self.assertEqual(reidentificar(emails), (200, 200))


if __name__ == "__main__":
    unittest.main()
