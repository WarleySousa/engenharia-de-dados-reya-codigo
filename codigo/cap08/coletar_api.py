"""Coleta de uma API que devolve JSON, com tentativas e espera crescente.

Uso (na pasta Livro):  python -m codigo.cap08.coletar_api
"""
import time

import requests


class ColetaFalhou(Exception):
    """A coleta não foi possível; a mensagem diz o motivo."""


def coletar_api(url: str, tentativas: int = 3, espera: float = 1.0, timeout: float = 10.0,
                avisar=print) -> list:
    ultimo = "sem resposta"
    for numero in range(1, tentativas + 1):
        try:
            resposta = requests.get(url, timeout=timeout)
        except (requests.ConnectionError, requests.Timeout) as erro:
            ultimo = f"falha de conexão ({type(erro).__name__})"
        else:
            if resposta.status_code < 400:
                dados = resposta.json()
                return dados["value"] if isinstance(dados, dict) and "value" in dados else dados
            if resposta.status_code < 500:        # erro do pedido: repetir não resolve
                raise ColetaFalhou(f"a API recusou o pedido (código {resposta.status_code})")
            ultimo = f"a API falhou (código {resposta.status_code})"
        if numero < tentativas:
            pausa = espera * 2 ** (numero - 1)
            avisar(f"tentativa {numero} falhou: {ultimo}; nova tentativa em {pausa:g}s")
            time.sleep(pausa)
    raise ColetaFalhou(f"desistimos depois de {tentativas} tentativas: {ultimo}")
