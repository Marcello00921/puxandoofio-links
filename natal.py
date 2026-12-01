"""01/12 · guias «presentes de Natal» da vitrine (Marcello, 01/12 ~08:52: «precisamos inundar a internet com nossos links»).

Gera natal/index.html + 10 guias natal/<slug>.html, indexáveis (ao contrário de p/, que é noindex), com os links ML de
produtos.json em status OK (matt_word=puxandoofio conferido pela rotina da vitrine), e os pins prontos para o Pinterest
(saida/canal/afiliado_01dez/pins_natal.csv, formato de upload em massa). Sem preço na página: ele muda e só o ML o
mostra. Sem nota, avaliação ou depoimento inventado. #publi + aviso de afiliado no topo de toda página.

Uso: python natal.py           → grava páginas, pins e sitemap (via _gerar.escrever_sitemap)
     python natal.py --conferir → rc 1 se faltar página, #publi, link meli.la ou entrada no sitemap
"""
import csv
import html
import json
import sys
from pathlib import Path

import _gerar as g

AQUI = Path(__file__).resolve().parent
PASTA = AQUI / "natal"
PINS = AQUI.parents[2] / "saida" / "canal" / "afiliado_01dez" / "pins_natal.csv"

# slug, título (h1/SEO), descrição (meta), parágrafo de abertura, códigos meli.la (só status OK)
GUIAS = [
    ("achadinhos-de-natal-mercado-livre", "Achadinhos de Natal no Mercado Livre",
     "Achadinhos de Natal no Mercado Livre: presentes simples e úteis, com foto real do anúncio e link direto.",
     "Presente que resolve: coisas pequenas e úteis que o canal já mostrou nos vídeos. O preço de hoje é o do Mercado Livre.",
     ["1TGv8Ad", "1JCnTgF", "1mH7zn2", "2ce9rap", "1qQ7uEq"]),
    ("presentes-de-natal-para-ele", "Presentes de Natal para ele",
     "Ideias de presente de Natal para homem: perfume, controle de videogame, ferramenta e acessório de moto.",
     "Para pai, marido, irmão ou amigo secreto: perfume, jogo, ferramenta e acessório de quem anda de moto.",
     ["1TGv8Ad", "26h1ykX", "2CZHkCm", "31yHAFH", "1Yi6fky", "2HaDjRs"]),
    ("presentes-de-natal-para-ela", "Presentes de Natal para ela",
     "Ideias de presente de Natal para mulher: perfume, tênis, panelas e decoração, com link direto do Mercado Livre.",
     "Para mãe, esposa, irmã ou amiga: perfume, tênis para caminhar, cozinha e decoração da casa.",
     ["1UfDpUm", "1JCnTgF", "1Hmbnbt", "1mH7zn2", "1cyXGyb"]),
    ("presentes-de-natal-gamer", "Presentes de Natal para gamer",
     "Presentes de Natal para quem joga: controle de PS5 e Xbox, mesa gamer, fone sem fio e caixa de som.",
     "Para quem passa o recesso jogando: controle novo, mesa, fone e som.",
     ["24ghTLF", "2CZHkCm", "28fu5FJ", "1qQ7uEq", "26uyPHY"]),
    ("presentes-de-natal-para-quem-tem-carro", "Presentes de Natal para quem tem carro",
     "Presentes de Natal para motorista: bomba de encher pneu portátil, câmera veicular, rádio Bluetooth e macaco.",
     "Para quem vive na estrada ou no aplicativo: o que evita sufoco no acostamento e deixa a viagem melhor.",
     ["2ce9rap", "2UbrVFa", "2HaDjRs", "1CJZpoH", "1Yi6fky"]),
    ("ferramentas-para-dar-de-presente", "Ferramentas para dar de presente no Natal",
     "Ferramentas para dar de presente no Natal: parafusadeira, kit sem fio, nível a laser, martelete e lavadora.",
     "Para quem faz tudo em casa: ferramenta é presente que se usa no dia seguinte.",
     ["31yHAFH", "1prjxKE", "31NxnbM", "2GJ81RE", "2XFq56p"]),
    ("presentes-de-natal-para-a-cozinha", "Presentes de Natal para a cozinha e a casa",
     "Presentes de Natal para a casa: jogo de panelas, panificadora, purificador de água e robô aspirador.",
     "Para casa nova ou casa que pede reforço: cozinha, água filtrada e limpeza sem esforço.",
     ["1Hmbnbt", "1oAh8DB", "2orRQUj", "2wesnnh", "1wKNYX1", "1cyXGyb"]),
    ("presentes-de-natal-fitness", "Presentes de Natal para quem treina",
     "Presentes de Natal fitness: tênis de academia, esteira dobrável, bicicleta ergométrica e fone de treino.",
     "Para quem vai começar o ano treinando: o que tira a desculpa do tempo e do clima.",
     ["1JCnTgF", "2GvvMze", "1hEudeT", "1qQ7uEq", "26uyPHY"]),
    ("presentes-de-natal-para-o-verao", "Presentes de Natal para curtir o verão",
     "Presentes de Natal para o verão: piscina inflável, caixa de som JBL, lavadora Kärcher e triciclo elétrico.",
     "O Natal no Brasil é no calor: piscina, som e o que deixa o quintal pronto para as férias.",
     ["2nmP3FC", "26uyPHY", "2AUhJLu", "2bwrwEt", "1mH7zn2"]),
    ("presentes-de-natal-tecnologia", "Presentes de Natal de tecnologia",
     "Presentes de Natal de tecnologia: tablet, celular 5G, caixa de som Bluetooth e impressora de tanque de tinta.",
     "Para quem quer trocar de aparelho ou montar o canto de estudo: tablet, celular, som e impressora.",
     ["1EecBV9", "1dMnXoH", "2LRrExA", "26uyPHY", "1KHbNSb"]),
]

