"""Gera index.html (página da bio do Puxando o Fio) a partir de produtos.json + os 8 produtos dos vídeos.

Uso:  python _gerar.py                 -> lê preço, contador e vendidos, grava _estado.json e reescreve index.html
      python _gerar.py --sem-contador  -> idem, sem ler o contador (ficam os cliques do _estado.json anterior)
      python _gerar.py --so-html       -> sem rede: só reescreve index.html a partir de _estado.json
      python _gerar.py --conferir      -> só confere (rc 1 se faltar título curto, categoria ou link)
      python _gerar.py --links         -> só imprime a lista vídeo → link (?o=tt&v=<código>), sem gravar nada

produtos.json fica FORA do commit (traz comissão e notas internas; o repo é público). A origem dele é a
coleta da central de afiliados registrada em agrodoc/tools/explicador/afiliado_links.md (09/10/2026).
O prefixo "_" deixa este arquivo, _precos.json e _estado.json fora do site publicado (Jekyll ignora "_*").
_estado.json é a fotografia do que a página mostra além de produtos.json (preço válido, pausados, cliques, vendidos,
hora): gerar() é função dela, então gerar(itens, NS, rec) reproduz o index.html byte a byte (a conferência do
contador compara assim).

Regras da página (pedido do Marcello, 09/10, boost da landing no TikTok; 12/10: "mais comercial pro pessoal que
clicar no tiktok, com preço, oferta imperdível, coisas que tem um CTA forte"). Fontes lidas em 12/10:
agrodoc saida/explicador/vitrine_comercial_12out/fontes_regras.md.
- selo "Publicidade · links de afiliado" no topo, visível sem clique, mais o rótulo de IA do canal (CONAR, guia de
  influenciadores 1.1.1; termos do ML Afiliados 5.1);
- preço só o lido na API oficial do ML (agrodoc tools/explicador/vitrine_precos.py), com a hora da leitura no cartão
  ("preço de DD/MM, HHh · pode mudar"). Com mais de 24 h, o gerador não mostra e o JS da página esconde (a página
  pode ficar no ar sem o gerador rodar). Sem leitura válida, o cartão diz "preço e frete atualizados no Mercado
  Livre" (termos 5.4: só o que o anúncio diz; CDC arts. 30 e 37);
- preço riscado e "% OFF" só com o preço anterior do próprio ML; SELO_OFERTA só em desconto do ML ≥ SELO_OFERTA_MIN;
  parcela não aparece (a API de item não dá, e o Decreto 5.903 art. 3º pede total, número e valor);
- anúncio pausado, encerrado ou sem estoque na última leitura válida sai da página;
- meli.la exatamente como o ML gerou, sem parâmetro (termos 1.8); o botão diz que o destino é o Mercado Livre, sem
  logotipo nem cara de loja do ML;
- foto real do anúncio (mlstatic), sem editar; sem cookie, sem pop-up, sem script de terceiro;
- ordem da grade: mais clicados (contador) no topo; depois os dos vídeos, o maior desconto do ML e os mais vendidos
  ("+N vendidos" da coleta da central: número que o próprio anúncio mostra e que só cresce).

Contador (12/10, meta do Marcello: o 1º R$ de afiliado sem mão dele; o funil de 12/10 não via visita nem clique):
- Abacus (abacus.jasoncameron.dev, docs lidas em 12/10): grátis, sem cadastro, sem chave para /hit e /get, CORS
  aberto, sem cookie; limite de 30 pedidos/10 s por IP; a chave expira em 6 meses sem acesso (cada acesso renova).
  Não há script de terceiro: a página faz um `fetch` GET em /hit/<NS>/visita ao abrir e /hit/<NS>/c-<código> no
  clique. O pedido leva o IP de quem visita ao Abacus (como qualquer pedido HTTP); a página não manda nada além do
  nome do contador.
- Clique: `fetch(..., {keepalive: true})` SEM preventDefault, então o link segue mesmo com o contador fora do ar.
- NS de produção abaixo; o teste (agrodoc tools/explicador/vitrine_contador.py --teste-navegador) gera a página com
  NS_TESTE numa pasta temporária, para não sujar o contador de produção.
- 13/10 · as visitas "tt" vinham infladas pela casa: os portões e o Lighthouse abriam o index.html de produção sem ?o=,
  e "sem parâmetro = tt" fazia de toda carga uma visita do TikTok (das 40 visitas até 13/10 11:43, entre 17 e 29 eram
  da casa; refutador 13/10). O clique conta no Chromium e no WebKit sem tela, com o UA do TikTok (toque no "Ver
  oferta" da página publicada); no navegador interno do app do TikTok, não medido. Agora:
  · ?o=casa não conta nada (portões, Lighthouse e conferência da casa abrem assim);
  · automação e robô (navigator.webdriver, HeadlessChrome, Lighthouse, robô de busca ou de prévia de link) somam só
    "robo": nem visita, nem origem, nem clique (o link segue). Separa a carga da casa que esquece o ?o=casa;
  · sem ?o=, a origem vem do navegador embutido (UA do TikTok ou do Instagram) ou do referrer; senão, "direto";
  · app-<tiktok|instagram|facebook|outro>: a categoria do navegador (nada do UA é guardado);
  · ativa e ativa-<o>: o 1º toque, clique, tecla ou roda do mouse (separa gente de carga automática);
  · ?v=<código do meli.la>: visita-v e clique-v (total), v-<código> e cv-<código> (por link); v-ausente quando o código
    do link não está mais na página (link velho: a página abre na ordem de sempre).

Link ?v=<código do meli.la> (13/10): o produto abre no topo ("O produto do vídeo"), antes de tudo, com o botão na 1ª
dobra (portão G8 do agrodoc: 375×600 e 360×600). Serve onde o link é por vídeo: Promote do TikTok com "visitas ao
site", story, descrição do YouTube, mensagem, Pinterest. No TikTok orgânico não: a legenda só liga a outro vídeo do
próprio TikTok, comentário não abre link e a bio é um link só; lá, a ligação vídeo → produto é o destaque (o post mais
recente na hora em que o gerador rodou), o nome que a legenda cita e o bloco "Produtos dos vídeos".
`python _gerar.py --links` imprime a lista vídeo → link (posts de afiliado do log da esteira e a fila com render pronto).
1ª dobra (13/10): o botão do destaque acabava em 651 px a 375 de largura e 672 px a 360; o navegador embutido do
TikTok tira ~110–250 px da tela com as barras dele. Foto do destaque mais baixa no celular e o selo "Do vídeo mais
recente" sobre a foto (portão G8 em agrodoc tools/explicador/vitrine_portoes.py: botão inteiro a 375×600 e 360×600).

Bloco "Do vídeo mais recente" (12/10): quem vem da bio do TikTok procura o produto do vídeo que acabou de ver. A fonte
é o log de post da esteira (agrodoc dados/esteira/log.jsonl: motivo "postou", rc 0, tema af_*), com o link da fila
(dados/esteira/fila.json, link_ml) ou da pauta (tools/explicador/pauta_v2.json, link_ml). Só entra produto que JÁ está
na página (passou pelo filtro da vitrine). Sem o agrodoc ao lado, o bloco não aparece. O bloco é fotografia da hora
em que o gerador rodou: depois de um post novo, gerar de novo e empurrar.

Fila no bloco (13/10, córtex): a legenda nova do afiliado diz 'Na vitrine do perfil, o item é "X"' (agrodoc
saida/explicador/cta_perfil_12out.md), e a página só muda quando alguém roda este gerador. Por isso o bloco traz também
os afiliados com render pronto na fila da esteira (estado render_ok), na ordem da fila (a de esteira.py --ver; o JEV
pode trocar a vez na hora do post), logo depois dos posts do dia do destaque: quem chega depois do próximo post já
acha o produto no topo. X tem de ser o título do cartão, letra por letra (rc 1 se não for). Até o post, sem selo
"Do vídeo" e fora do chip "Dos vídeos" (09/10: selo em produto sem post é texto enganoso). A fila vai para
_estado.json ("fila"), e gerar() segue função da fotografia.
"""
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
AGRODOC = AQUI.parents[2]          # saida/explicador/puxandoofio-links → agrodoc
CONTADOR = "https://abacus.jasoncameron.dev"
NS = "puxandoofio-links"
NS_TESTE = "puxandoofio-links-teste"
RECENTES = 3
ESTADO = AQUI / "_estado.json"
BRT = dt.timezone(dt.timedelta(hours=-3))
# "Oferta imperdível" (palavra do Marcello, 12/10) só em desconto do PRÓPRIO ML a partir deste %. None desliga: os
# termos do ML Afiliados (5.4) limitam o post ao que o anúncio diz, e o selo é adjetivo nosso sobre esse desconto.
SELO_OFERTA, SELO_OFERTA_MIN = "Oferta imperdível", 20

# Categorias da página, na ordem dos chips.
CATS = {
    "eletronicos": "Eletrônicos",
    "eletrodomesticos": "Eletrodomésticos",
    "cozinha": "Cozinha",
    "casa": "Casa e jardim",
    "ferramentas": "Ferramentas",
    "automotivo": "Automotivo e moto",
    "esporte": "Esporte",
    "games": "Games e lazer",
    "escritorio": "Escritório e estudo",
    "beleza": "Beleza",
    "pet": "Pet",
}

# Os 8 que os vídeos citam ("o link está na bio"): ficam no topo e não podem sair.
# Foto = og:image do anúncio, lida no Chrome logado em 09/10/2026.
DOS_VIDEOS = [
    ("1rwicCP", "Moedor de café Hamilton Beach", "cozinha", "MLB-6464776800",
     "https://http2.mlstatic.com/D_NQ_NP_917113-MLU78264983537_082024-O.webp"),
    ("2iEuBq9", "Torneira gourmet Camperluz", "cozinha", "MLB-5742201726",
     "https://http2.mlstatic.com/D_NQ_NP_604316-MLA95535920196_102025-O.webp"),
    ("26ar6rh", "Multiprocessador 2 litros, inox", "cozinha", "MLB-7410017304",
     "https://http2.mlstatic.com/D_NQ_NP_868686-MLB116670449725_082026-O.webp"),
    ("1AScefL", "Chuveiro Lorenzetti Acqua Century Digital", "casa", "MLB-6202548554",
     "https://http2.mlstatic.com/D_NQ_NP_968461-MLA100009186845_122025-O.webp"),
    ("1iwbe8W", "Secador Philco com motor BLDC", "beleza", "MLB-6486861240",
     "https://http2.mlstatic.com/D_NQ_NP_723697-MLA115636981336_092026-O.webp"),
    ("1wiSSWV", "Caixa de som JBL Charge 6", "eletronicos", "MLB-5163844297",
     "https://http2.mlstatic.com/D_NQ_NP_966745-MLA109736095781_032026-O.webp"),
    ("18jgmtM", "Cooktop de indução Itatiaia", "eletrodomesticos", "MLB-5507107524",
     "https://http2.mlstatic.com/D_NQ_NP_975067-MLA112250309002_062026-O.webp"),
    ("2fu22GV", "Ar-condicionado LG Inverter", "eletrodomesticos", "MLB-5245309349",
     "https://http2.mlstatic.com/D_NQ_NP_751254-MLA111545505029_052026-O.webp"),
]
COM_POST = {"1rwicCP", "2iEuBq9", "26ar6rh", "1AScefL"}  # moedor, torneira, multiprocessador, chuveiro

