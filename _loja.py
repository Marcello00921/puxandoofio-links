"""A loja da bio (index.html) do Puxando o Fio: HTML, CSS e JS. Quem chama é _gerar.gerar(); os dados, os links, a
etiqueta, o contador e as regras de preço continuam em _gerar.py (recebido aqui como `g`).

Desenho: a marca é o fio puxado, e o fio é a tecnologia da página. Ele sai da marca, segura a etiqueta do produto do
vídeo, vira a costura embaixo da pergunta e segue para o próximo produto conforme a rolagem. Puxar a costura (ou a
etiqueta) descostura o forro e mostra a resposta; os textos e as fontes moram em _fios.py. Sem JS a costura é um
<details> comum; com «reduzir movimento» nada balança, mas puxar continua valendo.
A etiqueta âmbar só existe em preço lido há menos de 24 h: sem leitura válida, o botão diz «Ver preço».
O preço guarda a hora da leitura em data-em (e, em campanha, o fim dela em data-ate); o JS da página tira sozinho o que
venceu, mesmo se o gerador não rodar."""
import datetime as dt
import html
import json

from _fios import FIOS, GENTE

# categoria da loja -> (rótulo, código do produto que ilustra o botão)
CATEGORIAS = {
    "casa": ("Casa e cozinha", "1okN8Be"),
    "tecnologia": ("Tecnologia", "32Ce67P"),
    "moda": ("Moda, beleza e esporte", "1JCnTgF"),
    "ferramentas": ("Ferramentas e carro", "1CJZpoH"),
    "presentes": ("Presentes", "26uyPHY"),
}
# categoria do gerador (e da Shopee) -> categoria da loja
DE_CAT = {"eletrodomesticos": "casa", "cozinha": "casa", "casa": "casa", "pet": "casa",
          "eletronicos": "tecnologia", "escritorio": "tecnologia", "games": "tecnologia", "tecnologia": "tecnologia",
          "beleza": "moda", "esporte": "moda", "fitness": "moda",
          "ferramentas": "ferramentas", "automotivo": "ferramentas", "carro": "ferramentas"}
# o produto manda mais que a categoria de origem
DE_COD = {"1v3Sg8a": "casa", "2nmP3FC": "casa", "32fHhDp": "casa", "1GfPhXz": "casa", "12d4Yia": "moda"}
# também aparecem em «Presentes»
PRESENTES = {"1TGv8Ad", "1JCnTgF", "25uLCyz", "1UfDpUm", "26h1ykX", "26uyPHY", "1wiSSWV", "1qQ7uEq", "1CPQeFQ",
             "2CZHkCm", "24ghTLF", "1rwicCP", "1oAh8DB", "1okN8Be", "12d4Yia", "1EecBV9", "1dMnXoH", "1v3Sg8a",
             "2nmP3FC", "2orRQUj", "2gUWEeF", "1mH7zn2", "2bwrwEt", "sp01", "sp02", "sp03", "sp04", "sp07", "sp08"}
# 15/12 · venda-hoje (saida/dinheiro/chegada_15dez/RESULTADO_VENDA_HOJE.md, item 4): no celular sem o app do ML, o
# meli.la cai na página de perfil e o «Ir para produto» manda à App Store/Play Store; o pedido nunca abre no navegador.
# A Amazon (/dp/<ASIN>?tag=puxandoofio-20) abre com «Comprar agora». Regra: no destaque, se o MESMO produto existe na
# Amazon com a nossa etiqueta, a Amazon é o 1º botão e o ML o 2º. O link do ML não se edita (regra do programa).
# Só entra par conferido à mão (mesmo modelo, mesma marca): código do meli.la → link /dp/ com a tag. Vazio = nada muda.
# 15/12: o destaque é o Kappa Pulse RX (25uLCyz) e a Amazon BR não vende esse modelo (busca de 15/12), então fica vazio.
MESMO_NA_AMAZON: dict = {}
NO_FIO = 5            # produtos dos vídeos que o fio atravessa, além do destaque; as histórias de gente entram no meio
POR_VEZ = 24          # cartões por vez (25 em tela larga, 5 por linha); sem JS aparecem todos

