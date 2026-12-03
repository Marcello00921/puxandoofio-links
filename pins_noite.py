"""02/12 noite · 12 pins próprios (1000×1500) para as 6 páginas de busca novas (Marcello, 02/12 20:22: «Tenta vender ML,
Shopee. De qualquer forma»). Cada pin: o termo da busca em letra grande, a foto do anúncio SEM edição num cartão
branco, o nº do achado, #publi e o rótulo de IA na própria imagem. Leva à página (nunca direto à loja: o pin aponta
para o nosso guia, onde o botão rel=sponsored leva ao anúncio).

Grava natal/pins/<slug>-n<N>.jpg (sobe no deploy junto com natal/) e
agrodoc/saida/canal/afiliado_01dez/pins_noite_02dez.csv (formato de upload em massa do Pinterest, igual ao
pins_natal.csv). NÃO entra no pins_natal.csv: o pin_dia.py publica dali sozinho, e publicar é do córtex.

Uso: python pins_noite.py            → baixa as fotos, desenha e grava
     python pins_noite.py --conferir → rc 1 se faltar imagem, tamanho ≠ 1000×1500, #publi ou link da página
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import _gerar as g
import natal as n

AQUI = Path(__file__).resolve().parent
PASTA = AQUI / "natal" / "pins"
CSV = AQUI.parents[2] / "saida" / "canal" / "afiliado_01dez" / "pins_noite_02dez.csv"
F = AQUI / "_fontes_natal"
NOVAS = ["presente-de-natal-para-namorado", "presente-de-natal-para-quem-tem-tudo", "presente-de-casa-nova",
         "presente-de-natal-para-crianca", "presente-de-natal-para-a-familia-toda", "presente-de-natal-para-avos"]
POR_PAGINA = 2
# foto do anúncio com estampa de personagem de terceiro (2bwrwEt: teia vermelha): fica na página, fora do pin
SEM_PIN = {"2bwrwEt"}
W, H = 1000, 1500
NOITE, NOITE2, CREME, FIO1, FIO2 = "#0d1326", "#1d2748", "#F3EEE3", "#ff6a3d", "#ffb347"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"


def fonte(nome, t):
    return ImageFont.truetype(str(F / nome), t)


def baixa(url: str) -> Image.Image:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return Image.open(io.BytesIO(r.read())).convert("RGB")


def quebra(draw, texto, f, largura):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if draw.textlength(t, font=f) <= largura:
            atual = t
        else:
            linhas.append(atual)
            atual = p
    return linhas + ([atual] if atual else [])


def desenha(termo: str, item: dict, foto: Image.Image) -> Image.Image:
    im = Image.new("RGB", (W, H), NOITE)
    d = ImageDraw.Draw(im)
    for y in range(0, 700):                           # luz azul no alto, como a página
        a = 1 - y / 700
        d.line([(0, y), (W, y)], fill=tuple(int(int(NOITE[i:i + 2], 16) * (1 - a * .6) + int(NOITE2[i:i + 2], 16) * a * .6)
                                             for i in (1, 3, 5)))
    m = 70
    # termo da busca: é o que a pessoa digitou, então é o maior texto do pin
    ft = fonte("bricolage-grotesque-800.woff2", 104)
    linhas = quebra(d, termo, ft, W - 2 * m)
    while len(linhas) > 4:
        ft = fonte("bricolage-grotesque-800.woff2", ft.size - 8)
        linhas = quebra(d, termo, ft, W - 2 * m)
    y = 96
    for li in linhas:
        d.text((m, y), li, font=ft, fill=CREME)
        y += int(ft.size * 1.02)
    # o fio (marca do canal) puxando até o nó
    d.line([(m, y + 34), (m + 300, y + 22), (m + 420, y + 40)], fill=FIO1, width=8, joint="curve")
    d.ellipse([m + 420, y + 24, m + 452, y + 56], outline=FIO2, width=7)
    y += 96
    # cartão branco com a foto do anúncio, sem edição (só redimensionada)
    lado = 620
    cx = (W - lado) // 2
    cartao = Image.new("RGB", (lado, lado), "white")
    f2 = foto.copy()
    f2.thumbnail((lado - 60, lado - 60), Image.LANCZOS)
    cartao.paste(f2, ((lado - f2.width) // 2, (lado - f2.height) // 2))
    masc = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(masc).rounded_rectangle([0, 0, lado, lado], 36, fill=255)
    im.paste(cartao, (cx, y), masc)
    # selo do nº do achado
    fn = fonte("bricolage-grotesque-800.woff2", 46)
    selo = f"nº {item['n']}"
    sw = int(d.textlength(selo, font=fn)) + 48
    d.rounded_rectangle([cx - 24, y - 26, cx - 24 + sw, y + 50], 38, fill=FIO2)
    d.text((cx, y - 22), selo, font=fn, fill=NOITE)
    y += lado + 40
    fp = fonte("atkinson-hyperlegible-700.woff2", 44)
    for li in quebra(d, item["titulo"], fp, W - 2 * m)[:2]:
        d.text((m, y), li, font=fp, fill=CREME)
        y += 54
    fc = fonte("bricolage-grotesque-800.woff2", 40)
    loja = "Mercado Livre" if "meli.la" in item["link"] else "Shopee"
    d.text((m, y + 18), f"Veja os {len(PAGINA_ITENS[termo])} achados no guia", font=fc, fill=FIO2)
    fr = fonte("atkinson-hyperlegible-400.woff2", 28)
    d.rectangle([0, H - 96, W, H], fill="#070b17")
    d.text((m, H - 78), f"#publi · link de afiliado ({loja}) · Feito com ajuda de IA", font=fr, fill="#d5d2cf")
    d.text((m, H - 42), "puxandoofio.pages.dev · Puxando o Fio", font=fr, fill="#aeb2c2")
    return im


PAGINA_ITENS = {}


def escolhidos():
    por = {b[0]: b for b in n.BUSCAS}
    for slug in NOVAS:
        b = por[slug]
        s_it, m_it = n.busca_itens(b)
        todos = m_it + s_it
        termo = b[1].split(":")[0]
        PAGINA_ITENS[termo] = todos
        for it in [p for p in todos if p.get("foto") and p.get("cod") not in SEM_PIN][:POR_PAGINA]:
            yield slug, termo, b, it


def escrever() -> dict:
    PASTA.mkdir(parents=True, exist_ok=True)
    linhas = []
    for slug, termo, b, it in escolhidos():
        nome = f"{slug}-n{it['n']}.jpg"
        desenha(termo, it, baixa(it["foto"])).save(PASTA / nome, "JPEG", quality=86, optimize=True, progressive=True)
        loja = "Shopee" if "s.shopee" in it["link"] else "Mercado Livre"
        linhas.append({"Title": f"{termo}: achado nº {it['n']}, {it['titulo']}"[:100],
                       "Media URL": f"{g.SITE}natal/pins/{nome}", "Pinterest board": "Presentes de Natal",
                       "Thumbnail": "",
                       "Description": (f"{b[3]} {it['para']} #publi · link de afiliado {'da' if loja == 'Shopee' else 'do'} "
                                       f"{loja} na página. {g.AVISO_IA}")[:500],
                       "Link": f"{g.SITE}natal/{slug}?o=pin#n{it['n']}", "Publish date": "",
                       "Keywords": f"{termo.lower()}, presente de natal, {loja.lower()}"})
    CSV.parent.mkdir(parents=True, exist_ok=True)
    with CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    return {"pins": len(linhas), "csv": str(CSV)}


def conferir() -> int:
    erros = []
    if not CSV.is_file():
        print("falta o csv")
        return 1
    rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
    if len(rows) != len(NOVAS) * POR_PAGINA:
        erros.append(f"{len(rows)} pins, esperado {len(NOVAS) * POR_PAGINA}")
    for r in rows:
        nome = r["Media URL"].rsplit("/", 1)[-1]
        f = PASTA / nome
        if not f.is_file():
            erros.append(f"falta {nome}")
        elif Image.open(f).size != (W, H):
            erros.append(f"{nome}: {Image.open(f).size}")
        if "#publi" not in r["Description"] or "IA" not in r["Description"]:
            erros.append(f"{nome}: sem #publi/IA")
        if not r["Link"].startswith(g.SITE + "natal/") or "meli.la" in r["Link"] or "shopee" in r["Link"]:
            erros.append(f"{nome}: link não é a página")
    print("\n".join(erros) or f"ok · {len(rows)} pins 1000×1500 com #publi, rótulo de IA e link para a página")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(conferir() if "--conferir" in sys.argv else print(escrever()))