# Título curto (sem promessa do vendedor: "sem CNH", "tira atraso", "antimofo", "original"...) e categoria,
# por código do meli.la. None = fora da página, com a razão.
CURTO = {
    # 2bHdFbq (MLB4950691789, pausado 24/10) saiu de produtos.json em 30/11: o cartão passou ao 1yS2KjX abaixo
    "1yS2KjX": ("Scooter elétrica Xplore 48 V, 500 W", "esporte"),  # 30/11 · MLB5663911748 ativo (web_fetch 30/11), canal-afiliado
    "26uyPHY": ("Caixa de som JBL Boombox 4", "eletronicos"),
    "1bqYJz9": None,  # 30/11 · MLB7539662288 "Anúncio pausado" (web_fetch 30/11, canal-afiliado)
    "1TfXDuo": ("Smart TV Philco 50\" 4K Roku TV", "eletronicos"),
    "1bQVXJE": None,  # 30/11 · MLB5262878655 "Anúncio pausado" (web_fetch 30/11, canal-afiliado)
    "2GvvMze": ("Esteira ergométrica dobrável", "esporte"),
    "2sxN6N2": ("Notebook ASUS Vivobook Go 15, Ryzen 5", "escritorio"),
    "31yHAFH": ("Parafusadeira e chave de impacto GDX 18V-285, 2 baterias", "ferramentas"),
    "1CPQeFQ": ("Kit guitarra Stratocaster para iniciante", "games"),
    "1UfDpUm": ("Perfume 212 VIP Rosé, Carolina Herrera, 125 ml", "beleza"),
    "1CJZpoH": ("Macaco hidráulico jacaré 2 t Bovenau", "automotivo"),
    "1EecBV9": ("Tablet Galaxy Tab S10 Lite, 128 GB", "eletronicos"),
    "1Bi5WCz": ("Módulo de pedal acelerador Shiftpower", "automotivo"),
    "1ZDEeYn": ("Cadeirinha infantil para carro, 0 a 36 kg", "automotivo"),
    "2cvPLrm": ("Cabeçote EA111 1.0 (Gol, Fox, Voyage)", "automotivo"),
    "2tkT5ta": ("Cooktop de indução Midea, 4 bocas", "eletrodomesticos"),
    "1AnjHFB": ("Armário de cozinha Itatiaia, 8 portas, aço", "cozinha"),
    "1MDEsCn": ("Smart TV TCL 65\" Mini LED 4K", "eletronicos"),
    "19dEUfK": ("2 pneus 175/75 R14 Doublestar", "automotivo"),
    "2Lw352S": ("Cooktop de indução EOS, 5 bocas, 90 cm", "eletrodomesticos"),
    "1prjxKE": ("Kit 4 ferramentas sem fio 48 V, 2 baterias", "ferramentas"),
    "22fXv6p": ("Fogão Electrolux 5 bocas, mesa de vidro", "eletrodomesticos"),
    "2dj8cD6": ("Cadeira gamer Xtreme Gamers reclinável", "games"),
    "1wnLu4C": ("Cadeira gamer Nitro", "games"),
    "2ce9rap": ("Bomba de ar elétrica portátil para pneu", "automotivo"),
    "1oAh8DB": ("Jogo de panelas Brinox Ceramic Life, 8 peças", "cozinha"),
    "1hEudeT": ("Bicicleta de spinning, roda de 6 kg", "esporte"),
    "2THZXRJ": ("2 pneus 175/65 R14 Goodyear Kelly Edge", "automotivo"),
    "2XFq56p": ("Lavadora de alta pressão Vonder LAV 1600", "ferramentas"),
    "2UDwyp1": ("Geladeira Midea duplex 410 L", "eletrodomesticos"),
    "18XoGXZ": ("Ar-condicionado split Philco Inverter 9.000 BTUs", "eletrodomesticos"),
    "1cyXGyb": ("Aspirador vertical sem fio Electrolux Ergorapido", "eletrodomesticos"),
    "2UbrVFa": ("Câmera veicular dupla DDPAI N1", "automotivo"),
    "1mVoRgH": ("Armário de cozinha Dora, 10 portas", "cozinha"),
    "2SojsEp": ("Aerador chafariz 1 cv para lago", "casa"),
    "2LRrExA": ("Celular Motorola Moto G86 5G, 256 GB", "eletronicos"),
    "2CZHkCm": ("Controle para Xbox Series X|S", "games"),
    # 09/10: a foto do anúncio mostra a lâmina de três pontas; a política "Dangerous Products or Services" do
    # TikTok (abr/2025) veta "Blades, knives, or any such sharp objects" na landing, e a exceção de faca não lista o Brasil.
    "2jRxCVr": None,
    "24ghTLF": ("Controle DualSense PS5, branco", "games"),
    "2q9Qgq1": ("Viveiro para calopsita e papagaio", "pet"),
    "1mTQz2X": ("Geladeira Consul Frost Free 297 L", "eletrodomesticos"),
    "2bwrwEt": ("Triciclo elétrico drift 250 W", "esporte"),
    "1wKNYX1": ("Robô aspirador Velds 3 em 1", "eletrodomesticos"),
    "28fu5FJ": ("Mesa gamer 120 cm", "games"),
    "25uLCyz": ("Tênis Kappa Pulse RX de corrida", "esporte"),
    "31nTczz": ("Celular Poco X7 Pro 5G, 512 GB", "eletronicos"),
    "1AEvx6L": ("Máquina de solda inversora MIG 160 A, 3 em 1", "ferramentas"),
    "21tX1fd": ("Kit cilindro para Titan, Fan e Bros 150", "automotivo"),
    "244mHdZ": ("Desumidificador com compressor, 8 L/dia", "eletrodomesticos"),
    "1Hmbnbt": ("Jogo de panelas cerâmicas para indução, 10 peças", "cozinha"),
    "1v3Sg8a": ("Piscina playground dinossauro Intex", "games"),
    "2GJ81RE": ("Martelete perfurador rompedor 1.300 W", "ferramentas"),
    "2CoGgN6": None,  # 09/10 refutador: REVIEW saude_regulada na coleta; fora do anúncio pago
    "2wesnnh": ("Purificador de água Midea SlimPure", "eletrodomesticos"),
    "2HaDjRs": ("Rádio automotivo Pioneer com Bluetooth", "automotivo"),
    "2fCmEom": ("Kit frente Titan 2025 para CG 160", "automotivo"),
    "2qRKCGk": ("Lavadora de alta pressão portátil Soarfly", "ferramentas"),
    "1Yi6fky": ("Par de intercomunicadores Bluetooth para capacete", "automotivo"),
    "1dMnXoH": ("Tablet Lenovo Tab 10,1\", 64 GB", "eletronicos"),
    "26h1ykX": ("Perfume Club de Nuit Intense, Armaf, 105 ml", "beleza"),
    "32fHhDp": ("Soprador de ar 750 W para infláveis", "games"),
    "31NxnbM": ("Nível a laser verde, 12 linhas, com tripé", "ferramentas"),
    "1GfPhXz": ("Escrivaninha Athenas para estudo e home office", "escritorio"),
    "1JCnTgF": ("Tênis Kappa Pulse para academia", "esporte"),
    "2Xg36yo": ("Capacete Norisk Razor Speedmax", "automotivo"),
    "2AUhJLu": ("Lavadora de alta pressão Kärcher Compacta", "casa"),
    "1U82Amy": ("Kit 4 bicos injetores 1.6 (Gol, Fox, Polo, Golf)", "automotivo"),
    "2U8Aajb": ("Balcão Laura para forno e micro-ondas", "cozinha"),
    "1TGv8Ad": ("Kit 3 body splash masculino Barbours", "beleza"),
    "2orRQUj": ("Panificadora Gallant, 19 programas", "eletrodomesticos"),
    "1qQ7uEq": ("Fone sem fio soundcore Sport X20", "eletronicos"),
    "1KHbNSb": ("Impressora Epson EcoTank L1250", "escritorio"),
    "1QSyJmz": ("Cordão de luz strobo, 1.600 LEDs, 50 m", "casa"),
    "2NDu31L": ("Tonalizante Nouê Camuflage, castanho", "beleza"),
    "2zD7r9o": ("Guarda-roupa casal Malta, 6 portas", "casa"),
    "14Y6TNV": ("Caixa de areia fechada para gato, em aço", "pet"),
    "2nmP3FC": ("Piscina inflável Mor Splash Fun 2.400 L", "games"),
    "1mH7zn2": ("Palmeira artificial de 1 metro com vaso", "casa"),
    "2KawELS": None,  # 09/10 refutador: provável jogo pré-carregado (réplica/pirataria não descartada)
    "32AYhcg": ("Petisco Churu para gatos, kit com 6", "pet"),
    # 09/12 (pauta de afiliado, afiliado_links.md item 1): Kemei KM-2299, meli.la/2gUWEeF com matt_word=puxandoofio
    "2gUWEeF": ("Máquina de acabamento Kemei KM-2299 sem fio", "beleza"),
}


def foto_320(url: str) -> str:
    """Variante quadrada 320x320 do mlstatic (~10 KB contra ~21 KB da original, medido 09/10)."""
    m = re.match(r"https://http2\.mlstatic\.com/D_NQ_NP_(\d+-ML[A-Z]\d+_\d+)-O\b.*\.webp$", url)
    if not m:
        raise ValueError(f"foto fora do padrão mlstatic: {url}")
    return f"https://http2.mlstatic.com/D_Q_NP_{m.group(1)}-V.webp"


