"""01/12 · produtos Shopee da vitrine e dos guias de Natal (Marcello, 01/12: «precisamos inundar a internet com nossos
links, tanto da shopee, quanto do ML»).

Fonte: agrodoc saida/canal/afiliado_01dez/SHOPEE_LINKS.md (10 links gerados no portal de afiliados em 01/12, botão
«Obter link»). Título curto sem promessa do vendedor (nada de «cancelamento de ruído» num fone de R$ 40). Sem preço na
página: ele muda e só a Shopee o mostra. A foto do anúncio vem de shopee_fotos.json (lida no portal logado); sem foto,
o cartão sai só com o texto. Uma lista só: natal.py, _gerar.py, os pins e os carrosséis leem daqui (REGRA #-1).
"""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
AGRODOC = AQUI.parents[2]
FOTOS = AGRODOC / "saida" / "canal" / "afiliado_01dez" / "shopee_fotos.json"
DECLARACAO = ("Sou afiliado da Shopee: se você comprar pelo link, o canal recebe comissão, e o preço para você é o "
              "mesmo. Preço, frete e estoque são os do anúncio na hora da compra.")

# id, título curto, link de afiliado, categoria, guias de Natal (slug), linha «para quem»
ITENS = [
    ("sp01", "Fone de ouvido Bluetooth sem fio", "https://s.shopee.com.br/2qWZXXUYNn", "tecnologia",
     ["presentes-de-natal-tecnologia", "achadinhos-de-natal-mercado-livre"],
     "Presente barato para quem perde o fone toda semana; o anúncio passa de 100 mil vendidos."),
    ("sp02", "Parafusadeira e furadeira 25V sem fio com maleta", "https://s.shopee.com.br/4LLNKLoAQH", "ferramentas",
     ["ferramentas-para-dar-de-presente", "presentes-de-natal-para-ele"],
     "Para quem monta móvel e pendura quadro: vem com uma bateria e maleta."),
    ("sp03", "Omeleteira elétrica dupla Agratto", "https://s.shopee.com.br/60TbJPusuL", "cozinha",
     ["presentes-de-natal-para-a-cozinha"],
     "Café da manhã sem frigideira: faz duas omeletes de uma vez."),
    ("sp04", "Jogo de chave catraca 40 peças com caixa", "https://s.shopee.com.br/1COAOV3wM", "ferramentas",
     ["ferramentas-para-dar-de-presente", "presentes-de-natal-para-quem-tem-carro", "presentes-de-natal-para-ele"],
     "Kit de soquetes para o porta-malas ou a garagem; o anúncio passa de 400 mil vendidos."),
    ("sp05", "Macaquinho fitness de alcinha", "https://s.shopee.com.br/20xSY4VlbK", "fitness",
     ["presentes-de-natal-fitness", "presentes-de-natal-para-ela"],
     "Para quem treina ou caminha no calor de dezembro: peça única, costas abertas."),
    ("sp06", "Fone sem fio TWS com estojo", "https://s.shopee.com.br/30pzjufdkP", "tecnologia",
     ["presentes-de-natal-tecnologia"],
     "O mais barato da lista: lembrança de amigo secreto para quem ouve no ônibus."),
    ("sp07", "Garrafa térmica inox com capa de silicone", "https://s.shopee.com.br/30pzjuoInw", "casa",
     ["presentes-de-natal-fitness", "presentes-de-natal-para-o-verao", "achadinhos-de-natal-mercado-livre"],
     "Água gelada na academia, na praia ou no carro; a capa evita escorregar da mão."),
    ("sp08", "Kit de utensílios de silicone para cozinha", "https://s.shopee.com.br/9zzk4mavBu", "cozinha",
     ["presentes-de-natal-para-a-cozinha", "achadinhos-de-natal-mercado-livre"],
     "Espátula, concha e pegador que não riscam a panela antiaderente."),
    ("sp09", "Pré-treino 300 g sabor tangerina", "https://s.shopee.com.br/2qWZXcB0JG", "fitness",
     ["presentes-de-natal-fitness"],
     "Para quem já usa suplemento; o rótulo lista cafeína, beta-alanina e taurina."),
    ("sp10", "Kit Vonixx V-Floc e Tok Final para lavar o carro", "https://s.shopee.com.br/2LaIwhU5rQ", "carro",
     ["presentes-de-natal-para-quem-tem-carro", "presentes-de-natal-para-ele"],
     "Shampoo e finalizador de marca conhecida para quem lava o carro no sábado."),
]


def fotos() -> dict:
    try:
        d = json.loads(FOTOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: (v or {}).get("foto") for k, v in d.items() if (v or {}).get("foto")}


def itens() -> list:
    f = fotos()
    return [dict(id=i, titulo=t, link=l, categoria=c, guias=gs, para=p, foto=f.get(l))
            for i, t, l, c, gs, p in ITENS if l.startswith("https://s.shopee.com.br/")]


def do_guia(slug: str) -> list:
    return [p for p in itens() if slug in p["guias"]]