CSS = """
@font-face{font-family:Bricolage;src:url(f/bricolage-grotesque-800.woff2) format("woff2");font-weight:800;font-display:swap}
@font-face{font-family:Atkinson;src:url(f/atkinson-hyperlegible-400.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:Atkinson;src:url(f/atkinson-hyperlegible-700.woff2) format("woff2");font-weight:700;font-display:swap}
:root{color-scheme:light dark;--noite:#0D1326;--fundo:#EDF0F7;--cartao:#fff;--tinta:#141C38;--tinta2:#4A5373;--linha:#D3D9E8;--borda:#7C86A6;
--fio:#FF6A3D;--ambar:#FFC56B;--cta:#FF8A52;--cta2:#FFA06F;--foco:#141C38;--titulo:Bricolage,"Arial Narrow",Arial,sans-serif;--lado:16px;--forro:#0D1326;--noforro:#fff;
--pontos:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='17' height='12'%3E%3Cpath d='M4 8.5 13 3.5' stroke='%23FF6A3D' stroke-width='3.6' stroke-linecap='round'/%3E%3C/svg%3E");
--furos:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='17' height='12'%3E%3Ccircle cx='0' cy='6' r='1.6' fill='%237C86A6'/%3E%3Ccircle cx='17' cy='6' r='1.6' fill='%237C86A6'/%3E%3C/svg%3E")}
@media (prefers-color-scheme:dark){:root{--fundo:#0A0F1F;--cartao:#182140;--tinta:#EEF1FA;--tinta2:#B4BDD8;--linha:#2A355C;--foco:#FFC56B;--forro:#FFC56B;--noforro:#141C38}}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--fundo);color:var(--tinta);font:400 1rem/1.4 Atkinson,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;position:relative}
h1,h2,h3,p,ul{margin:0;padding:0}ul{list-style:none}
h1,h2{font-family:var(--titulo);font-weight:800;letter-spacing:-.025em;line-height:1.05;text-wrap:balance}
h2{font-size:1.375rem}
a,button,input,select{touch-action:manipulation}
:focus-visible{outline:3px solid var(--foco);outline-offset:2px}
[hidden]{display:none!important}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.pular{position:absolute;left:12px;top:-80px;z-index:20;padding:12px 16px;background:var(--ambar);color:var(--noite);font-weight:700;border-radius:8px}
.pular:focus{top:8px}
.dentro{max-width:1152px;margin:0 auto;padding-left:var(--lado);padding-right:var(--lado)}
/* topo: a noite da marca */
.publi{background:#070B17;color:#CDD4E8;font-size:.8125rem;line-height:1.3;padding:6px var(--lado);--foco:#FFC56B}
.publi strong{color:#fff}.publi a{color:inherit;text-underline-offset:2px}
.topo,.barra{box-shadow:0 1px var(--noite)}
.topo{background:var(--noite);color:#fff}
.topo .dentro{display:flex;justify-content:space-between;align-items:flex-start;padding-top:10px}
.topo h1{font-size:1.75rem}
.topo p{margin-top:2px;color:#CDD4E8}
.topo p a{color:inherit;text-decoration:underline;text-underline-offset:3px}
.marca{flex:none;width:34px;height:48px;overflow:visible}
.barra{position:sticky;top:0;z-index:1;padding:10px 0;background:var(--noite);--foco:#FFC56B}
.barra.presa{z-index:6}
.busca{display:block;width:calc(100% - 48px);height:48px;border:0;border-radius:8px;padding:0 14px;background:#fff;color:#141C38;font:inherit;font-size:1.0625rem}
.busca::placeholder{color:#4A5373;opacity:1}
main{padding-bottom:40px}
.abre,.veio{position:relative}
.abre::before,.veio::before{content:"";position:absolute;top:-1px;left:calc(var(--lado)*-1);right:calc(var(--lado)*-1);height:120px;background:var(--noite)}
/* o fio */
.fio{position:absolute;left:0;top:0;z-index:4;width:100%;height:1px;overflow:visible;pointer-events:none}
.fio path{fill:none;stroke:var(--fio);stroke-width:4.4;stroke-linecap:round}
/* etiqueta de preço: só quando há preço lido */
.preco{font-family:var(--titulo);font-weight:800;letter-spacing:-.02em;line-height:1;white-space:nowrap;color:#141C38}
.cond{color:var(--tinta2);font-size:.875rem;line-height:1.3}
.neutro,.expirou .oferta,.cta-p{display:none}
.oferta~.botao .cta-p{display:inline}.oferta~.botao .cta-n{display:none}
.expirou .oferta~.botao .cta-p{display:none}.expirou .oferta~.botao .cta-n{display:inline}
/* cartões */
.foto{display:block;background:#fff}
.foto img{display:block;width:100%;height:100%;object-fit:contain}
/* a costura: a pergunta fica costurada, quem puxa o fio lê a resposta no forro */
.puxa summary{list-style:none;cursor:pointer;display:block;-webkit-tap-highlight-color:transparent}
.puxa summary::-webkit-details-marker{display:none}
.puxa .q{display:block;font-weight:700;line-height:1.2;text-wrap:balance}
.costura{position:relative;display:block;height:44px;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.costura::before,.costura i{content:"";position:absolute;left:24px;right:0;top:16px;height:12px;background:var(--furos) repeat-x}
.costura i{background-image:var(--pontos);clip-path:inset(0 0 0 var(--c,0px))}
.costura b{position:absolute;left:0;top:10px;width:24px;height:24px;border-radius:50%;border:6px solid var(--fio);background:var(--ambar);z-index:2}
.costura svg{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;pointer-events:none;z-index:1}
.costura path{fill:none;stroke:var(--fio);stroke-width:3.6;stroke-linecap:round}
.puxa[open]:not(.mov) .costura{--c:100%}
.puxa[open]:not(.mov) .costura b{left:calc(100% - 24px)}
.dica{display:none}
.resp{overflow:hidden;font-size:.9375rem;line-height:1.4}
.resp p{background:var(--forro);color:var(--noforro);padding:12px;border-radius:0 0 8px 8px}
.card,.mini{position:relative;display:flex;flex-direction:column;background:var(--cartao);border-radius:10px;overflow:hidden}
.card .foto,.mini .foto{aspect-ratio:1;padding:8px}
.card .foto.sem{display:flex;align-items:flex-end;position:relative;padding:14px;background:var(--noite);color:#fff;text-decoration:none;font:800 1.25rem/1.1 var(--titulo);letter-spacing:-.02em}
.foto.sem svg{position:absolute;right:12px;top:12px;width:34px;height:48px}
.corpo{flex:1;display:flex;flex-direction:column;gap:8px;padding:10px}
h3{font-size:1rem;font-weight:700;line-height:1.25}
.card h3{font-size:.9375rem;font-weight:400}.card .puxa:not([open]){margin-bottom:-4px}
.grade .card{content-visibility:auto;contain-intrinsic-size:auto 440px}
.grade .resp{margin:0 -10px}.grade .resp p{border-radius:0;padding:10px;font-size:.875rem}.grade:has(.puxa[open]){align-items:start}
.card .preco,.mini .preco{width:max-content;font-size:1.25rem;padding:8px 10px 7px 25px;border-radius:4px;clip-path:polygon(10px 0,100% 0,100% 100%,10px 100%,0 50%);background:radial-gradient(circle at 14px 50%,var(--cartao) 3px,transparent 3.6px) var(--ambar)}
.card .cond,.mini .cond{margin-top:6px}
.botao{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:50px;margin-top:auto;padding:6px 8px;border-radius:8px;background:var(--cta);color:#0D1326;font-weight:700;font-size:1.0625rem;line-height:1.15;text-align:center;text-decoration:none}
.botao small{font-size:.8125rem;font-weight:400}
.botao:hover{background:var(--cta2)}.botao:active{transform:translateY(1px)}
/* o produto do vídeo: a etiqueta pende do fio sobre a foto */
.destaque,.veio .card{position:relative;display:block;background:var(--cartao);border-radius:14px;overflow:hidden}
.destaque .foto,.veio .card .foto{aspect-ratio:auto;height:148px;padding:32px 150px 4px 12px}
.veio .card .foto.sem{padding:14px 150px 14px 14px}
.selo{position:absolute;z-index:1;left:14px;top:10px;font-size:.875rem;font-weight:700;color:#141C38}
.destaque .corpo,.veio .card .corpo{padding:8px 14px 14px;gap:5px}
.destaque .puxa:not([open]),.veio .puxa:not([open]){margin-bottom:-6px}
.destaque .q,.veio .q{font:800 1.4375rem/1.06 var(--titulo);letter-spacing:-.025em}
.destaque h3,.veio .card h3{font-size:1rem;font-weight:700;line-height:1.2}
.destaque .dica,.veio .dica,.historia .dica{display:block;position:absolute;left:24px;top:10px;height:24px;padding:0 8px;font:700 .875rem/24px Atkinson,system-ui,sans-serif;background:var(--cartao);z-index:1}
.dica::before{content:"Puxe o fio"}.puxa[open] .dica{left:0;padding-left:0}.puxa[open] .dica::before{content:"Fechar"}
.mov .dica{visibility:hidden}
.destaque .preco,.destaque .neutro,.veio .card .preco,.veio .card .neutro,.historia .preco,.historia .neutro{position:absolute;z-index:1;right:20px;top:30px;width:auto;min-width:104px;margin:0;font:800 1.5rem/1 var(--titulo);letter-spacing:-.02em;text-align:center;color:#141C38;padding:34px 13px 14px;border-radius:5px;clip-path:polygon(16px 0,calc(100% - 16px) 0,100% 18px,100% 100%,0 100%,0 18px);background:radial-gradient(circle at 50% 15px,#fff 4px,transparent 4.8px) var(--ambar);transform-origin:50% 15px;transform:rotate(-3deg);touch-action:pan-y;touch-action:pan-x pan-down;user-select:none;-webkit-user-select:none}
.js .destaque .corpo p:is(.preco,.neutro),.js .veio p:is(.preco,.neutro),.js .historia p:is(.preco,.neutro){cursor:grab}
.js .destaque .corpo p:is(.preco,.neutro),.js .veio p:is(.preco,.neutro),.js .historia p:is(.preco,.neutro){will-change:transform}
.espera{opacity:0}
.destaque .neutro.so,.veio .neutro.so,.historia .neutro.so,.destaque.expirou .neutro,.veio .expirou .neutro,.historia .expirou .neutro{display:block}
.destaque .neutro,.veio .card .neutro,.historia .neutro{font-size:1.125rem;background:radial-gradient(circle at 50% 15px,#fff 4px,transparent 4.8px) #DDE3F1}
.destaque .cond,.veio .card .cond{margin:0;font-size:.9375rem}
.destaque .botao,.veio .botao{min-height:54px;font-size:1.1875rem;margin-top:4px}
.destaque .amz~.botao{min-height:48px;font-size:1rem;margin-top:8px;background:transparent;color:inherit;box-shadow:inset 0 0 0 2px var(--cta)}
/* categorias */
.cats{gap:4px;margin:12px calc(var(--lado)*-1) 0;padding:6px calc(var(--lado) - 4px);overflow-x:auto;scrollbar-width:none}
.cats::-webkit-scrollbar,.linhas::-webkit-scrollbar{display:none}
.cats button{flex:0 0 88px;display:flex;flex-direction:column;align-items:center;gap:6px;padding:4px 2px;border:0;background:none;color:inherit;font:700 .875rem/1.15 Atkinson,system-ui,sans-serif;cursor:pointer;border-radius:8px}
.cats i{display:grid;place-items:center;width:64px;height:64px;border-radius:50%;background:#fff;box-shadow:0 0 0 1px var(--linha)}
.cats img{width:44px;height:44px;object-fit:contain}
.cats svg{width:28px;height:40px}
.cats [aria-pressed=true] i{box-shadow:0 0 0 4px var(--fio)}
.cats [aria-pressed=true] span{text-decoration:underline;text-decoration-color:var(--fio);text-decoration-thickness:3px;text-underline-offset:4px}
.js-so{display:none}.js .js-so{display:flex}
@media (max-width:859px){main{overflow-x:clip}}
/* o fio atravessa os produtos dos vídeos e as histórias de gente */
.fio-da-loja{margin-top:34px}
.fio-da-loja h2{font-size:1.875rem;max-width:15ch}
.fio-da-loja>p{margin-top:8px;max-width:30ch;font-size:1.0625rem;color:var(--tinta2)}
.historia>li{position:relative;padding:76px 0 0}
.historia .linha{position:absolute;left:0;top:0;width:1px;height:1px;overflow:visible;pointer-events:none;z-index:3}
.linha path{fill:none;stroke:var(--fio);stroke-width:4.4;stroke-linecap:round}
html:not(.js) .historia>.mini::before{content:"";position:absolute;right:67px;top:20px;height:88px;border-right:4.4px solid var(--fio);z-index:3}
html:not(.js) .historia>.mini:nth-child(even)::before{right:auto;left:64px}
.historia .mini{display:block;background:none;border-radius:0;overflow:visible}
.historia .foto{width:61%;padding:10px;border-radius:12px}
.historia .mini:nth-child(even) .foto{margin-left:auto}
.historia .preco,.historia .neutro{right:10px;top:90px;clip-path:polygon(16px 0,calc(100% - 16px) 0,100% 18px,100% 100%,0 100%,0 18px)}
.historia .mini:nth-child(even) :is(.preco,.neutro){right:auto;left:10px}
.historia .corpo{padding:16px 0 0;gap:6px}
.historia .q{font:800 1.75rem/1.04 var(--titulo);letter-spacing:-.03em}
.historia .dica{background:var(--fundo)}
.historia .resp p{font-size:1.0625rem;padding:16px;border-radius:0 0 12px 12px}
.historia .cond{margin:0}
.historia .botao{margin-top:8px}
.gente{--forro:#FFC56B;--noforro:#141C38;--foco:#FFC56B;color:#fff;margin:64px calc(var(--lado)*-1) 0;padding:124px var(--lado) 30px!important;background:var(--noite)}
.gente+li{margin-top:0}
.historia .gente .q{font-size:2.25rem;line-height:1}
.historia .gente .dica{background:var(--noite)}
.historia .gente .neutro{right:28px;top:38px;font-size:1.5rem;background:radial-gradient(circle at 50% 15px,#0D1326 4px,transparent 4.8px) var(--ambar)}
.historia .fim{padding:72px 120px 0 0;font-size:1.0625rem}
.historia .fim .neutro{right:24px;top:74px;min-width:76px;font-size:1.75rem;background:radial-gradient(circle at 50% 15px,#fff 4px,transparent 4.8px) var(--ambar)}
.fim strong{display:block;font:800 1.5rem/1.08 var(--titulo);letter-spacing:-.025em}
.fim a{display:inline-flex;align-items:center;min-height:48px;color:inherit;font-weight:700;text-underline-offset:3px}
/* trilhos */
.bloco{margin-top:36px}
.cab{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:10px;min-height:48px}
.cab>a{flex:none;padding:12px 0;font-weight:700;text-underline-offset:3px;color:inherit}
.trilho{display:grid;grid-auto-flow:column;grid-auto-columns:158px;gap:10px;overflow-x:auto;margin:0 calc(var(--lado)*-1);padding:0 var(--lado) 6px;scroll-padding:var(--lado);scroll-snap-type:x proximity;scrollbar-width:thin}
.mini{scroll-snap-align:start}
.linhas{display:flex;gap:8px;overflow-x:auto;margin:0 calc(var(--lado)*-1);padding:0 var(--lado) 6px;scrollbar-width:none}
.linhas a{display:flex;align-items:center;min-height:48px;padding:8px 16px;border-radius:8px;background:var(--cartao);color:inherit;font-weight:700;text-decoration:none;white-space:nowrap}
.linhas a:hover,.canal a:hover strong{text-decoration:underline;text-underline-offset:3px}
/* catálogo */
.ordem select{height:48px;border:1px solid var(--borda);border-radius:8px;padding:0 8px;background:var(--cartao);color:inherit;font:inherit}
.conta{margin:-4px 0 12px;color:var(--tinta2);font-size:.9375rem}
.grade{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.vazio{padding:12px 0 28px;font-size:1.0625rem}
.mais,.limpar{display:block;min-height:52px;width:100%;margin-top:14px;border:2px solid var(--tinta);border-radius:8px;background:none;color:inherit;font:700 1.0625rem/1.2 Atkinson,system-ui,sans-serif;cursor:pointer}
.limpar{width:auto;padding:0 18px}
.buscando .abre,.buscando .veio,.buscando .fora,.buscando .fio{display:none}
.buscando .bloco{margin-top:14px}
/* guias e rodapé */
/* 15/12 · ponte bio→guia: a faixa do guia volta ao cabeçalho (a loja de 12/12 a levou ao rodapé, depois de 106 produtos; vitrine_guia_confere reprovava e o placar dizia CHEGADA QUEBRADA). Uma linha só, rola de lado: não empurra o destaque (G8). */
.ct{display:flex;gap:8px;overflow-x:auto;max-width:1152px;margin:0 auto;padding:8px var(--lado) 10px;scrollbar-width:none}
.ct a{flex:none;display:flex;align-items:center;gap:10px;min-height:48px;padding:0 14px;border-radius:8px;background:#ffffff1f;color:#fff;text-decoration:none;white-space:nowrap;font-size:.9375rem}
.ct .guia-selo{display:none}.ct .guia-ler,.ct .guia-preco{font-weight:700;color:#FFB347}
.canal{display:grid;gap:8px}
.canal a{display:flex;align-items:center;gap:14px;min-height:60px;padding:10px 14px;border-radius:8px;background:var(--cartao);color:inherit;text-decoration:none}
.canal .guia-selo{display:none}.canal strong{flex:1;font-size:1rem;line-height:1.25}
.canal .guia-ler,.canal .guia-preco{flex:none;font-weight:700}
.letra{margin-top:36px;padding-top:18px;border-top:1px solid var(--linha);font-size:.9375rem;color:var(--tinta2);max-width:72ch}
.letra h2{font-size:1.25rem;color:var(--tinta);margin-bottom:8px}.letra p{margin-bottom:10px}.letra a{color:inherit}
@media (min-width:560px){.grade{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.canal{grid-template-columns:1fr 1fr}}
@media (min-width:860px){
:root{--lado:24px}
h2{font-size:1.875rem}
.publi{text-align:center}
.topo .dentro{justify-content:flex-start;gap:22px;padding-top:22px;min-height:124px}.topo h1{font-size:2.75rem}.topo p{font-size:1.125rem;margin-top:6px}.marca{width:57px;height:81px}
.barra{margin-top:-104px;margin-bottom:32px;background:none;box-shadow:none;pointer-events:none}.barra.presa{background:var(--noite)}
.busca{width:min(460px,50%);height:52px;margin-left:auto;pointer-events:auto}
.abre::before,.veio::before{left:calc(50% - 50vw);right:calc(50% - 50vw);height:190px}
body{overflow-x:clip}
.destaque,.veio .card{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);min-height:350px}
.destaque .foto,.veio .card .foto{height:auto;padding:50px 220px 20px 36px}
.selo{left:24px;top:20px;font-size:1rem}
.destaque .corpo,.veio .card .corpo{justify-content:center;padding:28px 36px;gap:12px}
.destaque .q,.veio .q{font-size:2.5rem;line-height:1.02}.destaque h3,.veio .card h3{font-size:1.125rem}
.destaque .preco,.destaque .neutro,.veio .card .preco,.veio .card .neutro{right:calc(42.6% + 40px);top:110px;font-size:2rem;padding:42px 18px 20px}
.destaque .neutro,.veio .card .neutro{font-size:1.375rem}
.destaque .cond,.veio .card .cond{font-size:1.0625rem}
.destaque .botao,.veio .botao{margin-top:6px;min-height:60px}
.cats{justify-content:center;gap:18px;margin-top:24px}.cats button{flex-basis:118px;font-size:1rem}.cats i{width:84px;height:84px}.cats img{width:58px;height:58px}
.bloco{margin-top:64px}
.fio-da-loja{margin-top:60px}.fio-da-loja h2{font-size:3.25rem;line-height:.98}.fio-da-loja>p{font-size:1.1875rem}
.historia .mini{display:grid;grid-template-columns:1fr 1fr;gap:88px;align-items:center;padding-top:104px}
.historia .foto{width:360px;max-width:74%;padding:20px}
.historia .mini:nth-child(even) .foto{order:2}
.historia .corpo{padding:0;gap:10px}.historia .q{font-size:2.625rem;line-height:1}.historia .botao{width:300px;min-height:56px;margin-top:10px}
.historia .preco,.historia .neutro{right:auto;left:calc(50% - 168px);top:128px;font-size:1.75rem;padding:40px 16px 18px}.historia .neutro{font-size:1.25rem}
.historia .mini:nth-child(even) :is(.preco,.neutro){left:calc(50% + 34px)}
.gente{margin:104px calc(50% - 50vw) 0;padding:72px calc(50vw - 50%) 64px!important}
.historia .gente .q{font-size:4rem;line-height:.96;max-width:17ch}.gente .puxa{max-width:860px}.historia .gente .resp p{font-size:1.1875rem;padding:22px 24px}
.historia .gente .neutro{left:auto;right:calc(50vw - 50% + 40px);top:92px;font-size:2.25rem;padding:46px 22px 22px}
html:not(.js) .historia>.mini::before{display:none}
.historia .fim{padding:104px 0 0}.historia .fim .neutro{left:calc(50% - 168px);top:100px;font-size:2.25rem}.fim strong{font-size:2.25rem;max-width:15ch}.fim a{font-size:1.125rem;margin-top:6px}
.trilho{grid-auto-columns:calc((100% - 56px)/5);gap:14px;margin:0;padding:0 0 6px}
.linhas{flex-wrap:wrap;margin:0;padding:0}
.grade{grid-template-columns:repeat(5,minmax(0,1fr))}
.mais{width:auto;padding:0 32px;margin:22px auto 0}
}
@keyframes puxa{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes chama{0%,60%,100%{transform:none}30%{transform:translateX(26px)}78%{transform:translateX(12px)}}
@media (prefers-reduced-motion:no-preference){
.fio.anda path{stroke-dasharray:1;animation:puxa .7s cubic-bezier(.3,.7,.2,1) both}
.anda~main .abre .puxa:not([open]) b,.anda~main .veio .puxa:not([open]) b{animation:chama 1.3s ease-in-out 1.5s 1}
}
"""