def sem_acento(s: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def montar_itens():
    dados = json.loads((AQUI / "produtos.json").read_text(encoding="utf-8"))
    itens, fora, erros = [], [], []
    for cod, titulo, cat, mlb, foto in DOS_VIDEOS:
        # 09/10 · refutador: só 4 têm post publicado (grep '"publicado": true' saida/diretor/af_*/publicar.json);
        # selo "Do vídeo" em produto sem post é texto enganoso para anúncio pago
        itens.append({"cod": cod, "titulo": titulo, "cat": cat, "video": cod in COM_POST, "mlb": mlb, "foto": foto_320(foto),
                      "foto_grande": foto})
    vistos = {i["cod"] for i in itens}
    for p in dados:
        cod = p["link"].rsplit("/", 1)[-1]
        if cod not in CURTO:
            erros.append(f"sem título curto: {cod} {p['titulo'][:60]}")
            continue
        if CURTO[cod] is None:
            fora.append(p["titulo"])
            continue
        titulo, cat = CURTO[cod]
        if cat not in CATS:
            erros.append(f"categoria desconhecida {cat} em {cod}")
        if cod in vistos:
            erros.append(f"link repetido {cod}")
        vistos.add(cod)
        itens.append({"cod": cod, "titulo": titulo, "cat": cat, "video": False, "mlb": p["mlb"], "foto": foto_320(p["foto"]),
                      "foto_grande": p["foto"]})
    sobra = set(CURTO) - {p["link"].rsplit("/", 1)[-1] for p in dados}
    if sobra:
        erros.append(f"títulos curtos sem produto: {sorted(sobra)}")
    erros += link_da_bio(itens)
    return itens, fora, erros


def link_da_bio(itens, reg=None) -> list:
    """10/12 · etiqueta por canal: o link do cartão sai de afiliado_etiqueta.link_para(mlb, "bio") quando o registro tem
    o link puxandoofiobio do produto (gerado na central com a etiqueta da bio em uso e registrado com --registrar).
    Sem ele, fica o link já publicado (legada puxandoofio), que não muda. O título curto segue pelo código antigo
    (CURTO), e `cod_legado` guarda de onde veio. Volta a lista de erros (vazia se tudo certo)."""
    sys.path.insert(0, str(AGRODOC / "tools" / "explicador"))
    try:
        import afiliado_etiqueta as ae
    except ImportError as e:
        return [f"afiliado_etiqueta ausente ({e}): sem escolha do link da bio"]
    finally:
        sys.path.pop(0)
    reg = ae.registro() if reg is None else reg
    vistos = {i["cod"] for i in itens}
    erros = []
    for i in itens:
        link, _motivo = ae.link_para(i["mlb"], "bio", reg)
        novo = link.rsplit("/", 1)[-1] if link else ""
        if not novo or novo == i["cod"]:
            continue
        if novo in vistos:
            erros.append(f"link da bio repetido {novo} ({i['mlb']})")
            continue
        vistos.add(novo)
        i["cod_legado"], i["cod"] = i["cod"], novo
    return erros


def _cod(link) -> str:
    m = re.fullmatch(r"https://meli\.la/([A-Za-z0-9]+)", str(link or "").strip())
    return m.group(1) if m else ""


def posts_afiliado(itens, agrodoc: Path = AGRODOC) -> list:
    """Todos os posts de afiliado do log da esteira cujo produto está na página, o mais recente primeiro.
    [{"cod", "tema", "postado"}]; sem log, lista vazia."""
    try:
        fila = json.loads((agrodoc / "dados" / "esteira" / "fila.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        fila = {}
    its = fila.get("itens", fila) if isinstance(fila, dict) else fila
    its = its if isinstance(its, list) else list(its.values()) if isinstance(its, dict) else []
    link_fila = {i.get("tema"): _cod(i.get("link_ml")) for i in its if isinstance(i, dict) and i.get("tema")}
    try:
        pa = json.loads((agrodoc / "tools" / "explicador" / "pauta_v2.json").read_text(encoding="utf-8"))
        link_pauta = {"af_" + str(i.get("id")): _cod(i.get("link_ml"))
                      for i in (pa.get("afiliado_por_dentro") or {}).get("itens") or [] if isinstance(i, dict)}
    except (OSError, ValueError, AttributeError):
        link_pauta = {}
    na_pagina = {i["cod"] for i in itens}
    posts, ids = [], set()
    try:
        linhas = (agrodoc / "dados" / "esteira" / "log.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        linhas = []
    for s in linhas:
        try:
            x = json.loads(s)
        except ValueError:
            continue
        esc = x.get("escolhido") if isinstance(x, dict) else None
        tema = str((esc or {}).get("tema") or "") if isinstance(esc, dict) else ""
        if not tema.startswith("af_") or x.get("motivo") != "postou" or str(x.get("rc")) != "0" or not x.get("post_id"):
            continue
        # 13/10 · a esteira grava o mesmo post 2× (a linha da etapa e a do fim, mesmo post_id): um post, uma entrada
        if x["post_id"] in ids:
            continue
        ids.add(x["post_id"])
        cod = link_fila.get(tema) or link_pauta.get(tema) or ""
        if cod in na_pagina:
            posts.append({"cod": cod, "tema": tema, "postado": str(x.get("em") or "")})
    # 01/12 · aposta 3 (saida/canal/afiliado_01dez/APOSTAS_NO_AR.md): o carrossel de achadinho publicado pela esteira
    # também é post do canal, e quem vem dele pela bio tem de achar o produto no topo. Só de CARROSSEL_DESDE em diante:
    # os carrosséis de 08/10 não mudam a página de hoje.
    for pj in _carrosseis(agrodoc):
        cod, quando = _cod(pj.get("link_bio")), str(pj.get("postado_em") or "")
        if pj.get("publicado") and quando[:10] >= CARROSSEL_DESDE and cod in na_pagina:
            posts.append({"cod": cod, "tema": str(pj.get("tema") or ""), "postado": quando, "tipo": "carrossel"})
    posts.sort(key=lambda p: p["postado"], reverse=True)
    return posts


CARROSSEL_DESDE = "2026-12-01"


def _carrosseis(agrodoc: Path = AGRODOC) -> list:
    """post.json de cada carrossel de foto (saida/explicador/carrossel_*/<tema>/), na ordem do nome da pasta."""
    out = []
    for arq in sorted((agrodoc / "saida" / "explicador").glob("carrossel_*/*/post.json")):
        try:
            pj = json.loads(arq.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(pj, dict):
            out.append(pj)
    return out


def recentes(itens, agrodoc: Path = AGRODOC, n: int = RECENTES) -> list:
    """Os últimos posts de afiliado (mais recente primeiro, um por produto) que estão na página.
    [{"cod", "tema", "postado"}]; sem log, lista vazia (o bloco some)."""
    out, vistos = [], set()
    for p in posts_afiliado(itens, agrodoc):
        if p["cod"] not in vistos:
            vistos.add(p["cod"])
            out.append(p)
    return out[:n]


def links_por_video(itens, base: str = None, agrodoc: Path = AGRODOC) -> list:
    """Vídeo → link da vitrine que abre no produto dele (?o=tt&v=<código>): cada post de afiliado do log da esteira
    (o mais recente primeiro) e, depois, os da fila com render pronto. [{"quando", "tema", "cod", "titulo", "link"}]."""
    base = base or SITE
    titulo = {i["cod"]: i["titulo"] for i in itens}
    posts = posts_afiliado(itens, agrodoc)
    out = [{"quando": p["postado"][:16].replace("T", " "), "tema": p["tema"], "cod": p["cod"]} for p in posts]
    out += [{"quando": "fila", "tema": f["tema"], "cod": f["cod"]}
            for f in na_fila(itens, agrodoc, postados={p["cod"] for p in posts})]
    for x in out:
        x.update(titulo=titulo[x["cod"]], link=f"{base}?o=tt&v={x['cod']}")
    return out


def na_fila(itens, agrodoc: Path = AGRODOC, postados=()) -> list:
    """Afiliados com render pronto na fila da esteira, na ordem da fila, que estão na página e ainda sem post.
    [{"cod", "tema", "nome"}]; "nome" é o que a legenda nova cita ('o item é "X"'), None se ela não cita."""
    try:
        fila = json.loads((agrodoc / "dados" / "esteira" / "fila.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    its = fila.get("itens", fila) if isinstance(fila, dict) else fila
    its = its if isinstance(its, list) else list(its.values()) if isinstance(its, dict) else []
    na_pagina, ja = {i["cod"] for i in itens}, set(postados)
    out = []
    for it in sorted((i for i in its if isinstance(i, dict)), key=lambda i: i.get("ordem") or [999]):
        cod = _cod(it.get("link_ml"))
        if it.get("tipo") != "afiliado" or it.get("estado") != "render_ok" or cod not in na_pagina or cod in ja:
            continue
        ja.add(cod)
        m = re.search(r'o item é "([^"]+)"', str(it.get("legenda_af") or ""))
        out.append({"cod": cod, "tema": str(it.get("tema") or ""), "nome": m.group(1) if m else None})
    for pj in _carrosseis(agrodoc):      # 01/12 · o carrossel de achadinho pronto (aposta 1), ainda sem post
        cod = _cod(pj.get("link_bio"))
        if pj.get("publicado") or str(pj.get("preparado_em") or "") < CARROSSEL_DESDE or cod not in na_pagina or cod in ja:
            continue
        ja.add(cod)
        # o nome que a legenda cita = o título do post (zernio.content): tem de ser o título do cartão
        out.append({"cod": cod, "tema": str(pj.get("tema") or ""), "nome": (pj.get("zernio") or {}).get("content")})
    return out


def nomes_da_legenda(itens, fila) -> list:
    """Quem vem da bio procura o nome que a legenda cita: ele tem de ser o título do cartão, letra por letra."""
    titulo = {i["cod"]: i["titulo"] for i in itens}
    return [f"legenda de {f['tema']} cita {f['nome']!r}, o cartão diz {titulo.get(f['cod'])!r}"
            for f in fila if f["nome"] != titulo.get(f["cod"])]


# 12/10 · contraste (WCAG AA, texto ≥ 4,5:1): branco sobre --cta 5,9:1, sobre --fio 7,9:1; --verde 5,4:1 e --cinza
# 7,0:1 sobre branco. Botão ≥ 52 px de altura (o portão do agrodoc cobra ≥ 48 px a 375 px).
CSS = """
:root{--papel:#F4F1EA;--cartao:#fff;--tinta:#1F1D1A;--graf:#2E2B27;--cinza:#5F584F;--linha:#DDD6CA;--fio:#A3121E;--cta:#C8102E;--cta-escuro:#8E0A1F;--verde:#0A7A3D}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--papel);color:var(--tinta);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;line-height:1.4;-webkit-text-size-adjust:100%}
.publi{margin:0;background:var(--tinta);color:#fff;font-size:.8rem;line-height:1.35;padding:8px 16px;text-align:center}
.publi strong{color:#FFD9A8}
main{max-width:1180px;margin:0 auto;padding:14px 16px 40px}
header{border-left:4px solid var(--fio);padding-left:12px;margin-bottom:16px}
h1{font-size:1.35rem;font-weight:800;letter-spacing:-.01em;margin:0;color:var(--graf);line-height:1.2}
header p{margin:2px 0 0;color:var(--cinza);font-size:.92rem}
header .ia{font-size:.78rem}
a.guia{display:flex;align-items:center;gap:8px;min-height:48px;margin:6px 0 0;padding:4px 10px;border:2px solid var(--fio);border-radius:8px;color:var(--graf);text-decoration:none;font-size:.86rem;line-height:1.2;background:var(--cartao)}
a.guia strong{flex:1}
a.guia-gratis{display:flex;align-items:center;gap:8px;min-height:44px;margin:6px 0 0;padding:4px 10px;border-radius:8px;color:#fff;text-decoration:none;font-size:.86rem;line-height:1.2;background:var(--fio)}
a.guia-gratis strong{flex:1}
a.numeros{display:flex;align-items:center;gap:8px;min-height:44px;margin:6px 0 0;padding:4px 10px;border:2px solid var(--fio);border-radius:8px;color:var(--graf);text-decoration:none;font-size:.86rem;line-height:1.2;background:var(--cartao)}
a.numeros strong{flex:1}
a.destaque{display:flex;align-items:center;gap:8px;min-height:52px;margin:10px 0 0;padding:6px 12px;border-radius:10px;color:#fff;text-decoration:none;font-size:.95rem;line-height:1.2;background:var(--cta)}
a.destaque strong{flex:1}
a.destaque:focus-visible{outline:3px solid var(--tinta);outline-offset:2px}
.guia-ler{font-weight:800;white-space:nowrap}
.guia-selo{font-size:.68rem;font-weight:800;text-transform:uppercase;letter-spacing:.03em;color:var(--fio);white-space:nowrap}
.guia-preco{font-weight:800;white-space:nowrap}
h2.titulo{font-size:1.1rem;font-weight:800;color:var(--graf);margin:0 0 10px}
.sub{margin:-6px 0 10px;font-size:.78rem;color:var(--cinza)}
.recente,.ofertas{margin:0 0 22px}
.natal-links{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.natal-links a{display:inline-flex;align-items:center;min-height:44px;padding:6px 14px;border:1.5px solid currentColor;border-radius:999px;text-decoration:none;font-size:.95rem}
.destaque{background:var(--cartao);border:2px solid var(--cta);border-radius:12px;overflow:hidden;margin:0 0 12px;position:relative}
.destaque .foto{display:block;background:#fff;height:172px}
.destaque .foto img{display:block;width:100%;height:100%;object-fit:contain}
.destaque .corpo{padding:10px 12px 12px}
.destaque h3{font-size:1.15rem;line-height:1.25}
.selo-video{position:absolute;top:8px;left:8px;z-index:1;margin:0;background:var(--fio);color:#fff;font-size:.75rem;font-weight:800;letter-spacing:.03em;text-transform:uppercase;border-radius:4px;padding:3px 8px}
.veio{margin:0 0 18px}
.veio ul{list-style:none;margin:0;padding:0;max-width:420px}
.veio .card{border:2px solid var(--cta)}
.veio .card .foto{aspect-ratio:auto;height:172px}
@media (min-width:640px){.destaque{display:grid;grid-template-columns:320px 1fr}.destaque .foto{height:320px}.destaque .corpo{padding:18px}}
.trilho{list-style:none;margin:0;padding:0 0 6px;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(150px,46%);gap:10px;overflow-x:auto;scroll-snap-type:x proximity}
@media (min-width:640px){.trilho{grid-auto-columns:210px}}
.card,.mini{background:var(--cartao);border:1px solid var(--linha);border-radius:10px;overflow:hidden;display:flex;flex-direction:column;position:relative}
.mini{scroll-snap-align:start}
.amz .selo-video{position:static;align-self:flex-start;margin:0 0 2px}
.amz{background:var(--cartao);border:1px solid var(--linha);border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:4px;scroll-snap-align:start}
.amz h3{margin:0;font-size:.9rem}
.card[hidden],.ofertas[hidden]{display:none}
.card .foto,.mini .foto{display:block;background:#fff;aspect-ratio:1/1}
.card .foto img,.mini .foto img{display:block;width:100%;height:100%;object-fit:contain}
.tags{position:absolute;top:8px;left:8px;display:flex;flex-direction:column;align-items:flex-start;gap:4px}
.tag{font-size:.7rem;font-weight:800;letter-spacing:.02em;background:var(--fio);color:#fff;border-radius:4px;padding:2px 7px}
.tag.quente{background:var(--cta)}
.corpo{padding:9px 10px 10px;display:flex;flex-direction:column;flex:1}
h3{font-size:.92rem;font-weight:700;line-height:1.3;margin:0 0 6px;color:var(--graf);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.oferta{margin:0 0 6px}
.preco{margin:0;font-size:1.35rem;font-weight:800;line-height:1.15;letter-spacing:-.01em;color:var(--tinta)}
.antes{margin:2px 0 0;font-size:.82rem;color:#6B645A}
.off{color:var(--verde);font-weight:800;margin-left:6px}
.frete{margin:2px 0 0;font-size:.82rem;font-weight:700;color:var(--verde)}
.quando{margin:3px 0 0;font-size:.75rem;color:var(--cinza)}
.neutro{margin:0 0 6px;font-size:.86rem;color:var(--cinza)}
.oferta+.neutro,.expirou .oferta,.expirou .tag.quente{display:none}
.expirou .oferta+.neutro{display:block}
.vendidos{margin:0 0 8px;font-size:.8rem;color:var(--cinza)}
a.botao{margin-top:auto;display:flex;flex-direction:column;justify-content:center;align-items:center;min-height:52px;text-align:center;text-decoration:none;font-weight:800;font-size:1rem;line-height:1.15;color:#fff;background:var(--cta);border-radius:8px;padding:8px 6px;box-shadow:0 2px 0 var(--cta-escuro)}
a.botao span{font-weight:600;font-size:.78rem}
a.botao:hover,a.botao:focus-visible{background:var(--cta-escuro)}
a.botao:focus-visible{outline:3px solid var(--graf);outline-offset:2px}
.destaque a.botao{min-height:56px;font-size:1.1rem}
.barra{display:none;position:sticky;top:0;z-index:2;background:var(--papel);padding:8px 16px 10px;margin:0 -16px 6px;border-bottom:1px solid var(--linha)}
.js .barra{display:block}
.busca{width:100%;font:inherit;font-size:1rem;padding:11px 12px;border:1px solid #A8A092;border-radius:8px;background:#fff;color:var(--tinta)}
.busca:focus-visible{outline:3px solid var(--fio);outline-offset:1px}
.chips{display:flex;gap:8px;overflow-x:auto;padding-top:8px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;font:inherit;font-size:.86rem;font-weight:650;border:1px solid #A8A092;background:var(--cartao);color:var(--graf);border-radius:999px;padding:8px 13px;cursor:pointer}
.chip[aria-pressed="true"]{background:var(--graf);border-color:var(--graf);color:#fff}
.chip:focus-visible{outline:3px solid var(--fio);outline-offset:1px}
.chip span{font-weight:400}
.contagem{font-size:.82rem;color:var(--cinza);margin:6px 0 10px}
.grade{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
@media (min-width:640px){.grade{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}}
@media (min-width:900px){.grade{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (min-width:1140px){.grade{grid-template-columns:repeat(5,minmax(0,1fr))}}
.vazio{color:var(--cinza);padding:24px 0;text-align:center}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}
footer{margin-top:28px;font-size:.88rem;color:var(--cinza);border-top:1px solid #CFC8BC;padding-top:14px;max-width:720px}
footer p{margin:0 0 8px}
footer a{color:#5E0810}
.aviso{font-size:.86rem;background:var(--cartao);border:1px solid var(--linha);border-radius:6px;padding:9px 12px;margin:0 0 12px;color:var(--graf)}
.aviso strong{color:var(--fio)}
.produto .foto{display:block;background:#fff;aspect-ratio:1/1}
.produto .foto img{display:block;width:100%;height:100%;object-fit:contain}
.produto .preco{font-size:.86rem;font-weight:400;color:var(--cinza)}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation:none!important;transition:none!important}}
"""

# Contador (ver docstring). `__NS__` é trocado pelo namespace na geração. O clique NÃO tem preventDefault: o link segue
# sozinho; o fetch keepalive sobrevive à troca de página e, se o contador cair, só se perde a contagem.
# Origem (12/10, córtex; 13/10): ?o=pin|ig|tt na URL da página; ?o=casa = carga da casa, não conta nada; sem parâmetro,
# pelo navegador embutido (UA) ou pelo referrer, senão "direto"; outro valor = "outro" (não cria chave nova por erro de
# digitação). Chaves: a da página (P: "visita" no index, "pv-<MLB>" na página do produto), P-<o> e app-<app>; com
# ?v=, P-v e v-<código> (v-ausente se o código não está na página); no 1º toque/clique/tecla, ativa e ativa-<o>; no
# clique, c-<código>, clique-<o> e, no produto do ?v=, clique-v e cv-<código>. Automação ou robô (navigator.webdriver,
# UA de navegador sem tela, Lighthouse, robô de busca/prévia): só "robo", e nada mais conta (13/10).
# 09/12 (fila cursos «Beacon por artigo com chave humana» + fila dinheiro «?o=tt_<slug>»; tools/confere_beacon_artigo.py):
#   · a «ativa» passa a ter a chave da PÁGINA (P-ativa: a-<slug>-ativa nos artigos do Guia, visita-ativa na vitrine)
#     e só conta GESTO REAL: evento com isTrusted (o dispatchEvent de script não conta), depois de ATIVA_MS na página
#     (robô que toca na carga não conta), num navegador que já passou pelo filtro de robô (navigator.webdriver/UA);
#   · ?o=<origem>_<post> (ex.: ?o=tt_dica-rewind) conta a origem igual (P-tt) E o post: o-<origem>_<post> na visita
#     e ativa-<origem>_<post> no gesto. A chave por post é do namespace, não da página: a-<slug>-tt_<post> passaria
#     de 64 caracteres.
# 🔴 09/12 · o raciocínio que enganou: «?o=tt_dica-rewind conta como tt, então o post está medido». A regra
#   /[?&]o=([a-z]+)/ casava «tt» e jogava o resto fora: os posts de dica de 09-10/12 (medidos «por ?o=tt por post»)
#   somavam todos em visita-tt, e um «ativa» sem página não dizia QUAL dos 65 artigos teve gente.
ATIVA_MS = 1000
JS_CONTADOR = """
(function(){
  var B='__BASE__', N='__NS__', P='__PAG__';
  var m=/[?&]o=([a-z]+)(?:_([a-z0-9-]{1,40}))?/.exec(location.search);
  if(m&&m[1]==='casa'){return;}
  function hit(k){try{fetch(B+'/hit/'+N+'/'+k,{keepalive:true,credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer'}).catch(function(){});}catch(e){}}
  var ua=navigator.userAgent||'', rf=document.referrer||'';
  if(navigator.webdriver||/HeadlessChrome|Lighthouse|bot[\\/;]|crawl|spider|facebookexternalhit|Bytespider|Google-InspectionTool/i.test(ua)){hit('robo');return;}
  var app=/musical_ly|trill_|BytedanceWebview|TikTok/i.test(ua)?'tiktok':/Instagram/.test(ua)?'instagram':/FBAN|FBAV|FB_IAB/.test(ua)?'facebook':'outro';
  var o=m?m[1]:(app==='tiktok'||/tiktok\\.com/.test(rf))?'tt':(app==='instagram'||/instagram\\.com/.test(rf))?'ig':/pinterest\\./.test(rf)?'pin':'direto';
  if(['pin','ig','tt','direto','wa','tg','em','th','x','fb','kw','yt'].indexOf(o)<0){o='outro';}
  var po=(m&&m[2]&&o!=='outro')?o+'_'+m[2]:'';
  hit(P);
  hit(P+'-'+o);
  if(po){hit('o-'+po);}
  hit('app-'+app);
  var veio=document.querySelector('.veio'), vc=veio&&veio.querySelector('a[data-cod]');
  vc=vc?vc.getAttribute('data-cod'):'';
  if(vc){hit(P+'-v');hit('v-'+vc);}else if(/[?&]v=/.test(location.search)){hit('v-ausente');}
  var gente=false, t0=Date.now();
  function ativa(ev){if(gente||!ev||ev.isTrusted!==true||Date.now()-t0<__ATIVA_MS__){return;}gente=true;hit('ativa');hit('ativa-'+o);hit(P+'-ativa');if(po){hit('ativa-'+po);}}
  ['touchstart','pointerdown','keydown','wheel'].forEach(function(t){addEventListener(t,ativa,{capture:true,passive:true});});
  document.addEventListener('click',function(ev){
    var a=ev.target&&ev.target.closest?ev.target.closest('a[data-cod]'):null;
    if(!a){return;}
    ativa(ev);
    hit('c-'+a.getAttribute('data-cod'));
    hit('clique-'+o);
    if(vc&&veio.contains(a)){hit('clique-v');hit('cv-'+vc);}
  },true);
})();
"""
# 03/12 · frentes do INUNDAR (saida/canal/afiliado_03dez/APLICADO_INUNDAR.md): cada canal novo leva ?o=<sigla> no link,
# para o contador separar a frente (antes caía tudo em «outro»). wa canal WhatsApp · tg Telegram · em e-mail ·
# th Threads · x X · fb Facebook · kw Kwai · yt YouTube PT.
ORIGENS = ("tt", "pin", "ig", "direto", "wa", "tg", "em", "th", "x", "fb", "kw", "yt", "outro")
APPS = ("tiktok", "instagram", "facebook", "outro")
CASA_ROBO = ("robo",)        # automação/robô: não entra em visita nem em clique (o ?o=casa não soma nada)


def js_contador(ns: str, pagina: str) -> str:
    if len(pagina + "-ativa") > 64:   # Abacus: chave ^[A-Za-z0-9_-.]{3,64}$ (a-<slug>-ativa é a mais longa da página)
        raise ValueError("chave %s-ativa passa de 64 caracteres" % pagina)
    return (JS_CONTADOR.replace("__BASE__", CONTADOR).replace("__NS__", ns).replace("__PAG__", pagina)
            .replace("__ATIVA_MS__", str(ATIVA_MS)))


# ───────────── Pinterest por RSS (12/10, item vitrine-rss-pinterest-12out) ─────────────
# help.pinterest.com/en/business/article/auto-publish-pins-from-your-rss-feed: o link de cada item tem de estar no
# NOSSO domínio (reivindicado) e o pin é de imagem. Layout igual ao da rotina do Managed Agents
# (agrodoc tools/gerenciados/canal-afiliado-diario.system.md): p/<MLB>.html, m/<MLB>.png, feed.xml, publicados.json.
# Só entra produto com conteúdo REFUTADO (item de afiliado da esteira postado ou com render pronto, cujo roteiro passou
# no refutador) e que está na página. No feed, só os já POSTADOS com capa nossa: volume de afiliado é spam pela regra
# do Pinterest, e assim o feed cresce no passo da esteira (≈ 1 por dia), não 85 de uma vez.
# 13/10 · a vitrine mudou para o Cloudflare Pages (o GitHub Pages veda site comercial: agrodoc tools/pages_cloudflare.py);
# o endereço velho vira redirecionamento que leva caminho, ?o=, ?v= e # (ramo gh-pages).
SITE = "https://puxandoofio.pages.dev/"
# Código da meta p:domain_verify do Pinterest: vem do Marcello (só ele loga na conta). Vazio = a meta não sai.
PINTEREST_VERIFICACAO = ""
GOOGLE_VERIFICACAO = "WOVgGNM-5_XoIALaLck5meONgJNr7WizWq6LX7u28-A"   # Search Console, 02/12 (python tools/search_console.py token)
ESTADOS_REFUTADOS = ("postado", "render_ok")
FEED_MAX = 50
AVISO_IA = "Feito com ajuda de IA."
_FRASE_FORA = re.compile(r"(?i)\blink\b|\bbio\b|R\$|\bpre[çc]o\b|\bcomiss")


def mlb_arquivo(mlb: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(mlb).upper())


def frases_do_roteiro(texto: str, n: int = 2) -> list:
    """1–2 frases tiradas LITERALMENTE do roteiro refutado (sem a que fala de link/bio/preço/comissão)."""
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+", str(texto or "").strip()) if f.strip()]
    return [f for f in frases if not _FRASE_FORA.search(f)][:n]


def refutados(itens, agrodoc: Path = AGRODOC) -> list:
    """[{cod, mlb, arq, titulo, foto, frases, tema, peca, estado, postado, capa}] dos itens de afiliado da esteira com
    roteiro refutado e produto na página; mais recente primeiro (postados antes, pela hora do post)."""
    try:
        fila = json.loads((agrodoc / "dados" / "esteira" / "fila.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    its = fila.get("itens", fila) if isinstance(fila, dict) else fila
    its = its if isinstance(its, list) else list(its.values()) if isinstance(its, dict) else []
    por_cod = {i["cod"]: i for i in itens}
    postados = {r["tema"]: r["postado"] for r in recentes(itens, agrodoc, n=10 ** 6)}
    out, vistos = [], set()
    for it in its:
        if not isinstance(it, dict) or it.get("tipo") != "afiliado" or it.get("estado") not in ESTADOS_REFUTADOS:
            continue
        cod = _cod(it.get("link_ml"))
        if cod not in por_cod or cod in vistos:
            continue
        frases = frases_do_roteiro(it.get("texto"))
        if not frases:
            continue
        vistos.add(cod)
        p = por_cod[cod]
        peca = str(it.get("peca") or "").replace("corte_", "")
        capa = agrodoc / "saida" / "diretor" / str(it.get("tema")) / f"capa_af_{peca}.png"
        postado = postados.get(it.get("tema")) if it.get("estado") == "postado" else None
        # a capa (m/<MLB>.png, ~0,8 MB) só sobe com o vídeo no ar: antes disso a página usa a foto do anúncio
        out.append({"cod": cod, "mlb": p["mlb"], "arq": mlb_arquivo(p["mlb"]), "titulo": p["titulo"], "foto": p["foto"],
                    "frases": frases, "tema": it.get("tema"), "peca": it.get("peca"), "estado": it.get("estado"),
                    "postado": postado, "capa": capa if (postado and capa.is_file()) else None})
    out.sort(key=lambda r: r["postado"] or "", reverse=True)
    return out


def pagina_produto(r, ns=NS) -> str:
    e = html.escape
    href = f"https://meli.la/{r['cod']}"
    texto = "".join(f"<p>{e(f)}</p>" for f in r["frases"])
    foto_ml = (f'<a class="foto" href="{href}" data-cod="{e(r["cod"])}" rel="{REL}" tabindex="-1" aria-hidden="true">'
               f'<img src="{e(r["foto"])}" width="320" height="320" decoding="async" alt="{e(r["titulo"])}"></a>')
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="{REFERRER}">
<meta name="robots" content="noindex">
<title>{e(r['titulo'])} · Puxando o Fio</title>
<meta property="og:image" content="{e(SITE + 'm/' + r['arq'] + '.png') if r.get('capa') else e(r['foto'])}">
<style>{CSS}
.produto{{max-width:560px}}.produto .foto{{max-width:320px}}.produto p{{margin:0 0 10px}}</style>
</head>
<body>
<main class="produto">
  <header>
    <h1>{e(r['titulo'])}</h1>
    <p><a href="../">Puxando o Fio · todos os produtos</a></p>
  </header>
  <p class="aviso"><strong>#publi</strong> · Link de afiliado: o canal ganha comissão se você comprar, sem custo a mais para você. {AVISO_IA}</p>
  {foto_ml}
  <div class="corpo">{texto}<p class="preco">Ver preço no Mercado Livre</p>
  <a class="botao" href="{href}" data-cod="{e(r['cod'])}" rel="{REL}">Ver no Mercado Livre</a></div>
  <footer><p>Foto do anúncio no Mercado Livre. O texto vem do roteiro do nosso vídeo. Sem cookies e sem dado pessoal: a página só soma visitas e cliques num contador público (Abacus).</p></footer>
</main>
<script>{js_contador(ns, "pv-" + r['arq'])}</script>
</body>
</html>
"""


def _rfc822(iso: str) -> str:
    t = dt.datetime.fromisoformat(iso)
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone(dt.timedelta(hours=-4)))      # hora do log da esteira: local (UTC-4)
    return t.strftime("%a, %d %b %Y %H:%M:%S %z")


def item_feed(r, tamanho: int) -> str:
    e = html.escape
    desc = " ".join(r["frases"]) + " #publi · link de afiliado. " + AVISO_IA
    return (f"<item><title>{e(r['titulo'])}</title><description>{e(desc)}</description>"
            f"<link>{SITE}p/{r['arq']}.html?o=pin</link>"
            f'<guid isPermaLink="false">puxandoofio-{r["arq"]}</guid><pubDate>{_rfc822(r["postado"])}</pubDate>'
            f'<enclosure url="{SITE}m/{r["arq"]}.png" type="image/png" length="{tamanho}"/></item>')


def feed_xml(itens_xml: list) -> str:
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f"<title>Puxando o Fio · vitrine</title><link>{SITE}</link>"
            "<description>Os produtos dos vídeos do Puxando o Fio, com o link de cada um no Mercado Livre.</description>"
            "<language>pt-BR</language>\n" + "\n".join(itens_xml[:FEED_MAX]) + "\n</channel></rss>\n")


def escrever_pinterest(itens, pasta: Path = AQUI, agrodoc: Path = AGRODOC, ns=NS) -> dict:
    """Escreve p/, m/, feed.xml e publicados.json. Preserva o que a rotina do Managed Agents já publicou (itens do
    feed e entradas de publicados.json de MLB que este gerador não conhece). Devolve o resumo."""
    import shutil
    refs = refutados(itens, agrodoc)
    (pasta / "p").mkdir(exist_ok=True)
    (pasta / "m").mkdir(exist_ok=True)
    for r in refs:
        (pasta / "p" / f"{r['arq']}.html").write_text(pagina_produto(r, ns), encoding="utf-8", newline="\n")
        if r["capa"]:
            alvo = pasta / "m" / f"{r['arq']}.png"
            if not alvo.is_file() or alvo.read_bytes() != r["capa"].read_bytes():
                shutil.copyfile(r["capa"], alvo)
    no_feed = [r for r in refs if r["postado"] and r["capa"]]
    nossos = {r["arq"] for r in no_feed}
    antigo_feed = (pasta / "feed.xml").read_text(encoding="utf-8") if (pasta / "feed.xml").is_file() else ""
    alheios = [b for b in re.findall(r"<item>.*?</item>", antigo_feed, re.S)
               if re.search(r"puxandoofio-([A-Z0-9]+)</guid>", b) and
               re.search(r"puxandoofio-([A-Z0-9]+)</guid>", b).group(1) not in nossos]
    itens_xml = [(r["postado"], item_feed(r, (pasta / "m" / f"{r['arq']}.png").stat().st_size)) for r in no_feed]
    for b in alheios:
        m = re.search(r"<pubDate>(.*?)</pubDate>", b)
        try:
            quando = dt.datetime.strptime(m.group(1), "%a, %d %b %Y %H:%M:%S %z").isoformat() if m else ""
        except ValueError:
            quando = ""
        itens_xml.append((quando, b))
    itens_xml.sort(key=lambda x: x[0], reverse=True)
    (pasta / "feed.xml").write_text(feed_xml([x[1] for x in itens_xml]), encoding="utf-8", newline="\n")
    try:
        pub = json.loads((pasta / "publicados.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pub = []
    pub = [x for x in pub if x.get("mlb") not in nossos]
    pub += [{"data": r["postado"][:10], "mlb": r["arq"], "titulo": r["titulo"], "pagina": f"p/{r['arq']}.html",
             "origem_texto": "roteiro_refutado"} for r in no_feed]
    pub.sort(key=lambda x: (x.get("data") or "", x.get("mlb") or ""))
    (pasta / "publicados.json").write_text(json.dumps(pub, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                           newline="\n")
    return {"paginas": len(refs), "no_feed": len(no_feed), "alheios": len(alheios),
            "sem_capa": [r["arq"] for r in refs if not r["capa"]]}


# 29/11 · sitemap.xml e robots.txt (auditoria das frentes 29/11: o /sitemap.xml do Pages devolvia a home, 200 text/html).
# Lista a home e cada p/<MLB>.html que existe na pasta. lastmod só onde a data é REAL (a do post em publicados.json;
# a auditoria mostrou que o carimbo do dia do build em todas as URLs não prova nada); sem data conhecida, sem lastmod.
def sitemap_xml(pasta: Path = AQUI, site: str = SITE) -> str:
    # 02/12 · home e p/ são noindex: fora do sitemap (20 das 36 URLs no ar eram noindex, medido 02/12)
    urls = []
    # 01/12 · guias de Natal (natal.py): indexáveis, entram no sitemap com o carimbo do arquivo
    for f in sorted((pasta / "natal").glob("*.html")) if (pasta / "natal").is_dir() else []:
        rel = "natal/" + ("" if f.name == "index.html" else f.stem)
        urls.append((site + rel, dt.date.fromtimestamp(f.stat().st_mtime).isoformat()))
    linhas = []
    for loc, d in urls:
        lm = f"<lastmod>{d}</lastmod>" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d or "") else ""
        linhas.append(f"  <url><loc>{html.escape(loc)}</loc>{lm}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(linhas) + "\n</urlset>\n")


def escrever_sitemap(pasta: Path = AQUI, site: str = SITE) -> int:
    """Grava sitemap.xml e robots.txt (com a linha Sitemap:). Devolve o número de URLs."""
    xml = sitemap_xml(pasta, site)
    (pasta / "sitemap.xml").write_text(xml, encoding="utf-8", newline="\n")
    (pasta / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n", encoding="utf-8",
                                      newline="\n")
    return xml.count("<url>")


# Referrer (12/10, córtex): o no-referrer de 08/10 (9e46dec, sem razão escrita no commit nem no gerador) escondia do ML
# a origem do clique, e o ML só paga "os meios informados no registro". Agora strict-origin-when-cross-origin: o ML vê
# a origem (marcello00921.github.io), sem o caminho. O fetch do contador segue sem referrer (não precisa).
REFERRER = "strict-origin-when-cross-origin"
REL = "sponsored noopener"          # sem "noreferrer": ele também apagava o referrer no clique

JS = """
(function(){
  // preço com mais de 24 h some: a página pode ficar no ar sem o gerador rodar (regra no docstring)
  var LIM=864e5, agora=Date.now();
  [].forEach.call(document.querySelectorAll('[data-em]'),function(p){
    if(!(agora-Date.parse(p.getAttribute('data-em'))<LIM)){var c=p.closest('[data-cod]');if(c){c.className+=' expirou';}}
  });
  [].forEach.call(document.querySelectorAll('.ofertas'),function(s){if(!s.querySelector('.mini:not(.expirou)')){s.hidden=true;}});
  var sem=function(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim();};
  var cards=[].slice.call(document.querySelectorAll('#grade .card'));
  var chips=[].slice.call(document.querySelectorAll('.chip'));
  var busca=document.getElementById('busca');
  var cont=document.getElementById('contagem');
  var vazio=document.getElementById('vazio');
  var cat='todos';
  function aplicar(){
    var q=sem(busca.value), n=0;
    cards.forEach(function(c){
      var ok=(cat==='todos'||(' '+c.getAttribute('data-cat')+' ').indexOf(' '+cat+' ')>=0)&&(!q||c.getAttribute('data-q').indexOf(q)>=0);
      c.hidden=!ok; if(ok){n++;}
    });
    cont.textContent=n+(n===1?' produto':' produtos');
    vazio.hidden=n>0;
  }
  function escolher(novo){
    cat=novo;
    chips.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-cat')===cat?'true':'false');});
    aplicar();
  }
  chips.forEach(function(b){b.addEventListener('click',function(){escolher(b.getAttribute('data-cat'));});});
  busca.addEventListener('input',aplicar);
  var h=decodeURIComponent((location.hash||'').slice(1));
  if(h&&chips.some(function(b){return b.getAttribute('data-cat')===h;})){escolher(h);}else{aplicar();}
  // ?v=<código do meli.la>: o produto do link abre no topo, antes de tudo (story, descrição, mensagem)
  var v=(/[?&]v=([A-Za-z0-9]+)/.exec(location.search)||[])[1];
  var alvo=v&&document.querySelector('#grade .card[data-cod="'+v+'"]');
  if(alvo){
    var sec=document.createElement('section'), ul=document.createElement('ul'), c=alvo.cloneNode(true), mn=document.querySelector('main');
    sec.className='veio';sec.setAttribute('aria-labelledby','t-veio');
    sec.innerHTML='<h2 class="titulo" id="t-veio">O produto do vídeo</h2>';
    c.hidden=false;ul.appendChild(c);sec.appendChild(ul);mn.insertBefore(sec,mn.firstElementChild);
  }
})();
"""


def _mlb(i) -> str:
    return i["mlb"].replace("-", "").upper()


def reais(v: float) -> str:
    """1299.9 -> 'R$ 1.299,90'; 1299.0 -> 'R$ 1.299' (centavo só quando há, como o ML mostra)."""
    inteiro, cent = divmod(round(v * 100), 100)
    return f"R$ {inteiro:,}".replace(",", ".") + (f",{cent:02d}" if cent else "")


def vendidos_txt(n: int) -> str:
    return f"+{n // 1000} mil vendidos" if n >= 10000 else f"+{n:,} vendidos".replace(",", ".")


def ler_estado() -> dict:
    try:
        return json.loads(ESTADO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def montar_estado(itens, ler_contador=True, anterior=None) -> dict:
    """Fotografia do que a página mostra além de produtos.json (vira _estado.json). Fonte que falta (sem agrodoc ao
    lado, sem token do ML, contador fora) deixa o campo vazio: a página cai no texto neutro, nunca em número chutado."""
    anterior = anterior or {}
    agora = dt.datetime.now(BRT)
    est = {"gerado_em": agora.isoformat(timespec="seconds"), "precos": {}, "fora": {}, "cliques": {},
           "cliques_lido_em": None, "vendidos": {}, "vendidos_de": None}
    cod_de = {_mlb(i): i["cod"] for i in itens}
    sys.path.insert(0, str(AGRODOC / "tools" / "explicador"))
    try:
        try:
            import vitrine_precos as vp  # validade e "sai da vitrine": uma regra só, a do leitor de preço
            for m, r in (vp.carregar().get("itens") or {}).items():
                c = cod_de.get(m)
                if c and vp.vale(r, agora):
                    razao = vp.fora_da_vitrine(r)
                    if razao:
                        est["fora"][c] = razao
                    else:
                        est["precos"][c] = r
        except ImportError:
            pass
        if ler_contador:
            try:
                import vitrine_contador as vc
                lido = vc.ler()
                if lido.get("cliques") is not None:
                    est["cliques"], est["cliques_lido_em"] = lido["por_produto"], lido["lido_em"]
                else:
                    print("contador:", lido.get("motivo"))
            except ImportError:
                pass
    finally:
        sys.path.pop(0)
    if not est["cliques_lido_em"]:
        est["cliques"], est["cliques_lido_em"] = anterior.get("cliques") or {}, anterior.get("cliques_lido_em")
    try:
        for linha in (AGRODOC / "tools" / "explicador" / "afiliado_ml_produtos.jsonl").read_text(encoding="utf-8").splitlines():
            j = json.loads(linha)
            c = cod_de.get(str(j.get("id", "")).replace("-", "").upper())
            if c and j.get("vendidos_min"):
                est["vendidos"][c] = int(j["vendidos_min"])
                est["vendidos_de"] = max(est["vendidos_de"] or "", str(j.get("coletado") or "")[:10]) or None
    except (OSError, ValueError):
        pass
    return est


def ordenar(itens, est, videos) -> list:
    """Grade: mais clicados no topo; depois os dos vídeos, o maior desconto do ML e os mais vendidos. Empate fica na
    ordem de montar_itens (estável e sem acaso: a conferência do contador compara o HTML byte a byte)."""
    cl, pr, ve = est.get("cliques") or {}, est.get("precos") or {}, est.get("vendidos") or {}

    def chave(par):
        n, i = par
        c = i["cod"]
        return -cl.get(c, 0), c not in videos, -((pr.get(c) or {}).get("desconto_pct") or 0), -ve.get(c, 0), n
    return [i for _n, i in sorted(enumerate(itens), key=chave)]


def _preco(cod, est, e=html.escape) -> str:
    """Preço lido na API (com a hora) ou o texto neutro. O neutro vai sempre junto: o CSS o mostra quando o JS da
    página expira o preço (mais de 24 h)."""
    neutro = '<p class="neutro">Preço e frete atualizados no Mercado Livre</p>'
    r = (est.get("precos") or {}).get(cod)
    if not r:
        return neutro
    lido = dt.datetime.fromisoformat(r["lido_em"]).astimezone(BRT)
    out = [f'<div class="oferta"><p class="preco" data-preco="{r["preco"]}" data-em="{e(r["lido_em"])}">'
           f'<span class="sr">Preço: </span>{reais(r["preco"])}</p>']
    if r.get("preco_antes") and r.get("desconto_pct"):
        out.append(f'<p class="antes"><s data-antes="{r["preco_antes"]}"><span class="sr">Preço anterior: </span>'
                   f'{reais(r["preco_antes"])}</s><span class="off" data-off="{r["desconto_pct"]}">'
                   f'{r["desconto_pct"]}% OFF</span></p>')
    if r.get("frete_gratis") is True:
        out.append('<p class="frete">Frete grátis</p>')
    out.append(f'<p class="quando">Preço de {lido:%d/%m}, {lido.hour}h · pode mudar</p></div>{neutro}')
    return "".join(out)


def _tags(i, est, videos) -> str:
    """videos vazio = sem a etiqueta "Do vídeo" (no bloco "Produtos dos vídeos" ela só repetiria o título)."""
    t = ['<span class="tag">Do vídeo</span>'] if i["cod"] in videos else []
    r = (est.get("precos") or {}).get(i["cod"])
    if SELO_OFERTA and r and (r.get("desconto_pct") or 0) >= SELO_OFERTA_MIN:
        t.append(f'<span class="tag quente">{html.escape(SELO_OFERTA)}</span>')
    return f'<div class="tags">{"".join(t)}</div>' if t else ""


def _vendidos(cod, est) -> str:
    n = (est.get("vendidos") or {}).get(cod)
    return f'<p class="vendidos">{vendidos_txt(n)}</p>' if n else ""


def _cta(href, cod) -> str:
    return f'<a class="botao" href="{href}" data-cod="{cod}" rel="{REL}">Ver oferta <span>no Mercado Livre</span></a>'


def _foto(href, cod, src, titulo, lado=320, carga='loading="lazy"', e=html.escape) -> str:
    return (f'<a class="foto" href="{href}" data-cod="{cod}" rel="{REL}" tabindex="-1" aria-hidden="true">'
            f'<img src="{e(src)}" width="{lado}" height="{lado}" {carga} decoding="async" alt="{e(titulo)}"></a>')


def _card(i, est, videos, cliques, e=html.escape) -> str:
    href, cod = f"https://meli.la/{i['cod']}", e(i["cod"])
    cats = i["cat"] + (" videos" if i["cod"] in videos else "") + (" mais" if cliques.get(i["cod"]) else "")
    q = sem_acento(i["titulo"] + " " + CATS[i["cat"]])
    return (f'<li class="card" data-cat="{cats}" data-q="{e(q)}" data-mlb="{_mlb(i)}" data-cod="{cod}">'
            f'{_foto(href, cod, i["foto"], i["titulo"])}{_tags(i, est, videos)}'
            f'<div class="corpo"><h3>{e(i["titulo"])}</h3>{_preco(i["cod"], est)}{_vendidos(i["cod"], est)}'
            f'{_cta(href, cod)}</div></li>')


def _mini(i, est, videos, e=html.escape) -> str:
    href, cod = f"https://meli.la/{i['cod']}", e(i["cod"])
    return (f'<li class="mini" data-mlb="{_mlb(i)}" data-cod="{cod}">{_foto(href, cod, i["foto"], i["titulo"])}'
            f'{_tags(i, est, videos)}<div class="corpo"><h3>{e(i["titulo"])}</h3>{_preco(i["cod"], est)}'
            f'{_cta(href, cod)}</div></li>')


def _destaque(i, est, e=html.escape, selo="Do vídeo mais recente") -> str:
    href, cod = f"https://meli.la/{i['cod']}", e(i["cod"])
    return (f'<article class="destaque" data-mlb="{_mlb(i)}" data-cod="{cod}">'
            f'{_foto(href, cod, i["foto_grande"], i["titulo"], 500, "fetchpriority=" + chr(34) + "high" + chr(34))}'
            f'<div class="corpo"><p class="selo-video">{e(selo)}</p><h3>{e(i["titulo"])}</h3>'
            f'{_preco(i["cod"], est)}{_vendidos(i["cod"], est)}{_cta(href, cod)}</div></article>')


def _bloco_recente(itens, rec, est, videos, fila=None) -> str:
    """'Produtos dos vídeos', em ordem de postagem: o do post mais recente em destaque; depois os outros posts do dia
    dele, os da fila da esteira (render pronto, na ordem da fila) e os posts mais antigos, o mais novo primeiro (os do
    log da esteira e, na ordem de DOS_VIDEOS, os com post conferido em 09/10). Sem post achado, não há bloco."""
    por_cod = {i["cod"]: i for i in itens}
    ordem = [r["cod"] for r in rec or [] if r["cod"] in por_cod]
    if not ordem:
        return ""
    selo = ("Do post mais recente" if rec[0].get("tipo") == "carrossel" and rec[0]["cod"] == ordem[0]
            else "Do vídeo mais recente")
    ordem += [t[0] for t in DOS_VIDEOS if t[0] in COM_POST and t[0] in por_cod and t[0] not in ordem]
    fila = fila or {}
    dia = set(fila.get("depois_de") or [])
    k = max([n + 1 for n, c in enumerate(ordem) if c in dia] or [1])  # o destaque é sempre um post
    ordem[k:k] = [c for c in fila.get("cods") or [] if c in por_cod and c not in ordem]
    resto = "".join(_mini(por_cod[c], est, set()) for c in ordem[1:])
    return ('  <section class="recente" aria-labelledby="t-recente">\n'
            '    <h2 class="titulo" id="t-recente">Produtos dos vídeos</h2>\n'
            f'    {_destaque(por_cod[ordem[0]], est, selo=selo)}\n'
            + (f'    <ul class="trilho" aria-label="Outros produtos dos vídeos">{resto}</ul>\n' if resto else "")
            + '  </section>\n')


def _bloco_ofertas(itens, est, videos) -> str:
    """Desconto do próprio ML (preço riscado lido na API), o maior primeiro. Sem desconto lido, não há bloco."""
    pr = est.get("precos") or {}
    com = sorted((i for i in itens if (pr.get(i["cod"]) or {}).get("desconto_pct")),
                 key=lambda i: -pr[i["cod"]]["desconto_pct"])[:12]
    if not com:
        return ""
    return ('  <section class="ofertas" aria-labelledby="t-ofertas">\n'
            '    <h2 class="titulo" id="t-ofertas">Em oferta no Mercado Livre</h2>\n'
            '    <p class="sub">Desconto que o próprio Mercado Livre mostra, na hora da leitura do preço.</p>\n'
            f'    <ul class="trilho" aria-label="Produtos em oferta">{"".join(_mini(i, est, videos) for i in com)}</ul>\n'
            '  </section>\n')


# 01/12 · aposta 3: "Presentes de Natal", logo abaixo do produto do post. Lista fixa e curta, só de categoria que paga
# 16% ou 12% ao afiliado generalista e que custava até R$ 150 na última leitura do anúncio (afiliado_links.md, 09/10 a
# 28/11). A página não promete o preço de hoje: ele só aparece quando a API o lê (_preco). Petisco (Churu) fora:
# alimento pode pagar 0%. Métrica: clique ÷ visita de fora no contador (base 1 em 59 = 1,7% até 01/12).
NATAL = ("1TGv8Ad", "1JCnTgF", "1mH7zn2", "25uLCyz", "2ce9rap")


def _bloco_natal(itens, est, videos) -> str:
    por_cod = {i["cod"]: i for i in itens}
    lis = "".join(_mini(por_cod[c], est, videos) for c in NATAL if c in por_cod)
    if not lis:
        return ""
    nl = chr(10)
    return ('  <section class="ofertas natal" aria-labelledby="t-natal">' + nl +
            '    <h2 class="titulo" id="t-natal">Presentes de Natal</h2>' + nl +
            '    <p class="sub">Achados que custavam até R$ 150 na última vez que o canal leu o anúncio. '
            'O preço de hoje é o do Mercado Livre.</p>' + nl +
            f'    <ul class="trilho" aria-label="Presentes de Natal">{lis}</ul>' + nl +
            '    <p class="sub"><a href="natal/">Mais ideias: todos os guias de presentes de Natal</a></p>' + nl +
            _links_natal() + '  </section>' + nl)


# 02/12 · a home liga direto as páginas de busca de dezembro (a bio do TikTok aponta para a home; link interno também
# ajuda o Google a achar as páginas novas). Só entra o que existe na pasta.
NATAL_BUSCAS = (("presente-de-natal-para-pai", "Para pai"), ("presente-de-natal-para-mae", "Para mãe"),
                ("presente-de-natal-para-namorado", "Para namorado"), ("presente-de-natal-para-avos", "Para avós"),
                ("presente-de-natal-para-crianca", "Para criança"),
                ("presente-de-natal-para-a-familia-toda", "Para a família toda"),
                ("presente-de-natal-para-quem-tem-tudo", "Para quem tem tudo"),
                ("presente-de-casa-nova", "Casa nova"))


def _links_natal(e=html.escape) -> str:
    lis = "".join(f'<li><a href="natal/{s}">{e(t)}</a></li>' for s, t in NATAL_BUSCAS
                  if (AQUI / "natal" / f"{s}.html").is_file())
    return f'    <ul class="natal-links" aria-label="Presente de Natal por pessoa">{lis}</ul>\n' if lis else ""


# 17/10 · ponte canal → guia: os vídeos de chamada do guia (cep_guia, cartao_luhn_guia, cpf_identidade_guia) mandam à
# bio, e a bio é esta página. O guia é produto PRÓPRIO do canal (Kiwify), não afiliado: faixa compacta no cabeçalho,
# rótulo "Do próprio canal", link do checkout com UTM e data-cod="guia" (o contador soma c-guia no clique). Faixa e não
# cartão: o botão do destaque acabava em 544 px a 375×600 (G8, folga de 56 px); um cartão empurrava para fora da dobra.
GUIA = {"cod": "guia", "titulo": "Guia de Claude Code em PDF", "preco": "R$ 39,90",
        "link": "https://pay.kiwify.com.br/LClZD5P?utm_source=tiktok&utm_medium=bio&utm_campaign=vitrine"}


# 28/11 · a faixa leva primeiro ao conteúdo GRÁTIS (capítulos no site + amostra em PDF) e só depois à compra: o
# checkout direto deu 34 visitas e 0 clique (monitor_venda --trafego, 28/11). O a.guia (compra) segue idêntico.
GUIA_GRATIS = {"cod": "guia-gratis", "texto": "Aprenda grátis: amostra e artigos de Claude Code", "rotulo": "Ler",
               "link": "https://guia.agrodocai.com.br/?utm_source=tiktok&utm_medium=bio&utm_campaign=vitrine"}


# 06/12 · «Os números que você carrega» (Kiwify xSlHo11, R$ 19,90) é o produto do tema dos vídeos de DDD, data do pneu e
# CPF e não estava na bio: 0 visita (vendas_05dez/DIAGNOSTICO.md §1). A faixa leva à página própria (que tem o checkout),
# com UTM de bio; o contador soma c-numeros no clique. Linha só de texto, 44 px, logo DEPOIS do destaque do vídeo, para não empurrar o botão dele da dobra (G8).
NUMEROS = {"cod": "numeros", "texto": "Os números que você carrega: CPF, CEP, cartão (guia em PDF)", "rotulo": "R$ 19,90",
           "link": "https://funis-casa.ranqia-api.workers.dev/numeros/?utm_source=tiktok&utm_medium=bio&utm_campaign=vitrine"}


# 09/12 · fila dinheiro «Páginas de isca no ar»: a isca grátis do MESMO produto (checklist de 1 página, captura de
# e-mail em /api/isca) logo abaixo da faixa paga, com ?o=vitrine (origem da bio do TikTok). Mesma linha de 44 px, abaixo
# do destaque do vídeo: não mexe na dobra (G8). O contador soma c-isca-numeros no clique.
ISCA_NUMEROS = {"cod": "isca-numeros", "texto": "Grátis: checklist de 10 minutos do que está registrado em seu nome",
                "rotulo": "PDF", "link": "https://funis-casa.ranqia-api.workers.dev/isca/numeros/?o=vitrine"}


def _bloco_numeros(n=NUMEROS, e=html.escape, isca=ISCA_NUMEROS) -> str:
    if not n:
        return ""
    linhas = [n] + ([isca] if isca else [])
    return "".join(f'    <a class="numeros" href="{e(x["link"])}" data-cod="{e(x["cod"])}" rel="noopener">'
                   f'<strong>{e(x["texto"])}</strong> <span class="guia-preco">{e(x["rotulo"])}</span></a>\n'
                   for x in linhas)


def _destaque_natal() -> str:
    """01/12 · o carrossel do TikTok diz «Na bio: achado nº N» e a bio aponta para esta home: o destaque no topo leva à
    página numerada (natal/amigo-secreto-ate-50-reais), visível na 1ª tela do celular. Só aparece se a página existe."""
    if not (AQUI / "natal" / "amigo-secreto-ate-50-reais.html").is_file():
        return ""
    return ('    <a class="destaque" href="natal/amigo-secreto-ate-50-reais">'
            '<strong>Amigo secreto até R$ 50: achados numerados</strong> <span class="guia-ler">Ver →</span></a>\n')


def _bloco_guia(g=GUIA, e=html.escape, gr=GUIA_GRATIS) -> str:
    if not g:
        return ""
    gratis = (f'    <a class="guia-gratis" href="{e(gr["link"])}" data-cod="{e(gr["cod"])}" rel="noopener">'
              f'<strong>{e(gr["texto"])}</strong> <span class="guia-ler">{e(gr["rotulo"])}</span></a>\n') if gr else ""
    return (gratis + f'    <a class="guia" href="{e(g["link"])}" data-cod="{e(g["cod"])}" rel="noopener">'
            f'<span class="guia-selo">Do próprio canal</span> <strong>{e(g["titulo"])}</strong> '
            f'<span class="guia-preco">{e(g["preco"])}</span></a>\n')


# 20/10 · Amazon na bio (decisão do córtex; Marcello 20/10: "não entrou nem 1 centavo de nada ainda"). Os links vêm do
# CSV etiquetado em 01/10 (dados/afiliados/amazon_13_produtos_01out.csv), só dos temas que foram ao ar (log da esteira:
# lapis 28/09, cep_regioes 29/09, miojo, lata e caneta 30/09). Sem preço e sem foto: o preço do CSV é de 01/10 e o
# Contrato Operacional dos Associados BR só admite preço/imagem atual da própria Amazon; a comissão do CSV nunca entra
# (o repo é público). A declaração é a da cláusula 5 do Contrato Operacional, literal (lida em 20/10 em
# associados.amazon.com.br/help/operating/agreement). B00004Z5SN (Avery endereço) fora: HTTP 500 em 2 de 3 leituras
# de 20/10 (saida/explicador/amazon_bio_20out_links.txt).
AMAZON_CSV = AGRODOC / "dados" / "afiliados" / "amazon_13_produtos_01out.csv"
AMAZON_TAG = "puxandoofio-20"
AMAZON_FORA = {"B00004Z5SN": "HTTP 500 em 2 de 3 leituras (20/10)"}
AMAZON_TEMAS = {"lapis": "Do vídeo do lápis", "caneta": "Do vídeo da caneta BIC", "cep_regioes": "Do vídeo do CEP",
                "lata": "Do vídeo da lata", "miojo": "Do vídeo do miojo"}
AMAZON_DECLARACAO = "Como participante do Programa de Associados da Amazon, sou remunerado pelas compras qualificadas efetuadas."


def amazon_itens(caminho: Path = AMAZON_CSV) -> list:
    """Linhas do CSV com tema que foi ao ar, link com a tag e ASIN fora de AMAZON_FORA, na ordem dos temas."""
    import csv
    try:
        linhas = list(csv.DictReader(caminho.open(encoding="utf-8")))
    except OSError:
        return []
    ok = [r for r in linhas if r.get("tema") in AMAZON_TEMAS and r.get("asin") not in AMAZON_FORA
          and f"tag={AMAZON_TAG}" in (r.get("link") or "") and (r.get("link") or "").startswith("https://www.amazon.com.br/dp/")]
    ordem = list(AMAZON_TEMAS)
    return sorted(ok, key=lambda r: (ordem.index(r["tema"]), int(r.get("n") or 0)))


def _bloco_amazon(linhas, e=html.escape) -> str:
    if not linhas:
        return ""
    lis = "".join(
        f'<li class="amz" data-cod="amz-{e(r["asin"])}"><p class="selo-video">{e(AMAZON_TEMAS[r["tema"]])}</p>'
        f'<h3>{e(r["produto"])}</h3><p class="neutro">Preço e frete na Amazon</p>'
        f'<a class="botao" href="{e(r["link"])}" data-cod="amz-{e(r["asin"])}" rel="{REL}">Ver na Amazon '
        f'<span>amazon.com.br</span></a></li>' for r in linhas)
    return ('  <section class="amazon" aria-labelledby="t-amazon">\n'
            '    <h2 class="titulo" id="t-amazon">Dos vídeos, na Amazon</h2>\n'
            f'    <p class="sub">{e(AMAZON_DECLARACAO)}</p>\n'
            f'    <ul class="trilho" aria-label="Produtos dos vídeos na Amazon">{lis}</ul>\n'
            '  </section>\n')


def _bloco_shopee(e=html.escape) -> str:
    """01/12 · achados da Shopee no molde do bloco Amazon (.amz no trilho); dados únicos em shopee.py."""
    # 🔴 03/12 · importado de outra pasta (vitrine_contador --teste-navegador roda em tools/explicador), o `import shopee`
    # falhava em silêncio e o bloco sumia: o portão via «index.html difere do gerador» desde 01/12. Caminho fixo agora.
    if str(AQUI) not in sys.path:
        sys.path.insert(0, str(AQUI))
    try:
        import shopee as sp
    except ImportError:
        return ""
    linhas = sp.itens()
    if not linhas:
        return ""
    lis = "".join(
        f'<li class="amz" data-cod="{e(p["id"])}"><p class="selo-video">{e(p["categoria"].capitalize())}</p>'
        f'<h3>{e(p["titulo"])}</h3><p class="neutro">Preço e frete na Shopee</p>'
        f'<a class="botao" href="{e(p["link"])}" data-cod="{e(p["id"])}" rel="{REL}">Ver na Shopee '
        f'<span>shopee.com.br</span></a></li>' for p in linhas)
    return ('  <section class="amazon shopee" aria-labelledby="t-shopee">\n'
            '    <h2 class="titulo" id="t-shopee">Achados na Shopee</h2>\n'
            f'    <p class="sub"><strong>#publi</strong> · {e(sp.DECLARACAO)}</p>\n'
            f'    <ul class="trilho" aria-label="Achados na Shopee">{lis}</ul>\n'
            '  </section>\n')


def gerar(itens, ns=NS, rec=None, estado=None):
    """index.html. estado=None lê _estado.json (assim gerar(itens, NS, rec) reproduz a página publicada)."""
    e = html.escape
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,64}", ns):
        raise ValueError(f"namespace fora do formato do Abacus: {ns}")
    est = ler_estado() if estado is None else estado
    fora = est.get("fora") or {}
    itens = [i for i in itens if i["cod"] not in fora]
    fila = est.get("fila") or {}
    # a conferência do contador remonta rec pelo bloco, que traz a fila: produto da fila nunca vira post aqui
    rec = [r for r in rec or [] if r["cod"] not in fora and r["cod"] not in set(fila.get("cods") or [])]
    videos = set(COM_POST) | {r["cod"] for r in rec if r.get("tipo") != "carrossel"}   # "Do vídeo" só com vídeo
    cliques = est.get("cliques") or {}
    itens = ordenar(itens, est, videos)
    contagem = {k: 0 for k in CATS}
    for i in itens:
        contagem[i["cat"]] += 1
    n_video = sum(1 for i in itens if i["cod"] in videos)
    n_mais = sum(1 for i in itens if cliques.get(i["cod"]))
    chips = [f'<button type="button" class="chip" data-cat="todos" aria-pressed="true">Todos <span>{len(itens)}</span></button>']
    if n_mais:
        chips.append(f'<button type="button" class="chip" data-cat="mais" aria-pressed="false">Mais clicados <span>{n_mais}</span></button>')
    chips.append(f'<button type="button" class="chip" data-cat="videos" aria-pressed="false">Dos vídeos <span>{n_video}</span></button>')
    for k, rot in CATS.items():
        if contagem[k]:
            chips.append(f'<button type="button" class="chip" data-cat="{k}" aria-pressed="false">{e(rot)} <span>{contagem[k]}</span></button>')
    cards = [_card(i, est, videos, cliques) for i in itens]
    bloco = _bloco_recente(itens, rec, est, videos, fila)
    ofertas = _bloco_natal(itens, est, videos) + _bloco_ofertas(itens, est, videos)
    amz = amazon_itens()
    amazon = _bloco_amazon(amz) + _bloco_shopee()
    publi_amz = (f' Na Amazon: {e(AMAZON_DECLARACAO)}' if amz else "")
    rodape_amz = (" Os produtos da Amazon são vendidos na Amazon, com o preço, o frete e as condições do anúncio na hora "
                  "da compra." if amz else "")
    vendidos_de = est.get("vendidos_de")
    nota_vendidos = (f' "+N vendidos" é o número que o anúncio mostrava em {vendidos_de[8:10]}/{vendidos_de[5:7]} '
                     '(ele só cresce).') if vendidos_de else ""
    contador = js_contador(ns, "visita")
    verif = (f'<meta name="p:domain_verify" content="{e(PINTEREST_VERIFICACAO)}">\n' if PINTEREST_VERIFICACAO else "")
    verif += (f'<meta name="google-site-verification" content="{e(GOOGLE_VERIFICACAO)}">\n' if GOOGLE_VERIFICACAO else "")
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="{REFERRER}">
<meta name="robots" content="noindex">
<title>Puxando o Fio · produtos dos vídeos no Mercado Livre</title>
<meta name="description" content="Os produtos dos vídeos do Puxando o Fio e outros achados, com o link de cada um no Mercado Livre.">
{verif}<link rel="preconnect" href="https://http2.mlstatic.com">
<script>document.documentElement.className+=' js';</script>
<style>{CSS}</style>
</head>
<body>
<p class="publi" id="publi"><strong>Publicidade · links de afiliado</strong> do Mercado Livre (#publi). Se você comprar por eles, o canal pode ganhar comissão, e o preço para você é o mesmo. Na Shopee também: os achados da Shopee são links de afiliado (#publi).{publi_amz}</p>
<main>
  <header>
    <h1>Puxando o Fio</h1>
    <p>Os produtos dos vídeos e outros achados.</p>
    <p class="ia">Os vídeos do canal têm narração com voz sintética (IA).</p>
{_destaque_natal()}{_bloco_guia()}  </header>
{bloco}{_bloco_numeros()}{ofertas}{amazon}  <h2 class="titulo" id="t-todos">Todos os produtos</h2>
  <div class="barra">
    <input id="busca" class="busca" type="search" placeholder="Buscar produto" aria-label="Buscar produto" autocomplete="off">
    <div class="chips" role="group" aria-label="Categorias">{''.join(chips)}</div>
  </div>
  <p id="contagem" class="contagem" aria-live="polite">{len(itens)} produtos</p>
  <ul class="grade" id="grade" aria-labelledby="t-todos">
{chr(10).join(cards)}
  </ul>
  <p id="vazio" class="vazio" hidden>Nenhum produto com esse nome. Tente outra palavra ou outra categoria.</p>
  <footer>
    <p><strong>Quem mantém esta página:</strong> Puxando o Fio, canal de vídeos que explica como as coisas funcionam por dentro. Contato: <a href="https://www.tiktok.com/@puxandoofioo" rel="noopener">@puxandoofioo no TikTok</a>.</p>
    <p>Esta página é do canal, não do Mercado Livre, e não vende nem entrega nada. O guia em PDF do topo é do próprio canal, vendido e entregue pela Kiwify. A venda dos produtos é feita no Mercado Livre: preço, frete, estoque, troca, devolução e garantia são os do anúncio no momento da compra.{rodape_amz}</p>
    <p>Preço, preço riscado e "% OFF" só aparecem quando lidos na API oficial do Mercado Livre, com a data e a hora da leitura em cada produto; com mais de 24 horas, somem.{nota_vendidos} As fotos vêm dos próprios anúncios; os nomes foram resumidos.</p>
    <p>Sem cookies e sem dado pessoal: a página só soma quantas visitas e quantos cliques cada produto recebe, num contador público (Abacus).</p>
  </footer>
</main>
<script>{JS}</script>
<script>{contador}</script>
</body>
</html>
"""


def main():
    itens, fora, erros = montar_itens()
    rec = recentes(itens, n=len(itens))
    fila = na_fila(itens, postados={r["cod"] for r in rec})
    erros += nomes_da_legenda(itens, fila)
    for x in erros:
        print("ERRO:", x)
    print(f"{len(itens)} produtos na página ({sum(i['video'] for i in itens)} com post conferido em 09/10); fora: {fora}")
    if erros:
        return 1
    if "--conferir" in sys.argv:
        return 0
    if "--sitemap" in sys.argv:          # 29/11 · sem rede: só sitemap.xml + robots.txt do que já está em p/
        print("sitemap.xml gravado:", escrever_sitemap(), "URLs")
        return 0
    if "--so-html" in sys.argv:          # sem rede: reescreve index.html da fotografia _estado.json (preço, fila etc.)
        (AQUI / "index.html").write_text(gerar(itens, NS, rec), encoding="utf-8", newline="\n")
        print("index.html regravado de _estado.json:", (AQUI / "index.html").stat().st_size, "bytes")
        print("sitemap.xml gravado:", escrever_sitemap(), "URLs")
        return 0
    if "--links" in sys.argv:
        print("| post | tema | produto (título do cartão) | link |\n|---|---|---|---|")
        for x in links_por_video(itens):
            print(f"| {x['quando']} | {x['tema']} | {x['titulo']} | {x['link']} |")
        return 0
    print("produtos dos vídeos (post mais recente primeiro):",
          ", ".join(f"{r['cod']} ({r['tema']}, {r['postado'][:16]})" for r in rec) or "nenhum post de afiliado achado (bloco fora)")
    print("da fila (render pronto, na ordem da fila):", ", ".join(f"{f['cod']} ({f['tema']})" for f in fila) or "nenhum")
    est = montar_estado(itens, ler_contador="--sem-contador" not in sys.argv, anterior=ler_estado())
    dia = rec[0]["postado"][:10] if rec else ""
    est["fila"] = {"depois_de": [r["cod"] for r in rec if r["postado"][:10] == dia], "cods": [f["cod"] for f in fila]}
    ESTADO.write_text(json.dumps(est, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"preço válido {len(est['precos'])} · com desconto do ML "
          f"{sum(1 for r in est['precos'].values() if r.get('desconto_pct'))} · fora (pausado/sem estoque) "
          f"{len(est['fora'])} · cliques {sum(est['cliques'].values())} ({est['cliques_lido_em']}) · "
          f"vendidos {len(est['vendidos'])} ({est['vendidos_de']})")
    (AQUI / "index.html").write_text(gerar(itens, NS, rec, est), encoding="utf-8", newline="\n")
    print("index.html gravado:", (AQUI / "index.html").stat().st_size, "bytes")
    pin = escrever_pinterest(itens)
    print(f"Pinterest: {pin['paginas']} páginas p/, {pin['no_feed']} no feed.xml (postados com capa), "
          f"{pin['alheios']} itens da rotina preservados; sem capa: {pin['sem_capa']}")
    print("sitemap.xml gravado:", escrever_sitemap(), "URLs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
