"""01/12 · guias «presentes de Natal» da vitrine (Marcello, 01/12 ~08:52: «precisamos inundar a internet com nossos links»).

Gera natal/index.html + 10 guias natal/<slug>.html, fora do Google quando têm link do ML (18/12), com os links ML de
produtos.json em status OK (matt_word=puxandoofio conferido pela rotina da vitrine), e os pins prontos para o Pinterest
(saida/canal/afiliado_01dez/pins_natal.csv, formato de upload em massa). Sem preço na página: ele muda e só o ML o
mostra. Sem nota, avaliação ou depoimento inventado. #publi + aviso de afiliado no topo de toda página.

Uso: python natal.py           → grava páginas, pins e sitemap (via _gerar.escrever_sitemap)
     python natal.py --conferir → rc 1 se faltar página, #publi, link meli.la ou entrada no sitemap
"""
import csv
import html
import json
import shutil
import sys
from pathlib import Path

import _gerar as g
import shopee as sp

AQUI = Path(__file__).resolve().parent
PASTA = AQUI / "natal"
PINS = AQUI.parents[2] / "saida" / "canal" / "afiliado_01dez" / "pins_natal.csv"
PINS_SP = PINS.with_name("pins_shopee.csv")
PINS_AMIGO = PINS.with_name("pins_amigo_secreto.csv")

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


def _ld(obj) -> str:
    """01/12 · JSON-LD dentro de <script>: json.dumps cru deixa um título com fecha-script quebrar a página.
    Angulo-abre, angulo-fecha e e-comercial viram escape JSON (barra, u, 4 hex); o parser devolve o mesmo texto."""
    # 02/12 · T&C Shopee 4.3(k): link de afiliado não vai como URL de item para indexar; o botão (rel=sponsored) fica
    if isinstance(obj, dict) and "itemListElement" in obj:
        obj = {**obj, "itemListElement": [{k: v for k, v in x.items() if k != "url"} for x in obj["itemListElement"]]}
    return (json.dumps(obj, ensure_ascii=False).replace(chr(60), chr(92) + "u003c").replace(chr(62), chr(92) + "u003e")
            .replace(chr(38), chr(92) + "u0026"))


def produtos() -> dict:
    d = json.loads((AQUI / "produtos.json").read_text(encoding="utf-8"))
    out = {}
    for p in d:
        cod = p["link"].rsplit("/", 1)[-1]
        if p.get("status") != "OK" or (cod in g.CURTO and g.CURTO[cod] is None):   # None = vetado pelo refutador
            continue
        curto = g.CURTO.get(cod)
        if not (isinstance(curto, (tuple, list)) and curto and isinstance(curto[0], str)):
            continue                              # 01/12 · sem título CURTO não entra (como o montar_itens); o bruto do vendedor não vai à página
        p = dict(p, titulo=curto[0])              # título sem promessa do vendedor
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
  <footer><p>Fotos dos anúncios no Mercado Livre e na Shopee. O canal não testou cada item: a lista junta produtos que já apareceram
  nos vídeos e na vitrine do Puxando o Fio. Sem cookies e sem dado pessoal: a página só soma visitas e cliques num
  contador público (Abacus).</p></footer>
