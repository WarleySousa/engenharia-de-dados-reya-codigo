"""Desenha os gráficos de exemplo do capítulo 15, com os números calculados no capítulo 5.

Uso (na pasta Livro):  python -m codigo.cap15.graficos
"""
import re
from calendar import monthrange
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
FONTES = RAIZ / "texto" / "fontes"
NOMES = ["jan", "fev", "mar", "abr", "mai", "jun"]
TINTA, APAGADO, GRADE, COR, ALERTA = "#1c1830", "#6b6680", "#e6e3ef", "#5b3fd6", "#a3293f"


def vendas_por_mes() -> list:
    texto = (RAIZ / "codigo/cap05/saidas/07_cte.txt").read_text(encoding="utf-8")
    achados = re.findall(r"2026-(\d\d)-01\s*\|\s*([\d.]+)", texto)
    return [(NOMES[int(mes) - 1], Decimal(valor)) for mes, valor in achados]


def media_por_dia(meses: list) -> list:
    return [(nome, (valor / monthrange(2026, NOMES.index(nome) + 1)[1]).quantize(Decimal("0.01"), ROUND_HALF_UP))
            for nome, valor in meses]


def alturas(valores: list, base: int, altura: int) -> list:
    """Altura de cada barra em pontos, para um eixo que começa em 'base'."""
    topo = float(max(valores)) * 1.12
    return [altura * (float(v) - base) / (topo - base) for v in valores]


def _fonte(nome, tamanho):
    try:
        return ImageFont.truetype(str(FONTES / f"FiraSans-{nome}.ttf"), tamanho)
    except OSError:                                     # sem as fontes do livro, usa a fonte padrão do Pillow
        return ImageFont.load_default(size=tamanho)


def _mil(valor):
    return f"{float(valor) / 1000:,.1f}".replace(".", ",")


def _desenhar(meses, base, titulo, subtitulo, destino, destaque=None, cor_titulo=TINTA):
    largura, altura_img = 1400, 800
    imagem = Image.new("RGB", (largura, altura_img), "white")
    d = ImageDraw.Draw(imagem)
    d.text((60, 40), titulo, font=_fonte("SemiBold", 44), fill=cor_titulo)
    d.text((60, 100), subtitulo, font=_fonte("Regular", 30), fill=APAGADO)
    esquerda, direita, chao, teto = 170, largura - 60, altura_img - 90, 200
    valores = [v for _, v in meses]
    topo = float(max(valores)) * 1.12
    passo = next(p for p in (10, 50, 100, 200, 500, 1_000, 5_000, 10_000, 50_000, 100_000, 200_000, 500_000)
                 if (topo - base) / p <= 5)
    valor = base
    while valor <= topo:                                # grade discreta, com números redondos
        y = chao - (chao - teto) * (valor - base) / (topo - base)
        d.line([(esquerda, y), (direita, y)], fill=GRADE, width=2)
        d.text((esquerda - 20, y), f"{valor / 1000:,.0f}".replace(",", "."), font=_fonte("Regular", 26),
               fill=APAGADO, anchor="rm")
        valor += passo
    vao = (direita - esquerda) / len(meses)
    for i, ((nome, valor), h) in enumerate(zip(meses, alturas(valores, base, chao - teto))):
        x = esquerda + vao * i + vao * 0.28
        cor = COR if destaque in (None, nome) else "#c3b8ee"
        d.rounded_rectangle([x, chao - h, x + vao * 0.44, chao], radius=8, fill=cor,
                            corners=(True, True, False, False))
        meio = x + vao * 0.22
        d.text((meio, chao - h - 12), _mil(valor), font=_fonte("SemiBold", 28), fill=TINTA, anchor="mb")
        d.text((meio, chao + 16), nome, font=_fonte("Regular", 28), fill=TINTA, anchor="ma")
    d.line([(esquerda, chao), (direita, chao)], fill=TINTA, width=3)
    imagem.save(destino)


def gerar_figuras(pasta: Path) -> list:
    pasta.mkdir(parents=True, exist_ok=True)
    meses = vendas_por_mes()
    _desenhar(meses, 650000, "Engana: fevereiro parece ter desabado",
              "Vendas pagas por mês, R$ mil. O eixo começa em 650 mil.", pasta / "eixo_cortado.png",
              cor_titulo=ALERTA)
    _desenhar(meses, 0, "Honesto: fevereiro vendeu 15% menos que janeiro",
              "Vendas pagas por mês em 2026, R$ mil", pasta / "eixo_zero.png", destaque="fev")
    _desenhar(media_por_dia(meses), 0, "Por dia, junho foi o melhor mês",
              "Média diária de vendas pagas em 2026, R$ mil", pasta / "media_diaria.png", destaque="jun")
    return ["eixo_cortado.png", "eixo_zero.png", "media_diaria.png"]


if __name__ == "__main__":
    for nome in gerar_figuras(RAIZ / "texto" / "fig"):
        print("gerado", nome)