JS = r"""
(function(){
  var D=document, agora=Date.now(), main=D.querySelector('main'), barra=D.querySelector('.barra'), svg=D.querySelector('.fio');
  var todos=function(s,r){return [].slice.call((r||D).querySelectorAll(s));};
  // preço com mais de 24 h, ou de campanha encerrada, some: a página pode ficar no ar sem o gerador rodar
  todos('[data-em]').forEach(function(p){
    if(!(agora-Date.parse(p.getAttribute('data-em'))<864e5)||agora>=Date.parse(p.getAttribute('data-ate')||'')){
      p.closest('[data-cod]').classList.add('expirou');
    }
  });
  var temPreco=function(c){return !!c.querySelector('[data-preco]')&&!c.classList.contains('expirou');};
  todos('.ofertas').forEach(function(s){
    todos('.mini',s).forEach(function(m){m.hidden=!temPreco(m);});
    s.hidden=!s.querySelector('.mini:not([hidden])');
  });
  var sem=function(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();};
  var grade=D.getElementById('grade'), cards=todos('.card',grade), bts=todos('.cats button');
  var busca=D.getElementById('busca'), ordem=D.getElementById('ordem'), conta=D.getElementById('contagem');
  var vazio=D.getElementById('vazio'), mais=D.getElementById('mais'), titulo=D.getElementById('t-todos');
  var cat='todos', passo=innerWidth<860?__POR_VEZ__:__POR_VEZ__+1, lim=passo;
  if(cards.filter(temPreco).length<2){ordem.parentNode.hidden=true;}
  // o fio: um trecho por etiqueta. A geometria fica guardada e só se mede de novo quando a página muda de altura
  var calmo=matchMedia('(prefers-reduced-motion:reduce)').matches, trechos=[], rodando=false, lento=0, leve=false, antes=0, ultY=scrollY, dedo=null;
  var ver=function(x){return x.offsetWidth>0;};
  function montar(){
    var et=todos('.veio .preco,.veio .neutro,.abre .preco,.abre .neutro').filter(ver)[0];
    svg.style.display=et?'':'none';
    trechos=[];
    if(et){trechos.push({et:et,li:D.body,path:svg.firstElementChild,de:D.querySelector('.marca'),marca:true,caixa:et.closest('li,article'),p:1});}
    todos('.historia>li').forEach(function(li){
      var e=todos('.preco,.neutro',li).filter(ver)[0], a=trechos[trechos.length-1];
      if(!e||!a){return;}
      var s=li.querySelector('.linha');
      if(!s){
        s=D.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('class','linha');s.setAttribute('aria-hidden','true');
        s.appendChild(D.createElementNS('http://www.w3.org/2000/svg','path')).setAttribute('pathLength','1');
        li.appendChild(s);
      }
      var c=a.caixa.querySelector('.costura');
      if(c){trechos.push({et:e,li:li,caixa:li,path:s.firstChild,de:c,p:li.chegou||calmo?1:0});}
    });
    trechos.forEach(function(s){s.a=s.va=s.ox=s.oy=s.vx=s.vy=s.w=s.vw=0;if(s.p<1){s.et.classList.add('espera');}});
  }
  function medir(){
    var vw=D.documentElement.clientWidth;
    trechos.forEach(function(s){
      var r=s.li.getBoundingClientRect(), d=s.de.getBoundingClientRect(), k=s.caixa.getBoundingClientRect();
      s.topo=r.top+scrollY;
      s.x1=s.marca?d.left-r.left+d.width*.79:d.right-r.left-2;
      s.y1=s.marca?d.top-r.top+d.height*.98:d.top-r.top+d.height/2;
      s.x2=k.left-r.left+s.et.offsetLeft+s.et.offsetWidth/2;
      s.y2=k.top-r.top+s.et.offsetTop+15;
      s.xm=Math.min(s.x1+(vw<860?14:46),vw-5-r.left);
    });
    trechos.forEach(riscar);
  }
  function girar(s){s.et.style.transform='translate('+s.ox.toFixed(1)+'px,'+s.oy.toFixed(1)+'px) rotate('+(-3+s.a*57.3).toFixed(2)+'deg)';}
  function riscar(s){
    var x=s.x2+s.ox, y=s.y2+s.oy, h=y-s.y1, d='M'+s.x1+' '+s.y1, w=s.w, m=s.xm, b;
    if(s.marca){d+='C'+(s.x1+9+w)+' '+(s.y1+h*.22)+' '+(s.x1-7+w)+' '+(s.y1+h*.34)+' '+(s.x1+w*.6)+' '+(s.y1+h*.5)+'S'+x+' '+(y-h*.3)+' '+x+' '+y;}
    else{
      b=Math.max(6,s.y1+40);h=y-b;
      d+='C'+(m-2)+' '+s.y1+' '+m+' '+(s.y1+12)+' '+(m+w*.3)+' '+(s.y1+40)+'C'+(m+w)+' '+(s.y1+40+(b-s.y1-40)*.35)+' '+(m-w)+' '+(s.y1+40+(b-s.y1-40)*.65)+' '+m+' '+b+'C'+m+' '+(b+h*.6)+' '+x+' '+(y-h*.7)+' '+x+' '+y;
    }
    s.path.setAttribute('d',d);
    if(!s.marca){s.path.style.strokeDasharray=s.p<1?'1 1':'none';s.path.style.strokeDashoffset=s.p<1?1-s.p:0;s.path.style.visibility=s.p>0?'':'hidden';s.path.parentNode.style.willChange=s.p>0&&s.p<1?'transform':'';}
    girar(s);
  }
  function naTela(s){var y=scrollY;return s.topo+s.y2+260>y&&s.topo+s.y1<y+innerHeight+40;}
  function vista(s){var y=scrollY, e=s.topo+s.y2;return e>y-110&&e<y+innerHeight+20;}
  function chegar(s){s.p=1;s.li.chegou=true;s.et.classList.remove('espera');if(!calmo&&!leve){s.a=.34;s.va=-2;}}
  function quadro(t){
    var dt=Math.min(.032,(t-antes)/1000||.016), vivo=false;antes=t;
    trechos.forEach(function(s){
      if(!(s.w||s.vw||s.oy||s.ox||s.vy?naTela(s):vista(s))){return;}
      s.va+=(-62*s.a-3.4*s.va)*dt;s.a+=s.va*dt;
      s.vw+=(-150*s.w-7*s.vw)*dt;s.w+=s.vw*dt;
      if(dedo&&dedo.s===s){s.ox=dedo.ox;s.oy=dedo.oy;}
      else{s.vx+=(-260*s.ox-11*s.vx)*dt;s.ox+=s.vx*dt;s.vy+=(-260*s.oy-11*s.vy)*dt;s.oy+=s.vy*dt;}
      if(Math.abs(s.a)+Math.abs(s.va)*.2<.004&&Math.abs(s.w)+Math.abs(s.vw)*.1<.2&&Math.abs(s.ox)+Math.abs(s.oy)+Math.abs(s.vy)*.1<.2&&!(dedo&&dedo.s===s)){
        if(s.a||s.w||s.oy||s.ox){s.a=s.va=s.w=s.vw=s.ox=s.oy=s.vx=s.vy=0;riscar(s);}
        return;
      }
      vivo=true;
      // só o balanço: a etiqueta gira na própria camada, sem redesenhar o fio
      if(s.w||s.ox||s.oy){riscar(s);}else{girar(s);}
    });
    rodando=vivo;if(vivo){requestAnimationFrame(quadro);}
  }
  function mexer(){if(!rodando&&!(calmo&&!dedo)){rodando=true;antes=performance.now();requestAnimationFrame(quadro);}}
  var pedido=false;
  // celular que não acompanha: depois de alguns quadros lentos na rolagem, cada trecho do fio passa a chegar inteiro, de
  // uma vez e sem balanço. Puxar com o dedo continua igual
  var ultT=0;
  function rolou(t){
    pedido=false;
    if(t&&!leve){var q=t-ultT;ultT=t;if(q<400){lento=Math.max(0,lento+(q>34?1:-1));leve=lento>5;}}
    var d=Math.max(-60,Math.min(60,scrollY-ultY)), ponta=scrollY+innerHeight*.74;ultY=scrollY;
    trechos.forEach(function(s){
      if(s.p<1){
        var p=Math.max(s.p,Math.min(1,(ponta-s.topo-s.y1)/(s.y2-s.y1)));
        if(leve&&p>.25){p=1;}else if(leve){return;}
        if(p!==s.p){if(p===1||!s.p){s.p=p;if(p===1){chegar(s);}riscar(s);}else{s.p=p;s.path.style.strokeDashoffset=1-p;}}
      }
      if(!calmo&&!leve&&Math.abs(d)>3&&vista(s)){s.va=Math.max(-5,Math.min(5,s.va-d*.022));}
    });
    mexer();
  }
  function fio(){montar();medir();rolou();}

  // a costura: puxar (ou tocar) descostura o forro e mostra a resposta
  var gesto=null, soltou=0;
  var treme=function(n){if(!calmo&&navigator.vibrate){try{navigator.vibrate(n);}catch(e){}}};
  function por(d,x,dy,w,alt){
    var c=d.querySelector('.costura'), u=Math.floor(x*.86/17)*17, p=c.querySelector('path');
    if(!p){p=c.appendChild(D.createElementNS('http://www.w3.org/2000/svg','svg')).appendChild(D.createElementNS('http://www.w3.org/2000/svg','path'));}
    if(x>=w){u=w+24;}
    if(u>(d.u||0)&&gesto){treme(5);}
    d.u=u;
    c.style.setProperty('--c',u+'px');
    c.querySelector('b').style.transform='translate('+x+'px,'+dy+'px)';
    p.setAttribute('d',x>=w?'':'M'+(u+24)+' 22Q'+((u+x+36)/2)+' '+(22+dy*.5+9)+' '+(x+12)+' '+(22+dy));
    d.querySelector('.resp').style.height=alt*Math.min(1,x/w)+'px';
  }
  function comecar(d){
    var c=d.querySelector('.costura');
    d.classList.add('mov');d.open=true;d.u=0;
    return {w:c.clientWidth-24,alt:d.querySelector('.resp').scrollHeight};
  }
  function limpar(d,aberto){
    var c=d.querySelector('.costura'), p=c.querySelector('svg');
    d.open=aberto;d.classList.remove('mov');c.style.removeProperty('--c');
    c.querySelector('b').style.transform='';d.querySelector('.resp').style.height='';if(p){p.remove();}
  }
  function levar(d,m,x,dy,ate){
    var t0=0, dur=calmo?0:ate?380:240;
    if(!dur){limpar(d,ate);return;}
    requestAnimationFrame(function q(t){
      t0=t0||t;var k=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-k,3);
      por(d,x+((ate?m.w:0)-x)*e,dy*(1-e),m.w,m.alt);
      if(k<1){requestAnimationFrame(q);return;}
      limpar(d,ate);
      if(ate){
        treme(14);
        // o puxão corre pelo fio e chega na próxima etiqueta
        trechos.forEach(function(s){if(d.contains(s.de)){s.vw=150;s.va=3;if(s.p<1&&s.p>.4){chegar(s);}}});mexer();
      }
    });
  }
  function alternar(d){
    if(d.classList.contains('mov')){return;}
    var aberto=d.open, m=comecar(d);levar(d,m,aberto?m.w:0,0,!aberto);
  }
  main.addEventListener('pointerdown',function(e){
    var c=e.target.closest('.costura'), et=e.target.closest('.preco,.neutro'), s;
    if(e.button||gesto||dedo){return;}
    if(c&&!c.closest('details').open){gesto={d:c.closest('details'),c:c,x:e.clientX,y:e.clientY,id:e.pointerId};return;}
    s=et&&trechos.filter(function(x){return x.et===et;})[0];
    if(s){e.preventDefault();dedo={s:s,x:e.clientX,y:e.clientY,ox:0,oy:0,id:e.pointerId};}
  });
  addEventListener('pointermove',function(e){
    var dx, dy, g=gesto;
    if(g&&e.pointerId===g.id){
      dx=e.clientX-g.x;dy=Math.max(-34,Math.min(34,e.clientY-g.y));
      if(!g.m){if(dx<6){return;}g.m=comecar(g.d);try{g.c.setPointerCapture(g.id);}catch(x){}}
      g.px=Math.max(0,Math.min(g.m.w-1,dx));g.py=dy;por(g.d,g.px,dy,g.m.w,g.m.alt);
    }else if(dedo&&e.pointerId===dedo.id){
      dedo.ox=Math.max(-46,Math.min(46,(e.clientX-dedo.x)*.6));dedo.oy=Math.max(-12,Math.min(64,(e.clientY-dedo.y)*.6));
      if(Math.abs(dedo.ox)+Math.abs(dedo.oy)>4){dedo.foi=true;}
      mexer();
      if(dedo.oy>40){var d=dedo.s.caixa.querySelector('.puxa');dedo.s.va=2;dedo=null;if(d&&!d.open){alternar(d);}}
    }
  });
  function largar(e){
    var g=gesto, s=dedo, d;
    if(g&&e.pointerId===g.id){
      gesto=null;
      if(g.m){soltou=Date.now();levar(g.d,g.m,g.px,g.py,e.type==='pointerup'&&g.px>g.m.w*.4);}
    }
    if(s&&e.pointerId===s.id){
      dedo=null;d=s.s.caixa.querySelector('.puxa');
      if(!s.foi&&e.type==='pointerup'&&d){if(!calmo){s.s.va=3;}alternar(d);}
      if(calmo){s.s.ox=s.s.oy=0;riscar(s.s);}else{mexer();}
    }
  }
  addEventListener('pointerup',largar);addEventListener('pointercancel',largar);
  main.addEventListener('click',function(e){
    var s=e.target.closest('summary');
    if(!s){return;}
    e.preventDefault();
    if(Date.now()-soltou>350){alternar(s.parentNode);}
  });
  // passar o dedo por cima do fio dedilha
  var ux=null;
  function dedilhar(e){
    var t=e.touches?e.touches[0]:e, x=t.clientX, y=t.clientY+scrollY;
    if(ux!==null&&!calmo){trechos.forEach(function(s){
      var m=s.marca?s.x1:s.xm+s.li.getBoundingClientRect().left, a=y-s.topo;
      if(a>s.y1&&a<s.y2&&s.p===1&&(ux-m)*(x-m)<=0&&ux!==x){s.vw=Math.max(-220,Math.min(220,(x-ux)*16));s.va+=.8;mexer();}
    });}
    ux=x;
  }
  addEventListener('touchmove',dedilhar,{passive:true});addEventListener('touchstart',function(){ux=null;},{passive:true});
  addEventListener('mousemove',dedilhar,{passive:true});
  addEventListener('scroll',function(){if(!pedido){pedido=true;requestAnimationFrame(rolou);}},{passive:true});
  function aplicar(){
    var ps=sem(busca.value).split(/\s+/), q=ps[0]!=='', n=0, m=0;
    cards.forEach(function(c){
      var t=c.getAttribute('data-q');
      var ok=(cat==='todos'||(' '+c.getAttribute('data-cat')+' ').indexOf(' '+cat+' ')>=0)&&ps.every(function(p){return t.indexOf(p)>=0;});
      if(ok){n++;if(temPreco(c)){m++;}}
      c.hidden=!ok||n>lim;
    });
    D.body.classList.toggle('buscando',q||cat!=='todos');
    var b=bts.filter(function(x){return x.getAttribute('data-cat')===cat;})[0];
    titulo.textContent=q?'Resultado da busca':cat==='todos'?'Todos os produtos':b.textContent;
    conta.textContent=n+(n===1?' produto':' produtos')+(ordem.value&&n?(m?', '+m+' com preço; os outros vêm depois':', nenhum com preço agora'):'');
    vazio.hidden=n>0; mais.hidden=n<=lim;
    mais.textContent='Mostrar mais '+Math.min(passo,n-lim);
    fio();
  }
  function ordenar(){
    var s=ordem.value==='maior'?-1:1, l=cards.map(function(c){return {c:c,i:+c.getAttribute('data-i'),v:ordem.value&&temPreco(c)?+c.querySelector('[data-preco]').getAttribute('data-preco'):null};});
    l.sort(function(a,b){return (a.v===null)-(b.v===null)||(a.v-b.v)*s||a.i-b.i;});
    cards=l.map(function(x){grade.appendChild(x.c);return x.c;});
    lim=passo;aplicar();
  }
  function escolher(novo){
    cat=novo;lim=passo;
    bts.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-cat')===cat);});
    aplicar();
  }
  // filtrar lá embaixo leva de volta ao começo da lista
  function subir(){if(scrollY>main.offsetTop){scrollTo(0,main.offsetTop-barra.offsetHeight);}}
  cards.forEach(function(c,i){c.setAttribute('data-i',i);});
  bts.forEach(function(b){b.addEventListener('click',function(){escolher(b.getAttribute('data-cat'));});});
  busca.addEventListener('input',function(){lim=passo;aplicar();subir();});
  busca.form.addEventListener('submit',function(e){e.returnValue=false;busca.blur();});
  ordem.addEventListener('change',ordenar);
  mais.addEventListener('click',function(){
    var i=lim, a;lim+=passo;aplicar();
    a=cards.filter(function(c){return !c.hidden;})[i];
    if(a){a.querySelector('.botao').focus({preventScroll:true});}
  });
  D.getElementById('limpar').addEventListener('click',function(){busca.value='';escolher('todos');busca.focus();});
  // ?v=<código do meli.la>: o produto do link abre no topo, no lugar do destaque
  var v=(/[?&]v=([A-Za-z0-9]+)/.exec(location.search)||[])[1];
  var alvo=v&&cards.filter(function(c){return c.getAttribute('data-cod')===v;})[0];
  if(alvo){
    var sec=D.createElement('section'), ul=D.createElement('ul'), c=alvo.cloneNode(true), img=c.querySelector('img'), ab=D.querySelector('.abre');
    sec.className='veio';sec.setAttribute('aria-label','O produto do vídeo');
    c.hidden=false;
    c.insertAdjacentHTML('afterbegin','<p class="selo">O produto do vídeo</p>');
    if(img){img.removeAttribute('loading');}
    ul.appendChild(c);sec.appendChild(ul);main.insertBefore(sec,main.firstElementChild);
    if(ab){ab.hidden=true;}
  }
  var h=decodeURIComponent((location.hash||'').slice(1)), velhas=__VELHAS__;
  h=velhas[h]||h;
  if(bts.some(function(b){return b.getAttribute('data-cat')===h;})){escolher(h);}else{aplicar();}
  svg.classList.add('anda');
  if(!calmo&&trechos[0]&&trechos[0].marca){trechos[0].a=.3;setTimeout(function(){if(trechos[0]){trechos[0].va=-3;mexer();}},500);}
  addEventListener('resize',medir);addEventListener('load',medir);
  if(D.fonts&&D.fonts.ready){D.fonts.ready.then(medir);}
  if(window.ResizeObserver){var ro=new ResizeObserver(medir);todos('.historia,.abre,.veio').forEach(function(x){ro.observe(x);});}
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(e){barra.classList.toggle('presa',!e[0].isIntersecting);}).observe(D.querySelector('.topo'));
  }
})();
"""

