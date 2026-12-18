"""Servidor local para treinar coleta: uma API, uma API instável e um site fictício de concorrente.

Nada aqui acessa a internet nem um site de terceiros.
"""
import json
import threading
from decimal import ROUND_HALF_UP, Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

GRAVADO = Path(__file__).resolve().parent / "gravado" / "ptax_12-11-2026.json"
ROBOTS = "User-agent: *\nDisallow: /concorrente/privado/\n"


def formatar_preco(valor: Decimal) -> str:
    texto = f"{valor:,.2f}"                      # 1,234.56
    return "R$ " + texto.replace(",", "#").replace(".", ",").replace("#", ".")


def pagina_do_concorrente(produtos) -> str:
    """O concorrente cobra de 90% a 108% do nosso preço, e um produto está indisponível."""
    artigos = []
    for numero, (nome, preco) in enumerate(produtos, start=1):
        valor = (preco * (Decimal("0.90") + Decimal(numero % 7) * Decimal("0.03"))).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP)
        texto = "Indisponível" if numero == 13 else formatar_preco(valor)
        artigos.append(f'<article class="produto"><h2>{nome}</h2><span class="preco">{texto}</span></article>')
    return ("<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Casa Modelo</title></head>"
            "<body><h1>Casa Modelo (loja fictícia)</h1>" + "\n".join(artigos) + "</body></html>")


class Servidor:
    def __init__(self, produtos):
        self.produtos = list(produtos)
        self.contadores = {}
        self.chamadas = {}
        self._http = None

    def contagem(self, caminho):
        return self.chamadas.get(caminho, 0)

    def _tratador(self):
        servidor = self

        class Tratador(BaseHTTPRequestHandler):
            def log_message(self, *argumentos):
                pass

            def responder(self, codigo, corpo, tipo="application/json"):
                dados = corpo.encode("utf-8")
                self.send_response(codigo)
                self.send_header("Content-Type", f"{tipo}; charset=utf-8")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)

            def do_GET(self):
                caminho, _, consulta = self.path.partition("?")
                servidor.chamadas[caminho] = servidor.chamadas.get(caminho, 0) + 1
                parametros = dict(p.split("=") for p in consulta.split("&") if "=" in p)
                if caminho == "/api/ptax":
                    return self.responder(200, GRAVADO.read_text(encoding="utf-8"))
                if caminho == "/api/instavel":
                    chave = parametros.get("id", "x")
                    servidor.contadores[chave] = servidor.contadores.get(chave, 0) + 1
                    if servidor.contadores[chave] <= int(parametros.get("falhas", "1")):
                        return self.responder(503, json.dumps({"erro": "tente de novo"}))
                    return self.responder(200, GRAVADO.read_text(encoding="utf-8"))
                if caminho == "/api/fora":
                    return self.responder(500, json.dumps({"erro": "fora do ar"}))
                if caminho == "/robots.txt":
                    return self.responder(200, ROBOTS, "text/plain")
                if caminho == "/concorrente/":
                    return self.responder(200, pagina_do_concorrente(servidor.produtos), "text/html")
                if caminho == "/concorrente/quebrada/":
                    return self.responder(200, "<html><body><div>nova estrutura</div></body></html>", "text/html")
                if caminho == "/concorrente/privado/":
                    return self.responder(200, "<html><body>área privada</body></html>", "text/html")
                return self.responder(404, json.dumps({"erro": "não encontrado"}))

        return Tratador

    def iniciar(self):
        self._http = ThreadingHTTPServer(("127.0.0.1", 0), self._tratador())
        self.url = f"http://127.0.0.1:{self._http.server_address[1]}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def parar(self):
        self._http.shutdown()
        self._http.server_close()

    def __enter__(self):
        self.iniciar()
        return self

    def __exit__(self, *erro):
        self.parar()
