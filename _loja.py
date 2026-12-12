"""A loja da bio (index.html) do Puxando o Fio: HTML, CSS e JS. Quem chama é _gerar.gerar(); os dados, os links, a
etiqueta, o contador e as regras de preço continuam em _gerar.py (recebido aqui como `g`).

Desenho: a marca é o fio puxado. Ele sai da marca no topo, desce pela lateral e segura a etiqueta de preço do primeiro
produto. A etiqueta âmbar só existe em preço lido há menos de 24 h: sem leitura válida, o botão diz «Ver preço».
O preço guarda a hora da leitura em data-em (e, em campanha, o fim dela em data-ate); o JS da página tira sozinho o que
venceu, mesmo se o gerador não rodar."""
import datetime as dt
import html
import json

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
POR_VEZ = 24          # cartões por vez (25 em tela larga, 5 por linha); sem JS aparecem todos

CSS = """
@font-face{font-family:Bricolage;src:url(f/bricolage-grotesque-800.woff2) format("woff2");font-weight:800;font-display:swap}
@font-face{font-family:Atkinson;src:url(f/atkinson-hyperlegible-400.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:Atkinson;src:url(f/atkinson-hyperlegible-700.woff2) format("woff2");font-weight:700;font-display:swap}
:root{color-scheme:light dark;--noite:#0D1326;--fundo:#EDF0F7;--cartao:#fff;--tinta:#141C38;--tinta2:#4A5373;--linha:#D3D9E8;--borda:#7C86A6;
--fio:#FF6A3D;--ambar:#FFC56B;--cta:#FF8A52;--cta2:#FFA06F;--foco:#141C38;--titulo:Bricolage,"Arial Narrow",Arial,sans-serif;--lado:16px}
@media (prefers-color-scheme:dark){:root{--fundo:#0A0F1F;--cartao:#182140;--tinta:#EEF1FA;--tinta2:#B4BDD8;--linha:#2A355C;--foco:#FFC56B}}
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
.card,.mini{position:relative;display:flex;flex-direction:column;background:var(--cartao);border-radius:10px;overflow:hidden}
.card .foto,.mini .foto{aspect-ratio:1;padding:8px}
.card .foto.sem{display:flex;align-items:flex-end;position:relative;padding:14px;background:var(--noite);color:#fff;text-decoration:none;font:800 1.25rem/1.1 var(--titulo);letter-spacing:-.02em}
.foto.sem svg{position:absolute;right:12px;top:12px;width:34px;height:48px}
.corpo{flex:1;display:flex;flex-direction:column;gap:8px;padding:10px}
h3{font-size:1rem;font-weight:700;line-height:1.25}
.card .preco,.mini .preco{width:max-content;font-size:1.25rem;padding:8px 10px 7px 25px;border-radius:4px;clip-path:polygon(10px 0,100% 0,100% 100%,10px 100%,0 50%);background:radial-gradient(circle at 14px 50%,var(--cartao) 3px,transparent 3.6px) var(--ambar)}
.card .cond,.mini .cond{margin-top:6px}
.botao{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:50px;margin-top:auto;padding:6px 8px;border-radius:8px;background:var(--cta);color:#0D1326;font-weight:700;font-size:1.0625rem;line-height:1.15;text-align:center;text-decoration:none}
.botao small{font-size:.8125rem;font-weight:400}
.botao:hover{background:var(--cta2)}.botao:active{transform:translateY(1px)}
/* o produto do vídeo: a etiqueta pende do fio sobre a foto */
.destaque,.veio .card{position:relative;display:block;background:var(--cartao);border-radius:14px;overflow:hidden}
.destaque .foto,.veio .card .foto{aspect-ratio:auto;height:188px;padding:34px 150px 6px 12px}
.veio .card .foto.sem{padding:14px 150px 14px 14px}
.selo{position:absolute;z-index:1;left:14px;top:10px;font-size:.875rem;font-weight:700;color:#141C38}
.destaque .corpo,.veio .card .corpo{padding:10px 14px 14px;gap:6px}
.destaque h3,.veio .card h3{font-size:1.25rem;line-height:1.15}
.destaque .preco,.destaque .neutro,.veio .card .preco,.veio .card .neutro{position:absolute;z-index:1;right:20px;top:66px;width:auto;min-width:104px;margin:0;font:800 1.5rem/1 var(--titulo);letter-spacing:-.02em;text-align:center;color:#141C38;padding:34px 13px 14px;border-radius:5px;clip-path:polygon(16px 0,calc(100% - 16px) 0,100% 18px,100% 100%,0 100%,0 18px);background:radial-gradient(circle at 50% 15px,#fff 4px,transparent 4.8px) var(--ambar);transform-origin:50% 15px;transform:rotate(-3deg)}
.destaque .neutro.so,.veio .neutro.so,.destaque.expirou .neutro,.veio .expirou .neutro{display:block}
.destaque .neutro,.veio .card .neutro{font-size:1.125rem;background:radial-gradient(circle at 50% 15px,#fff 4px,transparent 4.8px) #DDE3F1}
.destaque .cond,.veio .card .cond{margin:0;font-size:.9375rem}
.destaque .botao,.veio .botao{min-height:54px;font-size:1.1875rem;margin-top:4px}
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
/* trilhos */
.bloco,.recente{margin-top:20px}
.cab{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:10px;min-height:48px}
.cab>a{flex:none;padding:12px 0;font-weight:700;text-underline-offset:3px;color:inherit}
.trilho{display:grid;grid-auto-flow:column;grid-auto-columns:158px;gap:10px;overflow-x:auto;margin:0 calc(var(--lado)*-1);padding:0 var(--lado) 6px;scroll-padding:var(--lado);scroll-snap-type:x proximity;scrollbar-width:thin}
.mini{scroll-snap-align:start}
main:not(:has(.veio)) .recente .mini:first-child{display:none}/* já é o destaque */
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
.buscando .abre,.buscando .veio,.buscando .fora,.buscando .recente,.buscando .fio{display:none}
.buscando .bloco{margin-top:14px}
/* guias e rodapé */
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
.destaque .foto,.veio .card .foto{height:350px;padding:50px 220px 20px 36px}
.selo{left:24px;top:20px;font-size:1rem}
.destaque .corpo,.veio .card .corpo{justify-content:center;padding:28px 36px;gap:12px}
.destaque h3,.veio .card h3{font:800 2.125rem/1.08 var(--titulo);letter-spacing:-.025em}
.destaque .preco,.destaque .neutro,.veio .card .preco,.veio .card .neutro{right:calc(42.6% + 40px);top:110px;font-size:2rem;padding:42px 18px 20px}
.destaque .neutro,.veio .card .neutro{font-size:1.375rem}
.destaque .cond,.veio .card .cond{font-size:1.0625rem}
.destaque .botao,.veio .botao{margin-top:6px;min-height:60px}
.cats{justify-content:center;gap:18px;margin-top:24px}.cats button{flex-basis:118px;font-size:1rem}.cats i{width:84px;height:84px}.cats img{width:58px;height:58px}
.bloco,.recente{margin-top:44px}
.trilho{grid-auto-columns:calc((100% - 56px)/5);gap:14px;margin:0;padding:0 0 6px}
.linhas{flex-wrap:wrap;margin:0;padding:0}
.grade{grid-template-columns:repeat(5,minmax(0,1fr))}
.mais{width:auto;padding:0 32px;margin:22px auto 0}
}
@keyframes balanca{0%{transform:rotate(-16deg)}35%{transform:rotate(7deg)}65%{transform:rotate(-7deg)}100%{transform:rotate(-3deg)}}
@keyframes puxa{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:no-preference){
.fio.anda path{stroke-dasharray:1;animation:puxa .7s cubic-bezier(.3,.7,.2,1) both}
.anda~main .destaque .preco,.anda~main .destaque .neutro,.anda~main .veio .preco,.anda~main .veio .neutro{animation:balanca 1s ease-out .45s both}
}
"""