# a marca: o fio vira ponto de interrogação e a ponta solta desce (mesmo desenho do avatar do canal)
MARCA = ('<svg class="{c}" viewBox="0 0 38 54" aria-hidden="true" focusable="false"><path d="M5 15C5 6 12 2 19 2s15 5 15 13-7 '
         '11-11 14-5 6-3 10 9 5 10 14" fill="none" stroke="#FF6A3D" stroke-width="5" stroke-linecap="round"/>'
         '<circle cx="5" cy="16" r="4.4" fill="#FFB347"/></svg>')
TOCAR = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4.5v15l12-7.5z" fill="#FF6A3D" '
         'stroke="#FF6A3D" stroke-width="2.5" stroke-linejoin="round"/></svg>')


def _json_js(o) -> str:
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def valido(r, quando) -> bool:
    """Preço de campanha vale até o fim dela, mesmo com menos de 24 h de leitura."""
    ate = r.get("vale_ate")
    return not ate or quando < dt.datetime.fromisoformat(ate)


def _oferta(g, r, e=html.escape) -> str:
    """Etiqueta de preço + condição. O dia da leitura aparece na condição; a hora fica em data-em."""
    if not r:
        return '<p class="neutro so">Ver preço</p>'
    ate = f' data-ate="{e(r["vale_ate"])}"' if r.get("vale_ate") else ""
    antes = ""
    if r.get("preco_antes") and r.get("desconto_pct"):      # só o riscado do próprio Mercado Livre, lido na mesma hora
        antes = (f'<s data-antes="{r["preco_antes"]}">{g.reais(r["preco_antes"])}</s> '
                 f'<b data-off="{r["desconto_pct"]}">{r["desconto_pct"]}% OFF</b> ')
    cond = e(" ".join(x for x in (r.get("condicao"), r.get("ou"), f"Preço de {dt.datetime.fromisoformat(r['lido_em']):%d/%m}, pode mudar.") if x)).replace("R$ ", "R$\u00a0")
    return (f'<div class="oferta"><p class="preco" data-preco="{r["preco"]}" data-em="{e(r["lido_em"])}"{ate}>'
            f'<span class="sr">Preço: </span>{g.reais(r["preco"])}</p><p class="cond">{antes}{cond}</p></div>'
            '<p class="neutro">Ver preço</p>')


