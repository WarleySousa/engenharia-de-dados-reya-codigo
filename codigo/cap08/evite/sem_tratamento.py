import requests

from codigo.cap08.servidor import Servidor

# Evite: sem verificar o código de resposta, sem espera e sem nova tentativa.
with Servidor([]) as servidor:
    try:
        registros = requests.get(f"{servidor.url}/api/instavel?id=ingenuo&falhas=1").json()["value"]
    except KeyError as erro:
        print("O programa quebrou com um erro que não diz a causa real:", repr(erro))
    print("O que a API tinha respondido, na verdade:",
          requests.get(f"{servidor.url}/api/fora").status_code, "(erro do servidor)")