ROTULO = ("<strong>#publi</strong> · Link de afiliado: o canal ganha comissão se você comprar, sem custo a mais "
          "para você. " + g.AVISO_IA)


def produtos() -> dict:
    d = json.loads((AQUI / "produtos.json").read_text(encoding="utf-8"))
    out = {}
    for p in d:
        cod = p["link"].rsplit("/", 1)[-1]
        if p.get("status") != "OK" or (cod in g.CURTO and g.CURTO[cod] is None):   # None = vetado pelo refutador
            continue
        curto = g.CURTO.get(cod)
        if isinstance(curto, (tuple, list)) and curto and isinstance(curto[0], str):
            p = dict(p, titulo=curto[0])          # título sem promessa do vendedor
        out[cod] = p
    return out


def _foto(p) -> str:
    try:
        return g.foto_320(p["foto"])
    except ValueError:
        return p["foto"]


def _cartao(p, e=html.escape) -> str:
    cod = p["link"].rsplit("/", 1)[-1]
    return (f'<li class="item"><a class="foto" href="{e(p["link"])}" data-cod="{e(cod)}" rel="{g.REL}">'
            f'<img src="{e(_foto(p))}" width="320" height="320" loading="lazy" decoding="async" alt="{e(p["titulo"])}"></a>'
            f'<h2>{e(p["titulo"])}</h2><p class="cat">{e(p["categoria"].capitalize())}</p>'
            f'<a class="botao" href="{e(p["link"])}" data-cod="{e(cod)}" rel="{g.REL}">Ver preço no Mercado Livre</a></li>')


def _pagina(titulo, desc, corpo, canon, jsonld, pag, e=html.escape) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="{g.REFERRER}">
<title>{e(titulo)} · Puxando o Fio</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<script type="application/ld+json">{jsonld}</script>
<style>{g.CSS}
.guia{{max-width:960px}}.guia ul.grade{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}}
.guia .item h2{{font-size:1rem;margin:8px 0 4px}}.guia .item .cat{{margin:0 0 8px;opacity:.75}}.guia .foto img{{width:100%;height:auto}}
.guia nav ul{{padding-left:1.1em}}</style>
</head>
<body>
<main class="guia">
{corpo}
  <footer><p>Fotos dos anúncios no Mercado Livre. O canal não testou cada item: a lista junta produtos que já apareceram
  nos vídeos e na vitrine do Puxando o Fio. Sem cookies e sem dado pessoal: a página só soma visitas e cliques num
  contador público (Abacus).</p></footer>