def _puxa(pergunta, resposta, e=html.escape) -> str:
    """A pergunta costurada. <details>: abre sem JS e com teclado; o JS deixa puxar com o dedo."""
    return (f'<details class="puxa"><summary><span class="q">{e(pergunta, quote=False)}</span> <span class="costura" aria-hidden="true">'
            f'<i></i><b></b><span class="dica"></span></span></summary><div class="resp"><p>{e(resposta, quote=False)}</p></div></details>')


def _corpo(g, p, r, e=html.escape, fio=True) -> str:
    f = FIOS.get(p["cod"]) if fio else None
    return (f'<div class="corpo">{_puxa(*f[:2]) if f else ""}<h3>{e(p["titulo"])}</h3>{_oferta(g, r)}'
            f'<a class="botao" href="{e(p["href"])}" data-cod="{e(p["cod"])}" rel="{g.REL}"><span><span class="cta-p">Ver oferta'
            f'</span><span class="cta-n">Ver preço</span></span> <small>{p["loja"]}</small>'
            f'<span class="sr">: {e(p["titulo"])}</span></a></div>')


def _foto(g, p, src=None, lado=320, carga='loading="lazy"', e=html.escape) -> str:
    ini = (f'<a class="foto{"" if p["foto"] else " sem"}" href="{e(p["href"])}" data-cod="{e(p["cod"])}" rel="{g.REL}" '
           'tabindex="-1" aria-hidden="true">')
    if not p["foto"]:          # Amazon: o contrato só admite imagem vinda da API deles
        return ini + MARCA.format(c="") + e(p["de"]) + "</a>"
    return ini + f'<img src="{e(src or p["foto"])}" width="{lado}" height="{lado}" {carga} decoding="async" alt=""></a>'


