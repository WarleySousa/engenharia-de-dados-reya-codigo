"""Gera os dados fictícios da Loja Aurora.

Uso:  python codigo/comum/gerar_dados.py [pasta_de_destino]
A mesma semente produz sempre os mesmos arquivos.
"""
import csv
import random
import sys
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

NOMES = ["Ana", "Bruno", "Cecília", "Danilo", "Elisa", "Fábio", "Gabriela", "Heitor",
         "Íris", "João", "Lara", "Márcio", "Natália", "Otávio", "Paula", "Rafael",
         "Sônia", "Tiago", "Vânia", "Yuri"]
SOBRENOMES = ["Almeida", "Barbosa", "Cardoso", "Dias", "Esteves", "Falcão", "Gonçalves",
              "Lima", "Moraes", "Nogueira", "Peixoto", "Queiroz", "Rezende", "Sampaio",
              "Teixeira"]
CIDADES = [("São Paulo", "SP"), ("Campinas", "SP"), ("Belo Horizonte", "MG"),
           ("Uberlândia", "MG"), ("Rio de Janeiro", "RJ"), ("Curitiba", "PR"),
           ("Florianópolis", "SC"), ("Porto Alegre", "RS"), ("Salvador", "BA"),
           ("Recife", "PE"), ("Fortaleza", "CE"), ("Goiânia", "GO")]
CATALOGO = {
    "Casa": ["Luminária", "Almofada", "Cortina", "Tapete", "Relógio de parede",
             "Vaso", "Espelho", "Manta", "Cabideiro", "Porta-retrato"],
    "Cozinha": ["Cafeteira", "Panela", "Faca do chef", "Liquidificador", "Chaleira",
                "Frigideira", "Balança", "Jogo de copos", "Escorredor", "Tábua"],
    "Escritório": ["Cadeira", "Mesa", "Caderno", "Caneta", "Organizador",
                   "Suporte de notebook", "Grampeador", "Agenda", "Quadro branco", "Mochila"],
    "Eletrônicos": ["Fone de ouvido", "Teclado", "Mouse", "Webcam", "Caixa de som",
                    "Carregador", "Monitor", "Microfone", "Roteador", "Pen drive"],
    "Lazer": ["Bola", "Bicicleta", "Barraca", "Garrafa térmica", "Quebra-cabeça",
              "Violão", "Patins", "Raquete", "Jogo de tabuleiro", "Rede de descanso"],
}
INICIO = date(2026, 1, 1)
DIAS = (date(2026, 6, 30) - INICIO).days + 1
SEM_CIDADE = 5
SEM_PEDIDO = 10


def _sem_acento(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def _gravar(caminho, cabecalho, linhas):
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def gerar(destino: Path, semente: int = 42) -> None:
    sorteio = random.Random(semente)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)

    clientes = []
    for i in range(1, 201):
        nome, sobrenome = sorteio.choice(NOMES), sorteio.choice(SOBRENOMES)
        cidade, uf = sorteio.choice(CIDADES)
        email = f"{_sem_acento(nome)}.{_sem_acento(sobrenome)}{i}@example.com"
        criado = date(2025, 1, 1) + timedelta(days=sorteio.randrange(365))
        clientes.append([i, f"{nome} {sobrenome}", email, cidade, uf, criado.isoformat()])
    for cliente in sorteio.sample(clientes, SEM_CIDADE):
        cliente[3] = ""

    produtos, precos = [], {}
    nomes = [(categoria, nome) for categoria, lista in CATALOGO.items() for nome in lista]
    for i, (categoria, nome) in enumerate(nomes, start=1):
        centavos = sorteio.randrange(1500, 90000)
        precos[i] = f"{centavos // 100}.{centavos % 100:02d}"
        produtos.append([i, nome, categoria, precos[i]])

    ids = [c[0] for c in clientes]
    compradores = sorted(set(ids) - set(sorteio.sample(ids, SEM_PEDIDO)))
    donos = compradores + [sorteio.choice(compradores) for _ in range(2000 - len(compradores))]
    sorteio.shuffle(donos)
    momentos = sorted(
        datetime.combine(INICIO, datetime.min.time())
        + timedelta(days=sorteio.randrange(DIAS), seconds=sorteio.randrange(86400))
        for _ in donos
    )

    pedidos, itens = [], []
    for i, (cliente, momento) in enumerate(zip(donos, momentos), start=1):
        status = sorteio.choices(["pago", "cancelado", "pendente"], weights=[85, 8, 7])[0]
        pedidos.append([i, cliente, momento.strftime("%Y-%m-%d %H:%M:%S"), status])
        for produto in sorteio.sample(range(1, 51), sorteio.randint(1, 4)):
            itens.append([i, produto, sorteio.randint(1, 3), precos[produto]])

    _gravar(destino / "clientes.csv",
            ["id_cliente", "nome", "email", "cidade", "uf", "criado_em"], clientes)
    _gravar(destino / "produtos.csv", ["id_produto", "nome", "categoria", "preco"], produtos)
    _gravar(destino / "pedidos.csv", ["id_pedido", "id_cliente", "data_pedido", "status"], pedidos)
    _gravar(destino / "itens_pedido.csv",
            ["id_pedido", "id_produto", "quantidade", "preco_unitario"], itens)


if __name__ == "__main__":
    pasta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "dados"
    gerar(pasta)
    print(f"Dados gerados em {pasta}")
