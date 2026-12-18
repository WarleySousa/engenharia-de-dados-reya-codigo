import requests

from codigo.cap08.coletar_site import pode_coletar
from codigo.cap08.servidor import Servidor

with Servidor([]) as servidor:
    print(requests.get(f"{servidor.url}/robots.txt").text.strip())
    print()
    for caminho in ("/concorrente/", "/concorrente/privado/"):
        print(f"{caminho:<24} pode coletar? {pode_coletar(servidor.url + caminho)}")