def catalogo(g, itens, videos) -> list:
    """Tudo o que a loja mostra, das três lojas, no mesmo formato."""
    out = []
    for i in itens:
        c = {DE_COD.get(i["cod"]) or DE_CAT[i["cat"]]} | ({"presentes"} if i["cod"] in PRESENTES else set())
        c |= {"videos"} if i["cod"] in videos else set()
        out.append({"cod": i["cod"], "mlb": g._mlb(i), "titulo": i["titulo"], "href": f"https://meli.la/{i['cod']}",
                    "foto": i["foto"], "foto_grande": i["foto_grande"], "loja": "no Mercado Livre", "cats": c,
                    "q": f"{i['titulo']} {g.CATS[i['cat']]} mercado livre"})
    for p in g.shopee_itens():
        c = {DE_CAT[p["categoria"]]} | ({"presentes"} if p["id"] in PRESENTES else set())
        out.append({"cod": p["id"], "mlb": "", "titulo": p["titulo"], "href": p["link"], "foto": p.get("foto"),
                    "loja": "na Shopee", "cats": c, "de": p["categoria"].capitalize(),
                    "q": f"{p['titulo']} {p['categoria']} shopee"})
    for r in g.amazon_itens():
        c = {"videos"} | ({"presentes"} if r["tema"] == "lapis" else {"casa"} if r["tema"] in ("lata", "miojo") else set())
        out.append({"cod": "amz-" + r["asin"], "mlb": "", "titulo": r["produto"], "href": r["link"], "foto": None,
                    "loja": "na Amazon", "cats": c, "de": g.AMAZON_TEMAS[r["tema"]],
                    "q": f"{r['produto']} {g.AMAZON_TEMAS[r['tema']]} amazon"})
    return out