</main>
<script>{g.js_contador(g.NS, pag)}</script>
</body>
</html>
"""


def _outros(slug_atual, e=html.escape) -> str:
    lis = "".join(f'<li><a href="{s}">{e(t)}</a></li>' for s, t, *_ in GUIAS if s != slug_atual)
    return f'  <nav aria-label="Outros guias"><h2>Outros guias de Natal</h2><ul>{lis}</ul></nav>'



# ── 01/12 ~10:45 · TEMA d1 «Fio noturno» (Marcello: «Natal 1, Guaita 1»), portado de saida/casa/paginas_pro_01dez/natal/_src/natal_pro.py.
#    Só o visual mudou; links, #publi, aviso, JSON-LD, canonical e contador (g.NS) seguem os de cima.
TEMA = "d1"
FONTES = AQUI / "_fontes_natal"
# Linha «para quem» de cada produto: uso do presente, sem promessa de desempenho nem número que o anúncio não dá.
PARA = {
    "1TGv8Ad": "Para quem gosta de variar o cheiro no dia a dia: três frascos no mesmo kit.",
    "1JCnTgF": "Para quem vai voltar para a academia em janeiro.",
    "1mH7zn2": "Para dar vida a um canto da sala sem precisar regar.",
    "2ce9rap": "Para calibrar o pneu em casa, sem depender do posto.",
    "1qQ7uEq": "Para treinar e correr com música, sem fio no caminho.",
    "26h1ykX": "Para quem usa perfume marcante à noite.",
    "2CZHkCm": "Para quem joga no Xbox ou no PC e precisa de um segundo controle.",
    "31yHAFH": "Para quem faz obra e montagem pesada: já vem com duas baterias.",
    "1Yi6fky": "Para piloto e garupa conversarem na estrada.",
    "2HaDjRs": "Para trocar o som original do carro e ouvir música do celular.",
    "1UfDpUm": "Para quem gosta de perfume doce e de presença.",
    "1Hmbnbt": "Para montar a cozinha nova, inclusive com fogão de indução.",
    "1cyXGyb": "Para a limpeza rápida do dia a dia, sem puxar fio pela casa.",
    "24ghTLF": "Para quem tem PS5 e joga acompanhado.",
    "28fu5FJ": "Para montar o canto de jogo ou de estudo.",
    "26uyPHY": "Para o churrasco e a beira da piscina: som grande, com alça.",
    "2UbrVFa": "Para registrar o que acontece na frente e atrás do carro.",
    "1CJZpoH": "Para trocar pneu na garagem com mais firmeza que o macaco do carro.",
    "1prjxKE": "Para quem está montando a caixa de ferramentas do zero.",
    "31NxnbM": "Para alinhar quadro, prateleira e azulejo sem errar o prumo.",
    "2GJ81RE": "Para furar concreto e quebrar reboco na reforma.",
    "2XFq56p": "Para lavar o carro, a calçada e o quintal em casa.",
    "1oAh8DB": "Para renovar as panelas do dia a dia de uma vez.",
    "2orRQUj": "Para fazer pão em casa: põe os ingredientes e a máquina cuida do resto.",
    "2wesnnh": "Para ter água filtrada e gelada sem galão.",
    "1wKNYX1": "Para a casa ficar varrida enquanto a família descansa.",
    "2GvvMze": "Para caminhar em casa e guardar o aparelho depois.",
    "1hEudeT": "Para pedalar forte em casa, com chuva ou com sol.",
    "2nmP3FC": "Para refrescar as crianças no quintal durante as férias.",
    "2AUhJLu": "Para deixar o quintal e o carro limpos antes das visitas.",
    "2bwrwEt": "Para a criançada brincar de drift no quintal.",
    "1EecBV9": "Para estudar, desenhar e ver série numa tela maior que a do celular.",
    "1dMnXoH": "Para o primeiro tablet da casa: vídeo, leitura e aula.",
    "2LRrExA": "Para quem precisa trocar de celular e quer bastante espaço.",
    "1KHbNSb": "Para imprimir trabalho de escola e documento gastando pouca tinta.",
    "1TfXDuo": "Para a família ver filme e jogo juntos numa tela de 50 polegadas 4K, com Roku TV.",
}

FIO_ONDA = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='120'%3E%3Cpath "
            "d='M10 0C20 20 0 40 10 60S20 100 10 120' fill='none' stroke='%23ff7d3f' stroke-width='3' "
            "stroke-linecap='round'/%3E%3C/svg%3E\")")

BASE = """
@font-face{font-family:"Bricolage";src:url(f/bricolage-grotesque-800.woff2) format("woff2");font-weight:800;font-display:swap}
@font-face{font-family:"Bricolage";src:url(f/bricolage-grotesque-600.woff2) format("woff2");font-weight:600;font-display:swap}
@font-face{font-family:"Atkinson";src:url(f/atkinson-hyperlegible-400.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Atkinson";src:url(f/atkinson-hyperlegible-700.woff2) format("woff2");font-weight:700;font-display:swap}
:root{--noite:#0d1326;--noite2:#1d2748;--creme:#F3EEE3;--fio1:#ff6a3d;--fio2:#ffb347;
--titulo:"Bricolage","Arial Narrow",Arial,sans-serif;--texto:"Atkinson",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:var(--texto);font-size:1.0625rem;line-height:1.5;background:var(--fundo);color:var(--tinta);overflow-x:hidden}
img{display:block;max-width:100%;height:auto}
a{color:inherit}
:focus-visible{outline:3px solid var(--foco);outline-offset:3px;border-radius:4px}
.pular{position:absolute;left:12px;top:-80px;z-index:20;padding:12px 16px;background:#ffb347;color:#0d1326;font-weight:700;border-radius:8px}
.pular:focus{top:8px}
a,button{touch-action:manipulation;-webkit-tap-highlight-color:rgba(255,179,71,.25)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.publi{margin:0;padding:9px 16px;font-size:.8125rem;line-height:1.4;text-align:center;background:var(--faixa);color:var(--faixa-tinta)}
.publi strong{color:var(--faixa-forte)}
.topo{display:flex;align-items:center;justify-content:space-between;gap:12px;max-width:var(--largura);margin:0 auto;padding:14px max(20px,env(safe-area-inset-right)) 14px max(20px,env(safe-area-inset-left))}
.marca{display:inline-flex;align-items:center;gap:10px;min-height:48px;font-family:var(--titulo);font-weight:800;font-size:1.15rem;letter-spacing:-.02em;text-decoration:none}
.marca svg{flex:none}
.topo nav a{display:inline-flex;align-items:center;min-height:48px;padding:0 4px;font-size:.95rem;text-underline-offset:4px}
main{max-width:var(--largura);margin:0 auto;padding:0 max(20px,env(safe-area-inset-right)) 56px max(20px,env(safe-area-inset-left))}
.abre{padding:6px 0 22px}
.abre h1{margin:0;font-family:var(--titulo);font-weight:800;font-size:clamp(2rem,8.8vw,4.5rem);line-height:1;letter-spacing:-.03em;text-wrap:balance}
.abre .lead{margin:12px 0 0;max-width:36em;font-size:1.06rem;line-height:1.4;color:var(--tinta2);text-wrap:pretty}
.abre .conta{display:none;margin:12px 0 0;font-size:.95rem;color:var(--tinta3)}
@media (min-width:700px){.abre{padding:18px 0 30px}.abre .lead{margin-top:18px;font-size:1.15rem}.abre .conta{display:block}}
.fio-h{display:block;width:min(100%,340px);height:22px;margin:12px 0 0;overflow:visible}
.fio-h path{fill:none;stroke:url(#gfio);stroke-width:4;stroke-linecap:round;stroke-dasharray:420;stroke-dashoffset:0}
.fio-h circle{fill:var(--fundo-no);stroke:var(--fio2);stroke-width:4}
.lista{list-style:none;margin:0;padding:0}
.item h2{margin:0;font-family:var(--titulo);font-weight:600;letter-spacing:-.015em;text-wrap:balance}
.item .para{margin:8px 0 0;color:var(--tinta2);text-wrap:pretty}
.item .vend{margin:8px 0 0;font-size:.95rem;font-weight:700;color:var(--tinta3)}
.foto{display:block;background:#fff;overflow:hidden}
.foto img{width:100%;height:100%;object-fit:contain}
.neutro{margin:10px 0 0;font-size:.95rem;color:var(--tinta2)}
.oferta{margin:12px 0 0}.oferta p{margin:0}
.oferta .preco{font-family:var(--titulo);font-weight:800;font-size:1.9rem;line-height:1.1;font-variant-numeric:tabular-nums}
.oferta .antes{font-size:.9rem;color:var(--tinta3)}.oferta .off{margin-left:8px;font-weight:700;color:var(--tinta)}
.oferta .frete{font-size:.9rem;font-weight:700}.oferta .quando{font-size:.8rem;color:var(--tinta3)}
.oferta+.neutro{display:none}
.botao{display:flex;align-items:center;justify-content:center;gap:8px;min-height:54px;margin:14px 0 0;padding:10px 18px;font-weight:700;font-size:1.05rem;line-height:1.2;text-align:center;text-decoration:none;background:var(--cta);color:var(--cta-tinta);border-radius:12px;transition:transform .12s ease}
.botao:hover{filter:brightness(1.08)}
.botao:active{transform:translateY(1px)}
.outros{margin:56px 0 0;padding:28px 0 0;border-top:1px solid var(--linha)}
.outros h2{margin:0 0 14px;font-family:var(--titulo);font-weight:800;font-size:1.5rem;letter-spacing:-.02em}
.outros ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.outros a{display:inline-flex;align-items:center;min-height:48px;padding:8px 16px;border:1.5px solid var(--linha-forte);border-radius:999px;text-decoration:none;font-size:.98rem}
.outros a:hover{background:var(--tinta);color:var(--fundo)}
.rodape{margin:40px 0 0;font-size:.85rem;line-height:1.5;color:var(--tinta3);max-width:60em}
.guias{list-style:none;margin:0;padding:0}
.guias a{text-decoration:none}
.guias h2{margin:0;font-family:var(--titulo);font-weight:800;letter-spacing:-.02em;line-height:1.08;text-wrap:balance}
.guias .desc{margin:8px 0 0;color:var(--tinta2);font-size:.98rem}
.guias .qtd{margin:10px 0 0;font-size:.9rem;font-weight:700;color:var(--tinta3)}
.tira{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
.tira img{aspect-ratio:1;object-fit:contain;background:#fff;width:100%;height:auto}
@keyframes puxa-h{from{stroke-dashoffset:420}to{stroke-dashoffset:0}}
@keyframes entra{from{opacity:0;transform:translateY(34px)}to{opacity:1;transform:none}}
@keyframes cresce{from{opacity:.2;transform:scale(.86)}to{opacity:1;transform:none}}
@keyframes surge{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:no-preference){
.fio-h path{animation:puxa-h .9s cubic-bezier(.2,.7,.2,1) .15s both}
.fio-h circle{transform-box:fill-box;transform-origin:center;animation:surge .3s ease-out .95s both}
}
@supports (animation-timeline:view()){@media (prefers-reduced-motion:no-preference){
.item:not(:first-child) .corpo,.guias li:nth-child(n+3) a{animation:entra linear both;animation-timeline:view();animation-range:entry 0% entry 70%}
.item:not(:first-child) .foto img{animation:cresce linear both;animation-timeline:view();animation-range:entry 0% entry 90%}
}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation:none!important;transition:none!important}}
"""

TEMAS = {
    # ── D1 · Fio noturno: a capa do canal virada página. Noite azul, foto do anúncio como janela acesa, e o fio
    #    laranja desce pela margem amarrando um presente no outro (ele se desenrola com a rolagem).
    "d1": """
:root{color-scheme:dark;--largura:1000px;--fundo:#0d1326;--fundo-no:#0d1326;--tinta:#F3EEE3;--tinta2:#d5d2cf;--tinta3:#aeb2c2;--linha:#2a3457;--linha-forte:#5b668c;
--faixa:#070b17;--faixa-tinta:#d5d2cf;--faixa-forte:#ffb347;--foco:#ffb347;--cta:linear-gradient(100deg,#ff6a3d,#ffb347);--cta-tinta:#0d1326}
body{background:radial-gradient(120% 60% at 50% 0,#1d2748 0,#0d1326 70%) no-repeat #0d1326;background-size:100% 1100px}
.lista{position:relative;padding:8px 0 0 34px}
.lista::before{content:"";position:absolute;left:2px;top:0;bottom:0;width:20px;background:__ONDA__ repeat-y}
.item{position:relative;padding:0 0 52px}
.item:last-child{padding-bottom:8px}
.item::before{content:"";position:absolute;left:-30px;top:26px;width:16px;height:16px;border-radius:50%;background:#0d1326;border:3.5px solid #ffb347}
.foto{aspect-ratio:16/11;border-radius:20px;padding:12px;box-shadow:0 18px 50px -18px rgba(0,0,0,.8)}
.item .corpo{padding:18px 2px 0}
.item h2{font-size:1.5rem;line-height:1.12}
.loja{margin:40px 0 6px;font-size:1.6rem}.loja-sub{margin:0 0 22px;color:var(--tinta3);max-width:60ch}
@media (min-width:860px){.item.sem-foto{grid-template-columns:1fr}}
@media (min-width:860px){
.lista{padding-left:64px}.lista::before{left:14px}.item::before{left:-48px;top:50%;margin-top:-8px}
.item{display:grid;grid-template-columns:400px 1fr;gap:44px;align-items:center;padding-bottom:64px}
.item .corpo{padding:0}.item h2{font-size:2rem}.botao{display:inline-flex;min-width:320px}
}
/* 02/12 20:28 · CLIQUE no celular (medido no ar a 390×844: 0 botão na 1ª tela, o 1º em 1.096 px, cada achado com
   ~550 px = um por tela). Abaixo de 860 px o achado vira linha: foto 112 px à esquerda, título e botão à direita
   (~230 px), e o 1º botão entra na 1ª tela. */
@media (max-width:859px){
.abre{padding-bottom:10px}.abre h1{font-size:clamp(1.7rem,7.2vw,4.5rem);line-height:1.04}.abre .lead{font-size:.98rem}
.fio-h{margin-top:8px;height:16px}
.loja{margin:18px 0 4px;font-size:1.25rem}.loja-sub{margin:0 0 12px;font-size:.82rem;line-height:1.4}
.lista{padding-left:26px}.lista::before{left:-2px}
.item{display:grid;grid-template-columns:112px 1fr;gap:0 14px;align-items:start;padding:0 0 24px}
.item::before{left:-24px;top:46px;width:12px;height:12px;border-width:3px}
.foto{aspect-ratio:1;border-radius:14px;padding:6px;box-shadow:none}
.item .corpo{padding:0}
.item h2{font-size:1.06rem;line-height:1.2}
.item .para{margin-top:4px;font-size:.9rem;line-height:1.35}
.item .vend,.item .neutro{margin-top:4px;font-size:.8rem}
.item .oferta{margin-top:6px}.item .oferta .preco{font-size:1.3rem}
.item .botao{min-height:46px;margin-top:8px;padding:8px 12px;font-size:.95rem;border-radius:10px}
}
/* 02/12 · no 1440×900 o título de 4,5rem empurrava o 1º botão para 866–905 px (fora da tela): título menor e foto de 300 px */
@media (min-width:860px){
.abre h1{font-size:clamp(2.4rem,4.2vw,3.4rem)}.abre{padding:10px 0 14px}.loja{margin-top:18px}.loja-sub{margin-bottom:16px}
.item{grid-template-columns:300px 1fr;gap:36px;padding-bottom:44px}
}
.guias{display:grid;gap:18px}
.guias a{display:grid;grid-template-columns:1fr;gap:16px;padding:16px;border-radius:20px;background:#141c38;border:1px solid #2a3457}
.guias a:hover{border-color:#ffb347}
.guias .tira{border-radius:12px;overflow:hidden}
.guias h2{font-size:1.5rem}
@media (min-width:760px){.guias{grid-template-columns:1fr 1fr}}
@supports (animation-timeline:view()){@media (prefers-reduced-motion:no-preference){
.lista::before{animation:desenrola linear both;animation-timeline:view();animation-range:cover 0% cover 100%}
@keyframes desenrola{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 12% 0)}}
}}
""".replace("__ONDA__", FIO_ONDA),
    # ── D2 · Etiqueta de presente: cada produto é uma etiqueta de papel pendurada no fio (o varal). Claro, quente,
    #    cara de embrulho feito em casa; o laranja fica só no fio.
    "d2": """
:root{color-scheme:light;--largura:1120px;--fundo:#F3EEE3;--fundo-no:#F3EEE3;--tinta:#0d1326;--tinta2:#333a52;--tinta3:#565c70;--linha:#d8cfbc;--linha-forte:#0d1326;
--faixa:#0d1326;--faixa-tinta:#e9e4da;--faixa-forte:#ffb347;--foco:#0d1326;--cta:#0d1326;--cta-tinta:#F3EEE3}
.lista{display:grid;grid-template-columns:1fr;gap:66px 28px;padding:40px 0 0}
.item{position:relative;display:flex;filter:drop-shadow(0 14px 18px rgba(60,44,20,.16))}
.item::before{content:"";position:absolute;z-index:2;left:50%;top:-40px;width:3px;height:58px;margin-left:-1.5px;background:linear-gradient(#ff6a3d,#ffb347);border-radius:2px}
.item::after{content:"";position:absolute;left:-14px;right:-14px;top:-42px;height:3px;background:linear-gradient(90deg,#ff6a3d,#ffb347)}
.etq{position:relative;display:flex;flex-direction:column;width:100%;padding:44px 18px 18px;background:#fffdf8;clip-path:polygon(34px 0,calc(100% - 34px) 0,100% 34px,100% 100%,0 100%,0 34px)}
.etq::before{content:"";position:absolute;left:50%;top:10px;width:18px;height:18px;margin-left:-9px;border-radius:50%;background:#F3EEE3;box-shadow:inset 0 0 0 2px #cbbfa6}
.foto{aspect-ratio:1;padding:6px}
.item .corpo{display:flex;flex-direction:column;flex:1;padding:14px 2px 0}
.item h2{font-size:1.4rem;line-height:1.14}
.item .botao{margin-top:auto;border-radius:10px}
.item .neutro,.item .oferta{margin-bottom:14px}
@media (min-width:700px){.lista{grid-template-columns:1fr 1fr}}
@media (min-width:1040px){.lista{grid-template-columns:repeat(3,1fr)}}
.guias{display:grid;gap:66px 28px;padding:40px 0 0}
.guias li{position:relative;display:flex;filter:drop-shadow(0 14px 18px rgba(60,44,20,.16))}
.guias li::before{content:"";position:absolute;z-index:2;left:50%;top:-40px;width:3px;height:58px;margin-left:-1.5px;background:linear-gradient(#ff6a3d,#ffb347);border-radius:2px}
.guias li::after{content:"";position:absolute;left:-14px;right:-14px;top:-42px;height:3px;background:linear-gradient(90deg,#ff6a3d,#ffb347)}
.guias a{position:relative;display:block;width:100%;padding:44px 18px 22px;background:#fffdf8;clip-path:polygon(34px 0,calc(100% - 34px) 0,100% 34px,100% 100%,0 100%,0 34px)}
.guias a::before{content:"";position:absolute;left:50%;top:10px;width:18px;height:18px;margin-left:-9px;border-radius:50%;background:#F3EEE3;box-shadow:inset 0 0 0 2px #cbbfa6}
.guias h2{margin-top:16px;font-size:1.55rem}
@media (min-width:700px){.guias{grid-template-columns:1fr 1fr}}
@media (min-width:1040px){.guias{grid-template-columns:repeat(3,1fr)}}
@keyframes balanca{0%{transform:rotate(2.4deg)}45%{transform:rotate(-1.2deg)}75%{transform:rotate(.5deg)}100%{transform:none}}
@media (prefers-reduced-motion:no-preference){
.lista .item,.guias li{transform-origin:50% -40px;animation:balanca 1.5s ease-in-out both}
.lista .item:nth-child(2n),.guias li:nth-child(2n){animation-delay:.12s;animation-direction:normal}
.lista .item:nth-child(3n),.guias li:nth-child(3n){animation-delay:.22s}
}
""",
    # ── D3 · Catálogo: vitrine de loja, densa, para quem quer comparar rápido. Trilho de guias fixo no topo,
    #    primeiro item em destaque, grade de 2 colunas já no celular, botão laranja em todo cartão.
    "d3": """
:root{color-scheme:light;--largura:1160px;--fundo:#FAF7F0;--fundo-no:#0d1326;--tinta:#0d1326;--tinta2:#333a52;--tinta3:#565c70;--linha:#e2d9c6;--linha-forte:#0d1326;
--faixa:#070b17;--faixa-tinta:#d5d2cf;--faixa-forte:#ffb347;--foco:#0d1326;--cta:linear-gradient(100deg,#ff6a3d,#ffb347);--cta-tinta:#0d1326}
.capa{background:radial-gradient(120% 140% at 20% 0,#1d2748 0,#0d1326 70%);color:#F3EEE3;--tinta2:#d5d2cf;--tinta3:#aeb2c2;--foco:#ffb347}
.capa .abre{max-width:var(--largura);margin:0 auto;padding:10px 20px 34px}
.capa .abre h1{font-size:clamp(2rem,8.4vw,3.6rem)}
html{scroll-padding-top:76px}
.trilho{position:sticky;top:0;z-index:5;background:#FAF7F0;border-bottom:1px solid var(--linha)}
.trilho ul{list-style:none;display:flex;gap:8px;max-width:var(--largura);margin:0 auto;padding:8px 20px;overflow-x:auto;scrollbar-width:none}
.trilho ul::-webkit-scrollbar{display:none}
.trilho a{display:inline-flex;align-items:center;min-height:44px;padding:6px 14px;border:1.5px solid #b9ae95;border-radius:999px;white-space:nowrap;text-decoration:none;font-size:.92rem;background:#fff}
.trilho a[aria-current]{background:#0d1326;border-color:#0d1326;color:#F3EEE3;font-weight:700}
main{padding-top:22px}
.lista{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.item{display:flex;flex-direction:column;background:#fff;border:1px solid var(--linha);border-radius:10px;overflow:hidden}
.foto{aspect-ratio:1;padding:8px}
.item .corpo{display:flex;flex-direction:column;flex:1;padding:10px 12px 12px;border-top:1px solid var(--linha)}
.item h2{font-family:var(--texto);font-weight:700;font-size:1rem;line-height:1.25;letter-spacing:0}
.item .para{font-size:.9rem;line-height:1.35}
.item .vend{font-size:.82rem}
.item .neutro{font-size:.85rem;margin:8px 0 10px}
.item .oferta{margin:8px 0 10px}.item .oferta .preco{font-size:1.45rem}
.item .botao{margin-top:auto;min-height:48px;padding:8px 10px;font-size:.98rem;border-radius:8px}
.item:first-child{grid-column:1/-1}
.item:first-child .foto{aspect-ratio:16/10}
.item:first-child h2{font-family:var(--titulo);font-weight:800;font-size:1.5rem;letter-spacing:-.02em;line-height:1.1}
.item:first-child .para{font-size:1rem}
@media (min-width:700px){
.lista{grid-template-columns:repeat(3,1fr);gap:16px}
.item:first-child{flex-direction:row}.item:first-child .foto{flex:0 0 46%;aspect-ratio:4/3}
.item:first-child .corpo{border-top:0;border-left:1px solid var(--linha);padding:26px;justify-content:center}
.item:first-child h2{font-size:2.1rem}.item:first-child .botao{margin-top:18px;align-self:flex-start;min-width:300px;min-height:54px}
}
@media (min-width:1040px){.lista{grid-template-columns:repeat(4,1fr)}}
.guias{display:grid;grid-template-columns:1fr;gap:12px}
.guias a{display:block;background:#fff;border:1px solid var(--linha);border-radius:10px;overflow:hidden}
.guias a:hover{border-color:#0d1326}
.guias .txt{padding:14px 14px 16px}
.guias h2{font-size:1.3rem}
.guias .tira{border-bottom:1px solid var(--linha);gap:1px;background:var(--linha)}
@media (min-width:640px){.guias{grid-template-columns:1fr 1fr;gap:16px}}
@media (min-width:1040px){.guias{grid-template-columns:repeat(3,1fr)}}
""",
}

GRAD = ('<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute"><defs><linearGradient id="gfio" '
        'x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff6a3d"/><stop offset="1" stop-color="#ffb347"/>'
        '</linearGradient></defs></svg>')
NO = ('<svg width="30" height="22" viewBox="0 0 30 22" aria-hidden="true" focusable="false"><path d="M1 13C7 4 12 20 19 11" '
      'fill="none" stroke="url(#gfio)" stroke-width="3.5" stroke-linecap="round"/><circle cx="23.5" cy="10" r="4.2" '
      'fill="none" stroke="#ffb347" stroke-width="3.5"/></svg>')
FIO_H = ('<svg class="fio-h" viewBox="0 0 340 22" aria-hidden="true" focusable="false"><path d="M2 14C60 2 96 22 158 11S262 4 318 12"/>'
         '<circle cx="328" cy="12" r="6"/></svg>')
SIZES = {"d1": "(min-width:860px) 400px, 86vw", "d2": "(min-width:1040px) 330px, (min-width:700px) 44vw, 88vw",
         "d3": "(min-width:1040px) 270px, (min-width:700px) 31vw, 46vw"}
SIZES_1 = {"d3": "(min-width:700px) 500px, 92vw"}        # o destaque do catálogo é maior que os outros cartões


def _t_img(p, d, primeiro, e=html.escape) -> str:
    grande = p["foto"]
    try:
        srcset = f' srcset="{e(g.foto_320(grande))} 320w, {e(grande)} 500w" sizes="{(SIZES_1.get(d) if primeiro else None) or SIZES[d]}"'
    except ValueError:
        srcset = ""
    carga = 'fetchpriority="high"' if primeiro else 'loading="lazy"'
    return f'<img src="{e(grande)}"{srcset} width="500" height="500" {carga} decoding="async" alt="{e(p["titulo"])}">'


def _t_preco(cod, est) -> str:
    return g._t_preco(cod, est) if (est.get("precos") or {}).get(cod) else '<p class="neutro">Preço e frete de hoje no Mercado Livre</p>'


def _t_item(p, d, n, est, e=html.escape) -> str:
    cod = p["link"].rsplit("/", 1)[-1]
    v = (est.get("vendidos") or {}).get(cod)
    vend = f'<p class="vend">{g.vendidos_txt(v)} no Mercado Livre</p>' if v else ""
    rotulo = ('Ver preço<span class="sr"> no Mercado Livre</span>' if d == "d3" and n else "Ver preço no Mercado Livre")
    miolo = (f'<a class="foto" href="{e(p["link"])}" data-cod="{e(cod)}" rel="{g.REL}" tabindex="-1" aria-hidden="true">'
             f'{_t_img(p, d, n == 0)}</a><div class="corpo"><h2>{e(p["titulo"])}</h2><p class="para">{e(PARA[cod])}</p>{vend}'
             f'{_t_preco(cod, est)}<a class="botao" href="{e(p["link"])}" data-cod="{e(cod)}" rel="{g.REL}">{rotulo}</a></div>')
    if d == "d2":
        miolo = f'<div class="etq">{miolo}</div>'
    return f'<li class="item">{miolo}</li>'


def _t_topo(d, e=html.escape) -> str:
    return (f'<header class="topo"><a class="marca" href="../" translate="no">{NO}Puxando o Fio</a>'
            f'<nav aria-label="Guias de Natal"><a href="./">Todos os guias</a></nav></header>')


def _t_trilho(slug) -> str:
    e = html.escape
    lis = "".join(f'<li><a href="{s}"{" aria-current=" + chr(34) + "page" + chr(34) if s == slug else ""}>'
                  f'{e(t.replace("Presentes de Natal ", "").replace(" no Natal", "").replace(" no Mercado Livre", "").strip().capitalize())}</a></li>'
                  for s, t, *_ in GUIAS)
    return f'<nav class="trilho" aria-label="Trocar de guia"><ul>{lis}</ul></nav>'


# 🔴 18/12 · página com link do ML não fica aberta ao Google. O ML proíbe divulgar link de afiliado em buscador, «seja por SEO ou
# anúncio», o clique de buscador não paga e a conta pode ser suspensa (Termos 30228 §1.3.1, FAQ 42521; achado do canal-afiliado).
# De 01/12 a 18/12 este gerador EXIGIA a página indexável. O raciocínio que enganou: «inundar a internet com nossos links»
# vale para todo canal. As páginas só de Shopee seguem indexáveis.
ROBOTS = '<meta name="robots" content="noindex">'


def fora_do_google(h: str) -> str:
    if "meli.la/" not in h or ROBOTS in h:
        return h
    i = h.index('<meta name="viewport"')
    f = h.index(">", i) + 1
    return h[:f] + "\n" + ROBOTS + h[f:]


def _t_pagina(*a, **k) -> str:
    return fora_do_google(_t_pagina_crua(*a, **k))


def _t_pagina_crua(*a, **k) -> str:
    """Toda página de Natal leva o canal «natal» nos links da Shopee (17/12)."""
    return sp.marcar(_t_pagina_html(*a, **k), "natal")


def _t_pagina_html(d, titulo, desc, canon, jsonld, pag, abre_html, corpo, slug=None, e=html.escape) -> str:
    cor = "#0d1326" if d != "d2" else "#F3EEE3"
    cabeca = f'{_t_topo(d)}<section class="abre">{abre_html}{FIO_H}</section>'
    if d == "d3":
        topo_html = f'<div class="capa">{cabeca}</div>{_t_trilho(slug) if slug else ""}<main id="conteudo">'
    else:
        topo_html = cabeca.replace('<section class="abre">', '<main id="conteudo"><section class="abre">', 1)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="{g.REFERRER}">
<meta name="theme-color" content="{cor}">
<title>{e(titulo)} · Puxando o Fio</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<link rel="preload" href="f/bricolage-grotesque-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="f/atkinson-hyperlegible-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://http2.mlstatic.com">
<script type="application/ld+json">{jsonld}</script>
<style>{BASE}{TEMAS[d]}</style>
</head>
<body>
{GRAD}
<a class="pular" href="#conteudo">Pular para os presentes</a>
<p class="publi">{ROTULO}</p>
{topo_html}
{corpo}
  <footer class="rodape"><p>Fotos dos anúncios no Mercado Livre e na Shopee. O canal não testou cada item: a lista junta produtos que já apareceram
  nos vídeos e na vitrine do Puxando o Fio. Sem cookies e sem dado pessoal: a página só soma visitas e cliques num
  contador público (Abacus).</p></footer>
</main>
<script>{g.js_contador(g.NS, pag)}</script>
</body>
</html>
"""


def _sp_item(p, e=html.escape) -> str:
    """Mesmo .item do d1; a foto (se o portal deu) e o botão levam ao link de afiliado da Shopee."""
    a = f'href="{e(p["link"])}" data-cod="{e(p["id"])}" rel="{g.REL}"'
    foto = (f'<a class="foto" {a} tabindex="-1" aria-hidden="true"><img src="{e(p["foto"])}" width="500" height="500" '
            f'loading="lazy" decoding="async" alt="{e(p["titulo"])}"></a>' if p.get("foto") else "")
    return (f'<li class="item{"" if foto else " sem-foto"}">{foto}<div class="corpo"><h2>{e(p["titulo"])}</h2>'
            f'<p class="para">{e(p["para"])}</p><p class="neutro">Preço e frete de hoje na Shopee</p>'
            f'<a class="botao" {a}>Ver preço na Shopee</a></div></li>')


def _sp_secao(slug, e=html.escape) -> str:
    itens = sp.do_guia(slug)
    if not itens:
        return ""
    return (f'<section aria-labelledby="sp-{slug}"><h2 class="loja" id="sp-{slug}">Também na Shopee</h2>'
            f'<p class="loja-sub"><strong>#publi</strong> · {e(sp.DECLARACAO)}</p>'
            f'<ul class="lista">{"".join(_sp_item(p) for p in itens)}</ul></section>\n')


# 01/12 · E2E do afiliado (agrodoc saida/canal/afiliado_01dez/E2E.md, métodos 1 e 2): UMA página serve de destino da
# bio do TikTok («achado nº N» dito no carrossel) e de página de busca («amigo secreto até 50 reais»). Só Shopee: clique
# barato, cookie de 7 dias e preço de amigo secreto. Entra só o que custava até TETO em 01/12 (shopee.PRECO_0112).
AMIGO = ("amigo-secreto-ate-50-reais", "Amigo secreto até R$ 50: achados da Shopee",
         "Presentes de amigo secreto até R$ 50 na Shopee: fone sem fio, garrafa térmica, jogo de chaves e kit de "
         "cozinha, numerados, com foto do anúncio e link direto.",
         "Viu um achado no TikTok do Puxando o Fio? Procure o número dele aqui. Todos custavam até R$ 50 quando a lista "
         "foi feita; o preço de hoje é o que a Shopee mostrar.")
TETO = 50.0


def amigo_itens() -> list:
    return sorted((p for p in sp.itens() if p.get("preco_0112") and p["preco_0112"] <= TETO), key=lambda p: p["n"])


def _reais(v: float) -> str:
    return f"R$ {v:.2f}".replace(".", ",")


def _amigo_item(p, primeiro=False, e=html.escape) -> str:
    a = f'href="{e(p["link"])}" data-cod="{e(p["id"])}" rel="{g.REL}"'
    carga = 'fetchpriority="high"' if primeiro else 'loading="lazy"'
    foto = (f'<a class="foto" {a} tabindex="-1" aria-hidden="true"><img src="{e(p["foto"])}" width="500" height="500" '
            f'{carga} decoding="async" alt="{e(p["titulo"])}"></a>' if p.get("foto") else "")
    return (f'<li class="item{"" if foto else " sem-foto"}" id="n{p["n"]}">{foto}<div class="corpo">'
            f'<h2>Achado nº {p["n"]} · {e(p["titulo"])}</h2><p class="para">{e(p["para"])}</p>'
            + (f'<p class="neutro">Custava {_reais(p["preco_0112"])} em {sp.LEITURA_PRECO[:5]}; preço e frete de hoje na Shopee</p>'
               if p.get("preco_0112") else '<p class="neutro">Preço e frete de hoje na Shopee</p>') +
            f'<a class="botao" {a}>Ver o nº {p["n"]} na Shopee</a></div></li>')


def escrever_amigo(d=TEMA) -> dict:
    slug, titulo, desc, abre = AMIGO
    itens = amigo_itens()
    canon = f"{g.SITE}natal/{slug}"
    ld = _ld({"@context": "https://schema.org", "@type": "ItemList", "name": titulo,
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Achado nº {p['n']}: {p['titulo']}",
                                   "url": p["link"]} for i, p in enumerate(itens)]})
    e = html.escape
    abre_html = (f'<h1>{e(titulo)}</h1><p class="lead">{e(abre)}</p>'
                 f'<p class="conta">{len(itens)} achados numerados, com a foto do anúncio e link direto</p>')
    corpo = (f'<section aria-labelledby="sp-amigo"><h2 class="loja" id="sp-amigo">Achados numerados da Shopee</h2>'
             f'<p class="loja-sub"><strong>#publi</strong> · {e(sp.DECLARACAO)}</p>'
             f'<ul class="lista">{"".join(_amigo_item(p, n == 0) for n, p in enumerate(itens))}</ul></section>\n'
             f'{_t_outros(slug)}')
    (PASTA / f"{slug}.html").write_text(_t_pagina(d, titulo, desc, canon, ld, "natal-" + slug, abre_html, corpo),
                                        encoding="utf-8", newline="\n")
    pins = [{"Title": f"Amigo secreto até R$ 50: achado nº {p['n']}, {p['titulo']}"[:100], "Media URL": p["foto"],
             "Pinterest board": "Amigo secreto até R$ 50", "Thumbnail": "",
             "Description": (f"{p['para']} #publi · link de afiliado da Shopee. {sp.DECLARACAO}")[:500],
             "Link": f"{canon}?o=pin#n{p['n']}", "Publish date": "", "Keywords": "amigo secreto, presente barato, shopee"}
            for p in itens if p.get("foto")]
    if pins:
        with PINS_AMIGO.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(pins[0]))
            w.writeheader()
            w.writerows(pins)
    return {"amigo": len(itens), "numeros": [p["n"] for p in itens], "pins_amigo": len(pins)}


# 01/12 ~21:40 · páginas de BUSCA (E2E.md método 2; Marcello, 01/12: «Foca em vender pelo ML, Shopee ... Tem que
# vender !!»). Mesmo molde numerado da AMIGO, para as buscas de pico de dezembro. Número do achado é GLOBAL e estável:
# Shopee nº 1–10 = shopee.numero(id); ML nº 11+ = ML_NUM (o mesmo produto tem o mesmo nº em toda página, no pin e no
# carrossel). Página com teto de preço só leva o que tem preço LIDO com data: a Shopee (PRECO_0112, card do portal em
# 01/12). O ML não entra em página de preço: o preço do ML só se lê pela API com token (vitrine_precos.py, sem token
# hoje) e raspar a página é proibido (Termos §12); afirmar «até R$ X» sem leitura seria oferta enganosa (CDC 37).
ML_NUM = {"26h1ykX": 11, "1TGv8Ad": 12, "31yHAFH": 13, "2HaDjRs": 14, "2UbrVFa": 15, "2ce9rap": 16, "1CJZpoH": 17,
          "31NxnbM": 18, "1UfDpUm": 21, "1Hmbnbt": 22, "1cyXGyb": 23, "2wesnnh": 24, "2orRQUj": 25, "1mH7zn2": 26,
          # 02/12 · as 6 páginas de busca da noite (nº novos a partir de 27; nenhum reaproveita nº já usado)
          "24ghTLF": 27, "2CZHkCm": 28, "1Yi6fky": 29, "1qQ7uEq": 30, "1oAh8DB": 31, "1wKNYX1": 32, "2bwrwEt": 33,
          "2nmP3FC": 34, "1dMnXoH": 35, "1TfXDuo": 36, "26uyPHY": 37, "2AUhJLu": 38, "1JCnTgF": 39}
# slug, título, descrição, abertura, teto (R$ ou None), ids Shopee (None = todos até o teto), códigos ML
BUSCAS = [
    ("amigo-secreto-ate-30-reais", "Amigo secreto até R$ 30: achados da Shopee",
     "Presentes de amigo secreto até R$ 30 na Shopee: fone sem fio, jogo de chaves e kit de cozinha, numerados, com "
     "foto do anúncio e link direto.",
     "Presente de amigo secreto com teto baixo: todos custavam até R$ 30 quando a lista foi feita. O preço de hoje é o "
     "que a Shopee mostrar.", 30.0, None, []),
    ("amigo-secreto-ate-100-reais", "Amigo secreto até R$ 100: achados da Shopee",
     "Presentes de amigo secreto até R$ 100 na Shopee: parafusadeira, fone sem fio, garrafa térmica, macaquinho fitness "
     "e kit de cozinha, numerados, com link direto.",
     "Para o amigo secreto da firma ou da família com teto de R$ 100: todos custavam até esse valor quando a lista foi "
     "feita. O preço de hoje é o que a Shopee mostrar.", 100.0, None, []),
    ("presente-de-natal-para-pai", "Presente de Natal para pai: achados no Mercado Livre e na Shopee",
     "Ideias de presente de Natal para pai: perfume, parafusadeira, jogo de chaves, rádio e câmera para o carro, "
     "numerados, com foto do anúncio e link direto.",
     "Para o pai que mexe no carro, monta tudo em casa ou só quer um perfume novo. Cada achado tem número, foto do "
     "anúncio e o link da loja.", None, ["sp04", "sp02", "sp10", "sp01"],
     ["26h1ykX", "1TGv8Ad", "31yHAFH", "2HaDjRs", "2UbrVFa", "2ce9rap", "1CJZpoH", "31NxnbM"]),
    ("presente-de-natal-para-mae", "Presente de Natal para mãe: achados no Mercado Livre e na Shopee",
     "Ideias de presente de Natal para mãe: perfume, panelas, aspirador sem fio, purificador de água e kit de cozinha, "
     "numerados, com foto do anúncio e link direto.",
     "Para a mãe que cozinha, cuida da casa ou merece um perfume. Cada achado tem número, foto do anúncio e o link da "
     "loja.", None, ["sp08", "sp03", "sp07", "sp05"],
     ["1UfDpUm", "1Hmbnbt", "1cyXGyb", "2wesnnh", "2orRQUj", "1mH7zn2"]),
    # 02/12 noite · 6 buscas de dezembro com sugestão REAL do Google (suggestqueries, 02/12 20:2x; prova em
    # saida/casa/lista_02dez/BUSCAS_02dez.json). Cada uma com produtos e ângulo próprios, não troca de palavra.
    # Ordem: o que a busca promete primeiro, e dentro disso a comissão maior (ranking da skill afiliado-ml).
    ("presente-de-natal-para-namorado", "Presente de Natal para namorado: perfume, jogo e moto",
     "Ideias de presente de Natal para namorado: perfume marcante, kit de body splash, controle de PS5 ou Xbox, fone "
     "de treino e intercomunicador de capacete, numerados, com link direto.",
     "Para o namorado que joga, treina, anda de moto ou só quer cheirar bem no réveillon. Cada achado tem número, foto do "
     "anúncio e o link da loja.", None, ["sp01"],
     ["1TGv8Ad", "26h1ykX", "24ghTLF", "2CZHkCm", "1Yi6fky", "1qQ7uEq"]),
    ("presente-de-natal-para-quem-tem-tudo", "Presente de Natal para quem tem tudo: o útil que ninguém compra para si",
     "O que dar de presente de Natal para quem tem tudo: bomba de ar para pneu, nível a laser, câmera veicular, "
     "jogo de chaves e garrafa térmica, numerados, com link direto.",
     "Quem tem tudo quase nunca tem o objeto útil que adia comprar: a bomba de pneu, o nível para o quadro torto, a "
     "câmera do carro. A lista é disso.", None, ["sp04", "sp07"],
     ["2ce9rap", "1mH7zn2", "31NxnbM", "2UbrVFa", "1CJZpoH"]),
    ("presente-de-casa-nova", "Presente de casa nova: cozinha, água e o primeiro quadro na parede",
     "Ideias de presente de casa nova para casal ou amiga: jogo de panelas, purificador de água, robô aspirador, "
     "parafusadeira, nível a laser e utensílios de silicone, numerados.",
     "A casa nova sempre pede três coisas na primeira semana: panela, água filtrada e ferramenta para montar móvel e "
     "pendurar quadro. Cada achado tem número, foto do anúncio e o link da loja.", None, ["sp02", "sp08", "sp03"],
     ["1mH7zn2", "1Hmbnbt", "1oAh8DB", "2wesnnh", "1wKNYX1", "31NxnbM"]),
    ("presente-de-natal-para-crianca", "Presente de Natal para criança: férias no quintal e na tela",
     "Ideias de presente de Natal para criança: triciclo elétrico de drift, piscina inflável de 2.400 litros, tablet "
     "Lenovo e controle de PS5, numerados, com foto do anúncio e link direto.",
     "As férias começam junto com o Natal: brinquedo para gastar energia no quintal, piscina para o calor e uma tela "
     "para os dias de chuva. Confira no anúncio a idade e o peso indicados pelo fabricante.", None, [],
     ["2bwrwEt", "2nmP3FC", "1dMnXoH", "24ghTLF"]),
    ("presente-de-natal-para-a-familia-toda", "Presente de Natal para a família toda: um presente só, todo mundo usa",
     "Presente de Natal para a família toda: Smart TV 50 polegadas, caixa de som JBL Boombox, piscina inflável, robô "
     "aspirador, panificadora e lavadora Kärcher, numerados.",
     "Quando a família junta o dinheiro para um presente só, vale o que todo mundo usa: a TV da sala, o som do churrasco, "
     "a piscina do quintal. Cada achado tem número, foto do anúncio e o link da loja.", None, [],
     ["1TfXDuo", "26uyPHY", "2nmP3FC", "1wKNYX1", "2orRQUj", "2AUhJLu"]),
    ("presente-de-natal-para-avos", "Presente de Natal para avós: conforto sem complicação",
     "Ideias de presente de Natal para avó e avô: purificador de água, aspirador sem fio, panificadora, tablet de "
     "10 polegadas, planta artificial que não precisa regar e garrafa térmica, numerados.",
     "Para avó e avô, presente bom é o que tira esforço do dia: água gelada sem galão, aspirador leve sem fio, pão "
     "feito pela máquina. Cada achado tem número, foto do anúncio e o link da loja.", None, ["sp07"],
     ["2wesnnh", "1cyXGyb", "2orRQUj", "1dMnXoH", "1mH7zn2"]),
]
PINS_BUSCA = PINS.with_name("pins_busca.csv")


def busca_itens(b) -> tuple[list, list]:
    """(Shopee, ML) de uma página de busca, cada item com o nº global em p['n']."""
    _s, _t, _d, _a, teto, ids, cods = b
    sps = sp.itens()
    if ids is None:
        s_it = sorted((p for p in sps if p.get("preco_0112") and p["preco_0112"] <= teto), key=lambda p: p["n"])
    else:
        por = {p["id"]: p for p in sps}
        s_it = [por[i] for i in ids if i in por]   # 02/12 · a ordem da lista é a do assunto, não a do nº
    prod = produtos()
    m_it = [dict(prod[c], n=ML_NUM[c], cod=c, para=PARA[c]) for c in cods if c in prod and c in PARA]
    return s_it, m_it


def _ml_item(p, primeiro=False, e=html.escape) -> str:
    a = f'href="{e(p["link"])}" data-cod="{e(p["cod"])}" rel="{g.REL}"'
    carga = 'fetchpriority="high"' if primeiro else 'loading="lazy"'
    return (f'<li class="item" id="n{p["n"]}"><a class="foto" {a} tabindex="-1" aria-hidden="true">'
            f'<img src="{e(p["foto"])}" width="500" height="500" {carga} decoding="async" alt="{e(p["titulo"])}"></a>'
            f'<div class="corpo"><h2>Achado nº {p["n"]} · {e(p["titulo"])}</h2><p class="para">{e(p["para"])}</p>'
            f'<p class="neutro">Preço e frete de hoje no Mercado Livre</p>'
            f'<a class="botao" {a}>Ver o nº {p["n"]} no Mercado Livre</a></div></li>')


def escrever_buscas(d=TEMA) -> dict:
    e, pins, feitas = html.escape, [], {}
    for b in BUSCAS:
        slug, titulo, desc, abre, teto, _ids, _cods = b
        s_it, m_it = busca_itens(b)
        canon = f"{g.SITE}natal/{slug}"
        todos = m_it + s_it          # 02/12 · Mercado Livre primeiro: é o assunto da página e a meta da noite
        ld = _ld({"@context": "https://schema.org", "@type": "ItemList", "name": titulo,
                  "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Achado nº {p['n']}: {p['titulo']}",
                                       "url": p["link"]} for i, p in enumerate(todos)]})
        abre_html = (f'<h1>{e(titulo)}</h1><p class="lead">{e(abre)}</p>'
                     f'<p class="conta">{len(todos)} achados numerados, com a foto do anúncio e link direto</p>')
        corpo = ""
        if m_it:
            corpo += (f'<section aria-labelledby="ml-{slug}"><h2 class="loja" id="ml-{slug}">No Mercado Livre</h2>'
                      f'<p class="loja-sub"><strong>#publi</strong> · Link de afiliado do Mercado Livre: se você comprar, '
                      f'o canal recebe comissão e o preço para você é o mesmo. Preço, frete e estoque são os do anúncio.</p>'
                      f'<ul class="lista">{"".join(_ml_item(p, n == 0) for n, p in enumerate(m_it))}</ul></section>\n')
        if s_it:
            corpo += (f'<section aria-labelledby="sp-{slug}"><h2 class="loja" id="sp-{slug}">Na Shopee</h2>'
                      f'<p class="loja-sub"><strong>#publi</strong> · {e(sp.DECLARACAO)}</p>'
                      f'<ul class="lista">{"".join(_amigo_item(p, not m_it and n == 0) for n, p in enumerate(s_it))}</ul></section>\n')
        corpo += _t_outros(slug)
        (PASTA / f"{slug}.html").write_text(_t_pagina(d, titulo, desc, canon, ld, "natal-" + slug, abre_html, corpo),
                                            encoding="utf-8", newline="\n")
        quadro = titulo.split(":")[0]
        for p in todos:
            if not p.get("foto"):
                continue
            loja = "Shopee" if "s.shopee" in p["link"] else "Mercado Livre"
            pins.append({"Title": f"{quadro}: achado nº {p['n']}, {p['titulo']}"[:100], "Media URL": p["foto"],
                         "Pinterest board": quadro, "Thumbnail": "",
                         "Description": (f"{p['para']} #publi · link de afiliado {'da' if loja == 'Shopee' else 'do'} {loja}. "
                                         f"{sp.DECLARACAO if loja == 'Shopee' else g.AVISO_IA}")[:500],
                         "Link": f"{canon}?o=pin#n{p['n']}", "Publish date": "",
                         "Keywords": f"{quadro.lower()}, presente de natal, {loja.lower()}"})
        feitas[slug] = {"shopee": [p["n"] for p in s_it], "ml": [p["n"] for p in m_it]}
    if pins:
        with PINS_BUSCA.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(pins[0]))
            w.writeheader()
            w.writerows(pins)
    return {"buscas": feitas, "pins_busca": len(pins)}


def _t_outros(slug, e=html.escape) -> str:
    lis = "".join(f'<li><a href="{s}">{e(t)}</a></li>' for s, t, *_ in [AMIGO] + BUSCAS + GUIAS if s != slug)
    return f'<nav class="outros" aria-label="Outros guias"><h2>Outros guias de Natal</h2><ul>{lis}</ul></nav>'


def escrever() -> dict:
    prod, est, e = produtos(), g.ler_estado(), html.escape
    PASTA.mkdir(exist_ok=True)
    (PASTA / "f").mkdir(exist_ok=True)
    for f in FONTES.glob("*.woff2"):
        shutil.copyfile(f, PASTA / "f" / f.name)
    d = TEMA
    falta = [c for *_x, cods in GUIAS for c in cods if c in prod and c not in PARA]
    if falta:
        raise SystemExit(f"sem linha «para quem»: {sorted(set(falta))}")
    faltou, pins = [], []
    for slug, titulo, desc, abre, cods in GUIAS:
        itens = [prod[c] for c in cods if c in prod]
        faltou += [f"{slug}:{c}" for c in cods if c not in prod]
        canon = f"{g.SITE}natal/{slug}"
        ld = _ld({"@context": "https://schema.org", "@type": "ItemList", "name": titulo,
                         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["titulo"],
                                              "url": p["link"]} for i, p in enumerate(itens + sp.do_guia(slug))]})
        abre_html = (f'<h1>{e(titulo)}</h1><p class="lead">{e(abre)}</p>'
                     f'<p class="conta">{len(itens)} presentes, com a foto do anúncio e link direto</p>')
        corpo = (f'<ul class="lista">{"".join(_t_item(p, d, n, est) for n, p in enumerate(itens))}</ul>\n'
                 f'{_sp_secao(slug)}{_t_outros(slug)}')
        (PASTA / f"{slug}.html").write_text(_t_pagina(d, titulo, desc, canon, ld, "natal-" + slug, abre_html, corpo, slug),
                                            encoding="utf-8", newline="\n")
        for p in itens:
            pins.append({"Title": f"{titulo}: {p['titulo']}"[:100], "Media URL": p["foto"],
                         "Pinterest board": "Presentes de Natal", "Thumbnail": "",
                         "Description": (f"{abre} #publi · link de afiliado do Mercado Livre. {g.AVISO_IA}")[:500],
                         "Link": canon, "Publish date": "", "Keywords": "presente de natal, achadinhos, mercado livre"})
    cartoes = []
    for n, (slug, titulo, desc, _abre, cods) in enumerate(GUIAS):
        itens = [prod[c] for c in cods if c in prod]
        carga = 'fetchpriority="high"' if n == 0 else 'loading="lazy"'
        tira = "".join(f'<img src="{e(g.foto_320(p["foto"]))}" width="320" height="320" {carga} decoding="async" alt="">'
                       for p in itens[:3])
        txt = f'<h2>{e(titulo)}</h2><p class="desc">{e(desc)}</p><p class="qtd">{len(itens)} presentes</p>'
        cartoes.append(f'<li><a href="{slug}"><div class="tira">{tira}</div>{txt}</a></li>')
    ld = _ld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guias de presentes de Natal"})
    abre_html = ('<h1>Guias de presentes de Natal</h1><p class="lead">Listas curtas, separadas por quem vai ganhar. '
                 'Cada presente tem a foto do anúncio e o link direto para o Mercado Livre ou a Shopee.</p>')
    am = amigo_itens()
    tira = "".join(f'<img src="{e(p["foto"])}" width="320" height="320" loading="lazy" decoding="async" alt="">'
                   for p in am[:3] if p.get("foto"))
    cartoes.insert(0, f'<li><a href="{AMIGO[0]}"><div class="tira">{tira}</div><h2>{e(AMIGO[1])}</h2>'
                      f'<p class="desc">{e(AMIGO[2])}</p><p class="qtd">{len(am)} achados numerados</p></a></li>')
    for k, b in enumerate(BUSCAS):
        s_it, m_it = busca_itens(b)
        tira = "".join(f'<img src="{e(p["foto"])}" width="320" height="320" loading="lazy" decoding="async" alt="">'
                       for p in (s_it + m_it)[:3] if p.get("foto"))
        cartoes.insert(1 + k, f'<li><a href="{b[0]}"><div class="tira">{tira}</div><h2>{e(b[1])}</h2>'
                              f'<p class="desc">{e(b[2])}</p><p class="qtd">{len(s_it) + len(m_it)} achados numerados</p></a></li>')
    corpo = f'<ul class="guias">{"".join(cartoes)}</ul>'
    (PASTA / "index.html").write_text(
        _t_pagina(d, "Guias de presentes de Natal 2026", f"{len(GUIAS) + len(BUSCAS) + 1} guias de presentes de Natal com links do Mercado Livre e da Shopee: "
                  "pai, mãe, namorado, avós, criança, família, casa nova, amigo secreto e quem tem tudo.",
                  f"{g.SITE}natal/", ld, "natal-index", abre_html, corpo), encoding="utf-8", newline="\n")
    pins_sp = []
    for p in sp.itens():
        if not p.get("foto"):
            continue
        canon = f"{g.SITE}natal/{p['guias'][0]}"
        pins_sp.append({"Title": f"Presente de Natal na Shopee: {p['titulo']}"[:100], "Media URL": p["foto"],
                        "Pinterest board": "Presentes de Natal", "Thumbnail": "",
                        "Description": (f"{p['para']} #publi · link de afiliado da Shopee. {sp.DECLARACAO}")[:500],
                        "Link": canon, "Publish date": "", "Keywords": "presente de natal, achadinhos, shopee"})
    PINS.parent.mkdir(parents=True, exist_ok=True)
    if pins_sp:
        with PINS_SP.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(pins_sp[0]))
            w.writeheader()
            w.writerows(pins_sp)
    # 03/12 · a fila do pin_dia/pin_publica usa o ÍNDICE da linha (pins_publicados.jsonl, pins_img/p<i>.jpg):
    # regravar só as 52 do gerador apagou as linhas 52–72 (busca + Shopee) às 20:59. Preserva a cauda já na fila,
    # desde que a base 0–51 não tenha mudado (se mudou, os índices mudariam e o pin_dia repetiria pin).
    cauda = []
    if PINS.exists():
        velhos = list(csv.DictReader(PINS.open(encoding="utf-8-sig")))
        base = [{k: str(v) for k, v in p.items()} for p in pins]
        if velhos[:len(base)] == base:
            cauda = velhos[len(base):]
    with PINS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pins[0]))
        w.writeheader()
        w.writerows(pins + cauda)
    amigo = escrever_amigo(d)
    amigo.update(escrever_buscas(d))
    return {**amigo, "guias": len(GUIAS), "pins": len(pins), "pins_shopee": len(pins_sp),
            "shopee_por_guia": {s: len(sp.do_guia(s)) for s, *_ in GUIAS}, "faltou": faltou, "tema": d, "sitemap_urls": g.escrever_sitemap()}


def conferir() -> int:
    erros = []
    sm = (AQUI / "sitemap.xml").read_text(encoding="utf-8")
    for slug, *_ in GUIAS:
        f = PASTA / f"{slug}.html"
        if not f.is_file():
            erros.append(f"falta {f.name}")
            continue
        t = f.read_text(encoding="utf-8")
        if "#publi" not in t or t.count("https://meli.la/") < 4 or ROBOTS not in t:
            erros.append(f"{slug}: sem #publi, < 4 produtos ou aberta ao Google com link do ML")
        n_sp = len(sp.do_guia(slug))
        if n_sp and (t.count("https://s.shopee.com.br/") < n_sp or "Também na Shopee" not in t
                     or "Sou afiliado da Shopee" not in t):
            erros.append(f"{slug}: seção Shopee incompleta ({t.count('https://s.shopee.com.br/')} links, esperado {n_sp})")
        if (f"natal/{slug}</loc>" in sm) == (ROBOTS in t):
            erros.append(f"{slug}: sitemap e noindex se contradizem")
    # 01/12 · página do E2E (amigo secreto): numerada, só Shopee até TETO, #publi, no sitemap e ligada do índice
    f = PASTA / f"{AMIGO[0]}.html"
    am = amigo_itens()
    if not f.is_file():
        erros.append(f"falta {f.name}")
    else:
        t = f.read_text(encoding="utf-8")
        falta_n = [p["n"] for p in am if f'id="n{p["n"]}"' not in t or f"Achado nº {p['n']} ·" not in t]
        if ("#publi" not in t or "Sou afiliado da Shopee" not in t or "noindex" in t or len(am) < 4 or falta_n
                or t.count("https://s.shopee.com.br/") < len(am)
                or any(p["preco_0112"] > TETO for p in am)):
            erros.append(f"{AMIGO[0]}: #publi/declaração/numeração/links incompletos (faltam nº {falta_n})")
        if f"natal/{AMIGO[0]}</loc>" not in sm:
            erros.append(f"{AMIGO[0]}: fora do sitemap")
        if f'href="{AMIGO[0]}"' not in (PASTA / "index.html").read_text(encoding="utf-8"):
            erros.append(f"{AMIGO[0]}: o índice de natal/ não liga a página")
    # 01/12 ~21:40 · páginas de busca: numeradas, #publi + declaração de cada loja, preço só com teto lido, sitemap e índice
    idx = (PASTA / "index.html").read_text(encoding="utf-8") if (PASTA / "index.html").is_file() else ""
    for b in BUSCAS:
        slug, teto = b[0], b[4]
        s_it, m_it = busca_itens(b)
        f = PASTA / f"{slug}.html"
        if not f.is_file():
            erros.append(f"falta {f.name}")
            continue
        t = f.read_text(encoding="utf-8")
        falta_n = [p["n"] for p in s_it + m_it if f'id="n{p["n"]}"' not in t or f"Achado nº {p['n']} ·" not in t]
        if ("#publi" not in t or (ROBOTS in t) != ("meli.la/" in t) or len(s_it) + len(m_it) < 3 or falta_n
                or (s_it and ("Sou afiliado da Shopee" not in t or t.count("https://s.shopee.com.br/") < len(s_it)))
                or (m_it and ("Link de afiliado do Mercado Livre" not in t or t.count("https://meli.la/") < len(m_it)))):
            erros.append(f"{slug}: #publi/declaração/numeração/links incompletos (faltam nº {falta_n})")
        if teto and (m_it or any(not p.get("preco_0112") or p["preco_0112"] > teto for p in s_it)):
            erros.append(f"{slug}: item sem preço lido ou acima de R$ {teto:.0f}")
        if (f"natal/{slug}</loc>" in sm) == (ROBOTS in t):
            erros.append(f"{slug}: sitemap e noindex se contradizem")
        if f'href="{slug}"' not in idx:
            erros.append(f"{slug}: o índice de natal/ não liga a página")
    nums = {}
    for p in [x for b in BUSCAS for par in busca_itens(b) for x in par]:
        nums.setdefault(p["n"], set()).add(p["link"])
    if any(len(v) > 1 for v in nums.values()):
        erros.append(f"nº de achado repetido para produtos diferentes: {[k for k, v in nums.items() if len(v) > 1]}")
    print("\n".join(erros) or f"ok · {len(GUIAS)} guias + amigo secreto ({len(am)} achados) + {len(BUSCAS)} páginas de busca"
          " com #publi; link do ML fora do Google, só Shopee no sitemap")
    return 1 if erros else 0


if __name__ == "__main__":
    if "--conferir" in sys.argv:
        sys.exit(conferir())
    print(json.dumps(escrever(), ensure_ascii=False))