</main>
<script>{g.js_contador(g.NS, pag)}</script>
</body>
</html>
"""


def _outros(slug_atual, e=html.escape) -> str:
    lis = "".join(f'<li><a href="{s}.html">{e(t)}</a></li>' for s, t, *_ in GUIAS if s != slug_atual)
    return f'  <nav aria-label="Outros guias"><h2>Outros guias de Natal</h2><ul>{lis}</ul></nav>'


def escrever() -> dict:
    prod = produtos()
    PASTA.mkdir(exist_ok=True)
    e = html.escape
    faltou, pins = [], []
    for slug, titulo, desc, abre, cods in GUIAS:
        itens = [prod[c] for c in cods if c in prod]
        faltou += [f"{slug}:{c}" for c in cods if c not in prod]
        canon = f"{g.SITE}natal/{slug}.html"
        ld = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": titulo,
                         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["titulo"],
                                              "url": p["link"]} for i, p in enumerate(itens)]}, ensure_ascii=False)
        corpo = (f'  <header><h1>{e(titulo)}</h1><p><a href="./">Todos os guias de Natal</a> · '
                 f'<a href="../">Vitrine do Puxando o Fio</a></p></header>\n'
                 f'  <p class="aviso">{ROTULO}</p>\n  <p>{e(abre)}</p>\n'
                 f'  <ul class="grade">{"".join(_cartao(p) for p in itens)}</ul>\n{_outros(slug)}')
        (PASTA / f"{slug}.html").write_text(_pagina(titulo, desc, corpo, canon, ld, "natal-" + slug),
                                            encoding="utf-8", newline="\n")
        for p in itens:
            pins.append({"Title": f"{titulo}: {p['titulo']}"[:100], "Media URL": p["foto"],
                         "Pinterest board": "Presentes de Natal", "Thumbnail": "",
                         "Description": (f"{abre} #publi · link de afiliado do Mercado Livre. {g.AVISO_IA}")[:500],
                         "Link": canon, "Publish date": "", "Keywords": "presente de natal, achadinhos, mercado livre"})
    lis = "".join(f'<li><a href="{s}.html">{e(t)}</a> — {e(d)}</li>' for s, t, d, *_ in GUIAS)
    ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guias de presentes de Natal"},
                    ensure_ascii=False)
    corpo = (f'  <header><h1>Guias de presentes de Natal</h1><p><a href="../">Vitrine do Puxando o Fio</a></p></header>\n'
             f'  <p class="aviso">{ROTULO}</p>\n  <nav aria-label="Guias"><ul>{lis}</ul></nav>')
    (PASTA / "index.html").write_text(_pagina("Guias de presentes de Natal 2026", "10 guias de presentes de Natal com "
                                              "links do Mercado Livre: para ele, para ela, gamer, carro, ferramentas, "
                                              "cozinha, fitness, verão e tecnologia.", corpo, f"{g.SITE}natal/", ld,
                                              "natal-index"), encoding="utf-8", newline="\n")
    PINS.parent.mkdir(parents=True, exist_ok=True)
    with PINS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pins[0]))
        w.writeheader()
        w.writerows(pins)
    return {"guias": len(GUIAS), "pins": len(pins), "faltou": faltou, "sitemap_urls": g.escrever_sitemap()}


def conferir() -> int:
    erros = []
    sm = (AQUI / "sitemap.xml").read_text(encoding="utf-8")
    for slug, *_ in GUIAS:
        f = PASTA / f"{slug}.html"
        if not f.is_file():
            erros.append(f"falta {f.name}")
            continue
        t = f.read_text(encoding="utf-8")
        if "#publi" not in t or t.count("https://meli.la/") < 8 or "noindex" in t:
            erros.append(f"{slug}: sem #publi, < 4 produtos ou noindex")
        if f"natal/{slug}.html" not in sm:
            erros.append(f"{slug}: fora do sitemap")
    print("\n".join(erros) or f"ok · {len(GUIAS)} guias com #publi, links ML e no sitemap")
    return 1 if erros else 0


if __name__ == "__main__":
    if "--conferir" in sys.argv:
        sys.exit(conferir())
    print(json.dumps(escrever(), ensure_ascii=False))