def _card(g, p, r, e=html.escape) -> str:
    # "card" puro = Mercado Livre: é o que o portão de etiqueta e preço (tools/explicador/vitrine_portoes.py) confere
    cls, mlb = ("card", f' data-mlb="{p["mlb"]}"') if p["mlb"] else ("card outra", "")
    return (f'<li class="{cls}" data-cat="{" ".join(sorted(p["cats"]))}" data-q="{e(g.sem_acento(p["q"]))}"{mlb} '
            f'data-cod="{e(p["cod"])}">{_foto(g, p)}{_corpo(g, p, r)}</li>')


def _mini(g, p, r, fio=False) -> str:
    return f'<li class="mini" data-mlb="{p["mlb"]}" data-cod="{p["cod"]}">{_foto(g, p)}{_corpo(g, p, r, fio=fio)}</li>'


# 17/12 · bloco «Chega antes do Natal» (canal-afiliado): só produto com o selo do ML LIDO no anúncio, no Chrome do Marcello
#   (agrodoc dados/canal/afiliado_laco/2026-12-17/leitura_natal_tela.json). data-cod próprio («natal-<código>») para o
#   contador separar o clique deste bloco do clique do cartão; o link é o mesmo meli.la (etiqueta puxandoofio, GET 15/12).
#   Sem preço (a regra das 24 h do preço vale aqui também); some sozinho em 25/12 e com menos de 3 produtos.
CHEGA_NATAL = {"lido": "17/12", "ate": "2026-12-25T00:00:00-03:00",
               "itens": (("1okN8Be", "20/12"), ("25uLCyz", "20/12"), ("1cZjxhq", "20/12"))}


def _chega_natal(g, por, quando, e=html.escape) -> str:
    if quando >= dt.datetime.fromisoformat(CHEGA_NATAL["ate"]):
        return ""
    lis = []
    for cod, dia in CHEGA_NATAL["itens"]:
        p = por.get(cod)
        if not p or not str(p.get("href", "")).startswith("https://meli.la/"):
            continue
        q = dict(p, cod="natal-" + cod)
        lis.append(f'<li class="mini" data-mlb="{p["mlb"]}" data-cod="natal-{cod}">{_foto(g, q)}<div class="corpo">'
                   f'<h3>{e(p["titulo"])}</h3><p class="neutro so">Veja o prazo para o seu CEP</p>'
                   f'<a class="botao" href="{e(p["href"])}" data-cod="natal-{cod}" rel="{g.REL}"><span>Ver prazo</span> '
                   f'<small>no Mercado Livre</small><span class="sr">: {e(p["titulo"])}</span></a></div></li>')
    if len(lis) < 3:
        return ""
    return ('  <section class="bloco chega-natal" aria-labelledby="t-chega"><div class="cab"><h2 id="t-chega">Chega antes do Natal</h2></div>\n'
            '    <p class="conta">Produtos com o selo «Chega antes do Natal» no anúncio. '
            'O prazo muda com o seu CEP: confira no anúncio antes de comprar.</p>\n'
            f'    <ul class="trilho">{"".join(lis)}</ul></section>\n')


def _gente(g, p, ano, pergunta, resposta, e=html.escape) -> str:
    return (f'<li class="gente" data-cod="{e(p["cod"])}"><div class="corpo"><p class="neutro so"><span class="sr">Ano: </span>{ano}</p>'
            f'{_puxa(pergunta, resposta)}<h3>{e(p["titulo"])}</h3><a class="botao" href="{e(p["href"])}" data-cod="{e(p["cod"])}" '
            f'rel="{g.REL}"><span>Ver preço</span> <small>{p["loja"]}</small><span class="sr">: {e(p["titulo"])}</span></a></div></li>')


