from codigo.cap08.coletar_api import coletar_api
from codigo.cap08.servidor import Servidor

# O servidor local simula a API do Banco Central.
# A rota "instavel" falha duas vezes antes de responder.
with Servidor([]) as servidor:
    registros = coletar_api(f"{servidor.url}/api/instavel?id=demo&falhas=2", tentativas=3, espera=0.2)

cotacao = registros[0]
print("compra:", cotacao["cotacaoCompra"], " venda:", cotacao["cotacaoVenda"])
print("hora da cotação:", cotacao["dataHoraCotacao"][:19])