JS = """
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
  var sem=function(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim();};
  var grade=D.getElementById('grade'), cards=todos('.card',grade), bts=todos('.cats button');
  var busca=D.getElementById('busca'), ordem=D.getElementById('ordem'), conta=D.getElementById('contagem');
  var vazio=D.getElementById('vazio'), mais=D.getElementById('mais'), titulo=D.getElementById('t-todos');
  var cat='todos', passo=innerWidth<860?__POR_VEZ__:__POR_VEZ__+1, lim=passo;
  if(cards.filter(temPreco).length<2){ordem.parentNode.hidden=true;}
  // o fio: da ponta da marca até o furo da etiqueta
  function fio(){
    var et=todos('.veio .preco,.veio .neutro,.abre .preco,.abre .neutro').filter(function(x){return x.offsetWidth>0;})[0];
    svg.style.display=et?'':'none';
    if(!et){return;}
    var b=D.body.getBoundingClientRect(), m=D.querySelector('.marca').getBoundingClientRect(), c=et.closest('li,article').getBoundingClientRect();
    var x1=m.left-b.left+m.width*.79, y1=m.top-b.top+m.height*.98;
    var x2=c.left-b.left+et.offsetLeft+et.offsetWidth/2, y2=c.top-b.top+et.offsetTop+15, h=y2-y1;
    svg.firstElementChild.setAttribute('d','M'+x1+' '+y1+'C'+(x1+9)+' '+(y1+h*.22)+' '+(x1-7)+' '+(y1+h*.34)+' '+x1+' '+(y1+h*.5)+'S'+x2+' '+(y2-h*.3)+' '+x2+' '+y2);
  }
  function aplicar(){
    var ps=sem(busca.value).split(/\\s+/), q=ps[0]!=='', n=0, m=0;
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
  addEventListener('resize',fio);addEventListener('load',fio);
  if(D.fonts&&D.fonts.ready){D.fonts.ready.then(fio);}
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
    """Etiqueta de preço + condição. A hora da leitura fica em data-em; a página não a mostra."""
    if not r:
        return '<p class="neutro so">Ver preço</p>'
    ate = f' data-ate="{e(r["vale_ate"])}"' if r.get("vale_ate") else ""
    antes = ""
    if r.get("preco_antes") and r.get("desconto_pct"):      # só o riscado do próprio Mercado Livre, lido na mesma hora
        antes = (f'<s data-antes="{r["preco_antes"]}">{g.reais(r["preco_antes"])}</s> '
                 f'<b data-off="{r["desconto_pct"]}">{r["desconto_pct"]}% OFF</b> ')
    cond = e(" ".join(x for x in (r.get("condicao"), r.get("ou"), "O preço pode mudar.") if x)).replace("R$ ", "R$\u00a0")
    return (f'<div class="oferta"><p class="preco" data-preco="{r["preco"]}" data-em="{e(r["lido_em"])}"{ate}>'
            f'<span class="sr">Preço: </span>{g.reais(r["preco"])}</p><p class="cond">{antes}{cond}</p></div>'
            '<p class="neutro">Ver preço</p>')


def _corpo(g, p, r, e=html.escape) -> str:
    return (f'<div class="corpo"><h3>{e(p["titulo"])}</h3>{_oferta(g, r)}'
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


def _mini(g, p, r) -> str:
    return f'<li class="mini" data-mlb="{p["mlb"]}" data-cod="{p["cod"]}">{_foto(g, p)}{_corpo(g, p, r)}</li>'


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

    # o produto do post mais recente
    abre = ""
    if rec:
        p = por[rec[0]["cod"]]
        selo = "Do post mais recente" if rec[0]["cod"] in carrossel else "Do vídeo mais recente"
        foto = _foto(g, p, p["foto_grande"], 500, 'fetchpriority="high"')
        abre = (f'  <section class="abre" aria-label="{selo}"><article class="destaque" data-mlb="{p["mlb"]}" data-cod="{p["cod"]}">'
                f'<p class="selo">{selo}</p>{foto}{_corpo(g, p, precos.get(p["cod"]))}</article></section>\n')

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
    recente = ""
    if rec:
        recente = ('  <section class="recente" aria-labelledby="t-recente"><div class="cab"><h2 id="t-recente">'
                   'Produtos dos vídeos</h2></div>\n'
                   f'    <ul class="trilho">{"".join(_mini(g, por[c], precos.get(c)) for c in cods)}</ul></section>\n')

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
<header class="topo"><div class="dentro"><div><h1>Puxando o Fio</h1><p>Viu no vídeo? O link está aqui.</p></div>{MARCA.format(c="marca")}</div></header>
<form class="barra" role="search"><div class="dentro"><input id="busca" class="busca" type="search" placeholder="Buscar produto" aria-label="Buscar produto" autocomplete="off" enterkeyhint="search"></div></form>
<svg class="fio" aria-hidden="true" focusable="false"><path pathLength="1"/></svg>
<main class="dentro">
{abre}  <div class="cats js-so" role="group" aria-label="Categorias">{cats}</div>
{ofertas}{recente}{natal}  <section class="bloco" aria-labelledby="t-todos">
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
{g._bloco_numeros()}{g._bloco_guia()}    </div>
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