def gerar(g, itens, ns, rec, est) -> str:
    e, quando = html.escape, dt.datetime.now(g.BRT)
    fora = est.get("fora") or {}
    itens = [i for i in itens if i["cod"] not in fora]
    fila = [c for c in (est.get("fila") or {}).get("cods") or [] if c not in fora]
    rec = [r for r in rec or [] if r["cod"] not in fora and r["cod"] not in set(fila)]
    carrossel = set(est.get("carrosseis") or [])       # post de foto: não ganha «do vídeo»
    videos = set(g.COM_POST) | {r["cod"] for r in rec} - carrossel
    precos = {c: r for c, r in (est.get("precos") or {}).items() if valido(r, quando)}
    itens = g.ordenar(itens, est, videos)
    tudo = catalogo(g, itens, videos)
    por = {p["cod"]: p for p in tudo}
    # 18/12 · conserto c-12180729-vitrine-topo-natal (canal-afiliado): a promessa do topo segue a peça no ar (carrossel
    #   «Natal: presentes que ainda chegam antes do dia 25»). Só com o bloco «Chega antes do Natal» na página; some com ele.
    chega = _chega_natal(g, por, quando)
    promessa = ('<a href="#t-chega">Presentes de Natal do vídeo: aqui</a>' if chega
                else "Viu no vídeo? O link está aqui.")

    # o produto do post mais recente
    abre = ""
    if rec:
        p = por[rec[0]["cod"]]
        selo = "Do post mais recente" if rec[0]["cod"] in carrossel else "Do vídeo mais recente"
        foto = _foto(g, p, p["foto_grande"], 500, 'fetchpriority="high"')
        corpo = _corpo(g, p, precos.get(p["cod"]))
        amz = MESMO_NA_AMAZON.get(p["cod"], "")
        if amz.startswith("https://www.amazon.com.br/dp/") and "tag=puxandoofio-20" in amz:
            # a Amazon entra antes do botão do ML; o botão do ML segue byte a byte igual, agora o 2º (CSS .amz~.botao)
            ml = corpo.index('<a class="botao"')
            corpo = (corpo[:ml] + f'<a class="botao amz" href="{e(amz)}" data-cod="amz-{e(p["cod"])}" rel="{g.REL}"><span>Comprar'
                     f'</span> <small>na Amazon</small><span class="sr">: {e(p["titulo"])}</span></a>'
                     + corpo[ml:])
        abre = (f'  <section class="abre" aria-label="{selo}"><article class="destaque" data-mlb="{p["mlb"]}" data-cod="{p["cod"]}">'
                f'<p class="selo">{selo}</p>{foto}{corpo}</article></section>\n')

    cats = [("todos", "Todos", MARCA.format(c="")), ("videos", "Dos vídeos", TOCAR)]
    cats += [(k, rot, f'<img src="{e(por[cod]["foto"])}" width="46" height="46" alt="" decoding="async">' if cod in por
              else MARCA.format(c="")) for k, (rot, cod) in CATEGORIAS.items()]
    cats = "".join(f'<button type="button" data-cat="{k}" aria-pressed="{str(k == "todos").lower()}"><i>{d}</i>'
                   f'<span>{e(rot)}</span></button>' for k, rot, d in cats)

    # com preço agora (e o nome da campanha do dia, se houver)
    camp = est.get("campanha") or {}
    if camp and quando >= dt.datetime.fromisoformat(camp["ate"]):
        camp = {}
    com = [por[i["cod"]] for i in itens if i["cod"] in precos and not (rec and i["cod"] == rec[0]["cod"])]
    ofertas = ""
    if com:
        link = f'<a href="{e(camp["pagina"])}">Ver em lista</a>' if camp.get("pagina") else ""
        ofertas = ('  <section class="bloco ofertas fora" aria-labelledby="t-ofertas"><div class="cab"><h2 id="t-ofertas">'
                   f'{e(camp.get("titulo") or "Com preço agora")}</h2>{link}</div>\n    <ul class="trilho">'
                   f'{"".join(_mini(g, p, precos[p["cod"]]) for p in com[:12])}</ul></section>\n')

    # os produtos dos vídeos, o post mais novo primeiro; os da fila da esteira entram depois dos posts do dia
    cods = [r["cod"] for r in rec]
    cods += [t[0] for t in g.DOS_VIDEOS if t[0] in g.COM_POST and t[0] in por and t[0] not in cods]
    dia = set((est.get("fila") or {}).get("depois_de") or [])
    k = max([n + 1 for n, c in enumerate(cods) if c in dia] or [1])
    cods[k:k] = [c for c in fila if c in por and c not in cods]
    # o fio: produtos dos vídeos com fato refutado na pauta (o 1º já é o destaque) e, no meio, as histórias de gente
    nos = [_mini(g, por[c], precos.get(c), fio=True) for c in cods[1:] if FIOS.get(c, ("", "", ""))[2].startswith("pauta:")][:NO_FIO]
    for n, (cod, ano, perg, resp, _fonte) in enumerate(GENTE):
        if cod in por:
            nos.insert(min(n * 3 + 1, len(nos)), _gente(g, por[cod], ano, perg, resp))
    historia = ""
    if rec and nos:
        historia = ('  <section class="fio-da-loja fora" aria-labelledby="t-fio"><h2 id="t-fio">Tudo o que você usa já foi o problema '
                    'de alguém.</h2><p>Puxe o fio de cada coisa e veja o que tem por trás dela.</p>\n'
                    f'    <ul class="historia">{"".join(nos)}'
                    '<li class="fim"><p class="neutro so" aria-hidden="true">?</p><strong>Toda coisa comum tem uma história. A próxima está no canal.</strong>'
                    '<a href="https://www.tiktok.com/@puxandoofioo" rel="noopener">@puxandoofioo no TikTok</a></li></ul></section>\n')

    pasta = g.AQUI / "natal"
    guias = [(s, t) for s, t in (("amigo-secreto-ate-50-reais", "Amigo secreto até R$ 50"),) + g.NATAL_BUSCAS
             if (pasta / f"{s}.html").is_file()]
    natal = ('  <section class="bloco fora" aria-labelledby="t-natal"><div class="cab"><h2 id="t-natal">Presentes de Natal</h2>'
             '<a href="natal/">Todos os guias</a></div>\n    <ul class="linhas">'
             + "".join(f'<li><a href="natal/{s}">{e(t)}</a></li>' for s, t in guias) + "</ul></section>\n") if guias else ""

    verif = (f'<meta name="p:domain_verify" content="{e(g.PINTEREST_VERIFICACAO)}">\n' if g.PINTEREST_VERIFICACAO else "")
    verif += f'<meta name="google-site-verification" content="{e(g.GOOGLE_VERIFICACAO)}">\n' if g.GOOGLE_VERIFICACAO else ""
    js = (JS.replace("__POR_VEZ__", str(POR_VEZ))
          .replace("__VELHAS__", _json_js({k: v for k, v in DE_CAT.items() if k not in CATEGORIAS})))
    cards = "\n".join(_card(g, p, precos.get(p["cod"])) for p in tudo)
    desc = "Os produtos que apareceram nos vídeos do Puxando o Fio e outros achados, com link direto para a loja."
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="{g.REFERRER}">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#070B17">
<title>Puxando o Fio: os achados dos vídeos</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="Puxando o Fio: os achados dos vídeos">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{g.SITE}">
<meta property="og:image" content="{g.SITE}f/capa.png">
<link rel="icon" href="f/icone.svg" type="image/svg+xml">
{verif}<link rel="preconnect" href="https://http2.mlstatic.com">
<link rel="preload" href="f/bricolage-grotesque-800.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.className='js';</script>
<style>{CSS}</style>
</head>
<body>
<a class="pular" href="#grade">Ir para os produtos</a>
<p class="publi" id="publi"><strong>Publicidade · links de afiliado.</strong> O canal ganha comissão; o preço para você é o mesmo. <a href="#regras">Saiba mais</a></p>
<header class="topo"><div class="dentro"><div><h1>Puxando o Fio</h1><p>{promessa}</p></div>{MARCA.format(c="marca")}</div>
<div class="ct">{g._bloco_guia().replace(chr(10), "").replace("    <a", "<a")}</div></header>
<form class="barra" role="search"><div class="dentro"><input id="busca" class="busca" type="search" placeholder="Buscar produto" aria-label="Buscar produto" autocomplete="off" enterkeyhint="search"></div></form>
<svg class="fio" aria-hidden="true" focusable="false"><path pathLength="1"/></svg>
<main class="dentro">
{abre}  <div class="cats js-so" role="group" aria-label="Categorias">{cats}</div>
{chega}{historia}{ofertas}{natal}  <section class="bloco" aria-labelledby="t-todos">
    <div class="cab"><h2 id="t-todos">Todos os produtos</h2><label class="ordem js-so"><span class="sr">Ordenar por</span><select id="ordem"><option value="">Em destaque</option><option value="menor">Menor preço</option><option value="maior">Maior preço</option></select></label></div>
    <p id="contagem" class="conta" aria-live="polite">{len(tudo)} produtos</p>
    <ul class="grade" id="grade" aria-labelledby="t-todos">
{cards}
    </ul>
    <div id="vazio" class="vazio" hidden><p>Nenhum produto com essas palavras. Tente um nome mais curto, como «panela» ou «fone».</p><button type="button" id="limpar" class="limpar">Ver todos os produtos</button></div>
    <button type="button" id="mais" class="mais" hidden>Mostrar mais</button>
  </section>
  <section class="bloco fora" aria-labelledby="t-canal"><div class="cab"><h2 id="t-canal">Feitos pelo canal</h2></div>
    <div class="canal">
{g._bloco_numeros()}    </div>
  </section>
  <footer class="letra" id="regras">
    <h2>Como esta página funciona</h2>
    <p><strong>#publi</strong> · Os links de produto são de afiliado. Sou afiliado do Mercado Livre: se você comprar por eles, o canal pode ganhar comissão, e o preço para você é o mesmo.</p>
    <p><strong>Amazon:</strong> {e(g.AMAZON_DECLARACAO)}</p>
    <p><strong>Shopee:</strong> {e(g.shopee_declaracao())}</p>
    <p>Esta página é do canal Puxando o Fio e não vende nem entrega os produtos. A compra é feita na loja: preço, frete, estoque, troca e garantia são os do anúncio na hora da compra. O preço que aparece aqui foi visto no anúncio e some em até 24 horas. As fotos são dos anúncios. O guia em PDF é do próprio canal, vendido e entregue pela Kiwify.</p>
    <p>Os vídeos do canal têm narração com voz sintética (IA). Sem cookies e sem dado pessoal: a página só soma visitas e cliques por produto, num contador público (Abacus).</p>
    <p>Fale com o canal: <a href="https://www.tiktok.com/@puxandoofioo" rel="noopener">@puxandoofioo no TikTok</a>.</p>
  </footer>
</main>
<script>{js}</script>
<script>{g.js_contador(ns, "visita")}</script>
</body>
</html>
"""
