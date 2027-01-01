(function(){
  var $ = function(id){ return document.getElementById(id); };
  var ids = Object.keys(MODS), n = ids.length, raiz = document.documentElement, calmo = matchMedia("(prefers-reduced-motion:reduce)").matches;
  ids.forEach(function(id){ MODS[id].id = id; MODS[id].versaoBase = MODS[id].versao; });
  function cria(tag, classe, texto){ var e = document.createElement(tag); if(classe) e.className = classe; if(texto != null) e.textContent = texto; return e; }
  function pinta(el, c){ el.style.setProperty("--fundo", c.fundo); el.style.setProperty("--topo", c.topo); el.style.setProperty("--luz", c.luz); }
  function corDaPagina(m){ pinta(raiz, m.cores); document.querySelector("meta[name=theme-color]").content = m.cores.fundo; }
  function foto(id, quadrada){ return "images/mods/" + id + (quadrada ? "-q" : "") + ".webp"; }
  function mod(a, b){ return ((a % b) + b) % b; }
  function le(chave){ try{ return JSON.parse(localStorage.getItem(chave)); }catch(_){ return null; } }
  function guarda(chave, v){ try{ localStorage.setItem(chave, JSON.stringify(v)); }catch(_){} }
  function simples(t){ return t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); }
  function dias(d){ return d ? (Date.now() - new Date(d + "T00:00:00").getTime()) / 864e5 : 1e9; }

  /* ---------- bolinha de novidade ----------
     njmods_abertos guarda a versão de cada mod que a pessoa já abriu. Versão diferente, ou mod que ela nunca abriu, acende.
     Na primeira visita só acende o que mudou nos últimos 3 dias, senão a tela inteira piscaria. */
  var RECENTE = 3.5, abertos = le("njmods_abertos"), baixados = le("njmods_baixados") || {}, sabeDatas = false;
  function selada(m){ return m.versao || "sem versao"; }
  function novidade(m){ if(!sabeDatas || !abertos || abertos[m.id] === selada(m)) return null; return !abertos[m.id] && (m.criado === m.mudou || dias(m.criado) < RECENTE) ? "Novo" : "Atualizou"; }
  function selo(m){ var t = novidade(m); if(!t) return null; var s = cria("b", "selo"); s.dataset.novo = m.id; s.appendChild(cria("i", "ponto")); s.appendChild(document.createTextNode(t)); return s; }
  function acende(){
    document.querySelectorAll("[data-novo]:not(.vai)").forEach(function(e){ e.remove(); });
    document.querySelectorAll(".bloco").forEach(function(b){ var s = selo(MODS[b.dataset.id]); if(s) b.appendChild(s); });
    vagas.forEach(function(v, i){ var m = MODS[ids[i]], t = novidade(m); v.setAttribute("aria-label", m.nome + (t ? ", " + t.toLowerCase() : "")); if(t){ var p = cria("i", "ponto"); p.dataset.novo = m.id; p.style.setProperty("--aceso", m.cores.luz); v.appendChild(p); } });
    conta();
  }
  function conta(){
    var q = ids.filter(function(id){ return novidade(MODS[id]); }).length; $("abaPonto").hidden = !q;
    document.querySelector("[data-aba=mods]").setAttribute("aria-label", q ? "Mods, " + q + (q > 1 ? " novidades" : " novidade") : "Mods");
    if(navigator.setAppBadge) (q ? navigator.setAppBadge(q) : navigator.clearAppBadge()).catch(function(){});
  }
  function apaga(m){
    if(!sabeDatas || !abertos || abertos[m.id] === selada(m)) return;
    abertos[m.id] = selada(m); guarda("njmods_abertos", abertos); conta();
    /* a bolinha estoura quando a pessoa volta pra lista e vê o bloco de novo */
    document.querySelectorAll('[data-novo="' + m.id + '"]').forEach(function(e){ e.classList.add("vai"); e.addEventListener("animationend", function(a){ if(a.animationName === "estoura" && a.target === e) e.remove(); }); });
  }

  /* ---------- palco: a escultura da entrada ---------- */
  var pos = 0, vagas = [], palco = null;
  try{ palco = Mundo.criar($("mundo"), { perdeu: semPalco }); }catch(_){}
  function semPalco(){ palco = null; $("mundo").hidden = true; $("reserva").hidden = false; $("dicaToque").hidden = true; $("reserva").src = foto(ids[mod(pos, n)], true); }
  function letras(el, texto){
    el.textContent = ""; el.appendChild(cria("span", "some", texto)); el.firstChild.style.animation = "none"; var c = cria("b"), k = 0; c.setAttribute("aria-hidden", "true"); c.style.fontWeight = 400;
    texto.split(" ").forEach(function(p, i){ if(i) c.appendChild(document.createTextNode(" ")); var w = cria("i"); [].forEach.call(p, function(l){ var s = cria("span", "", l); s.style.setProperty("--i", k++); w.appendChild(s); }); c.appendChild(w); }); el.appendChild(c);
  }
  function mostra(lado){
    var i = mod(pos, n), m = MODS[ids[i]]; corDaPagina(m);
    letras($("pNome"), m.nome); $("pFrase").textContent = m.frase; $("pVer").href = "#/mod/" + m.id; $("pVer").textContent = m.baixar ? "Ver poderes e baixar" : "Ver o que vem aí";
    if(palco){ if(palco.atual() !== m.id) palco.mostra(m.id, m.cores, { lado: lado || 1 }); } else $("reserva").src = foto(m.id, true);
    vagas.forEach(function(v, k){ v.setAttribute("aria-current", k === i); });
    var b = $("barrinha"), v = vagas[i]; b.scrollLeft = v.offsetLeft - b.offsetLeft - (b.clientWidth - v.offsetWidth) / 2;
  }
  function vaiPara(p){ if(p === pos) return; var lado = p > pos ? -1 : 1; pos = p; mostra(lado); }
  function perto(id){ var d = mod(ids.indexOf(id) - pos, n); return pos + (d > n / 2 ? d - n : d); }
  ids.forEach(function(id){
    var b = cria("button", "vaga"), im = cria("img"); b.type = "button"; b.setAttribute("aria-label", MODS[id].nome); im.src = foto(id, true); im.alt = ""; b.appendChild(im);
    b.onclick = function(){ vaiPara(perto(id)); }; $("barrinha").appendChild(b); vagas.push(b);
  });
  $("antes").onclick = function(){ vaiPara(pos - 1); }; $("depois").onclick = function(){ vaiPara(pos + 1); };
  document.addEventListener("keydown", function(e){
    if($("inicio").hidden || Download.ocupado() || /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
    if(e.key === "ArrowLeft") vaiPara(pos - 1); if(e.key === "ArrowRight") vaiPara(pos + 1);
  });
  /* arrastar gira, toque desmonta, peteleco rápido troca de mod (quando existe "troca") */
  function maos(el, mundo, troca){
    var t = null, ultimo = 0;
    el.addEventListener("pointerdown", function(e){ if(e.button || !mundo()) return; t = { x: e.clientX, y: e.clientY, x0: e.clientX, q: performance.now(), v: 0, andou: 0 }; mundo().pega(); try{ el.setPointerCapture(e.pointerId); }catch(_){} });
    el.addEventListener("pointermove", function(e){
      if(!mundo()) return; var agora = performance.now();
      if(!t){ if(e.pointerType === "mouse" && agora - ultimo > 45){ ultimo = agora; mundo().cutuca(e.clientX, e.clientY, .16, .2); } return; }
      var dx = e.clientX - t.x, dy = e.clientY - t.y; t.v = t.v * .6 + dx / Math.max(4, agora - t.q) * .4; t.q = agora; t.x = e.clientX; t.y = e.clientY; t.andou = Math.max(t.andou, Math.abs(e.clientX - t.x0)); mundo().arrasta(dx, dy);
    });
    function solta(e){
      if(!t || !mundo()) return; var a = t; t = null; mundo().solta(); ensinou();
      if(e.type === "pointerup" && a.andou < 7){ mundo().cutuca(e.clientX, e.clientY, 1.15, .62); if(navigator.vibrate) navigator.vibrate(10); return; }
      if(troca && Math.abs(a.v) > .75 && a.andou > 50 && performance.now() - a.q < 60) troca(a.v > 0 ? -1 : 1);
    }
    el.addEventListener("pointerup", solta); el.addEventListener("pointercancel", solta);
  }
  function ensinou(){ if(!$("dicaToque").classList.contains("ja")){ $("dicaToque").classList.add("ja"); guarda("njmods_dica", 1); } }
  maos($("mundo"), function(){ return palco; }, function(d){ vaiPara(pos + d); });
  if(matchMedia("(pointer:fine)").matches) $("dicaToque").innerHTML = "arraste pra girar,<br>clique pra desmontar";
  if(le("njmods_dica")) $("dicaToque").classList.add("ja"); else Caneta.risca($("dicaToque"), "seta", 54, 46);
  document.addEventListener("baixando", function(e){ if(palco) palco.pausa(e.detail); if(vitrine) vitrine.pausa(e.detail); });

  /* ---------- blocos do mural ---------- */
  function bloco(m, pequeno){
    var a = cria("a", "bloco" + (m.largo && !pequeno ? " largo" : "")), arte = cria("span", "arte"), im = cria("img"); a.href = "#/mod/" + m.id; a.dataset.id = m.id; pinta(a, m.cores);
    im.src = foto(m.id, !m.largo || pequeno); im.alt = ""; im.loading = "lazy"; arte.appendChild(im); a.appendChild(arte); a.appendChild(cria("span", "nome", m.nome)); a.appendChild(cria("span", "linha", m.frase)); var s = selo(m); if(s) a.appendChild(s); return a;
  }
  /* cada bloco se inclina pro lado do dedo ou do mouse */
  function inclina(caixa, filho, forca){
    if(calmo) return; var ultimo = null; function volta(){ if(ultimo){ ultimo.style.removeProperty("--ix"); ultimo.style.removeProperty("--iy"); ultimo = null; } }
    function mexe(e){ var b = e.target.closest(filho); if(b !== ultimo) volta(); if(!b || !caixa.contains(b)) return; ultimo = b; var r = b.getBoundingClientRect(); b.style.setProperty("--iy", ((e.clientX - r.left) / r.width - .5) * forca + "deg"); b.style.setProperty("--ix", (.5 - (e.clientY - r.top) / r.height) * forca * .8 + "deg"); }
    caixa.addEventListener("pointermove", mexe); caixa.addEventListener("pointerdown", mexe); ["pointerleave", "pointerup", "pointercancel"].forEach(function(t){ caixa.addEventListener(t, volta); });
  }
  inclina($("mural"), ".bloco", 22); inclina($("mMais"), ".bloco", 22); if(matchMedia("(min-width:820px)").matches) inclina($("mPartes"), ".carta", 16);
  ids.forEach(function(id){ $("mural").appendChild(bloco(MODS[id])); });

  /* ---------- busca e filtros ---------- */
  var FILTROS = [
    ["todos", "Todos", function(){ return true; }], ["novo", "Com novidade", function(m){ return !!novidade(m); }], ["zero", "Criados do zero", function(m){ return m.origem === "zero"; }],
    ["armas", "Armas", tipo("armas")], ["transformacao", "Transformações", tipo("transformacao")], ["dominio", "Domínios", tipo("dominio")],
    ["facil", "Sem experimentos", function(m){ return m.semExperimentos; }], ["baixados", "Já baixei", function(m){ return !!baixados[m.id]; }]], filtro = "todos";
  function tipo(t){ return function(m){ return (m.tipos || []).indexOf(t) >= 0; }; }
  function texto(m){ return m.busca || (m.busca = simples([m.nome, m.frase, m.sobre || "", m.partes.map(function(p){ return p.join(" "); }).join(" ")].join(" "))); }
  function filtra(){
    var c = $("filtros"), q = simples($("campo").value.trim()).split(/\s+/), f = FILTROS.filter(function(x){ return x[0] === filtro; })[0], total = 0; c.textContent = "";
    FILTROS.forEach(function(x){
      if(x[0] !== filtro && !ids.some(function(id){ return x[2](MODS[id]); })) return;
      var b = cria("button", "filtro"); b.type = "button"; b.setAttribute("aria-pressed", x[0] === filtro); if(x[0] === "novo") b.appendChild(cria("i", "ponto")); b.appendChild(document.createTextNode(x[1]));
      b.onclick = function(){ var s = c.scrollLeft; filtro = x[0]; filtra(); c.scrollLeft = s; var d = c.querySelector("[aria-pressed=true]"); d.focus({ preventScroll: true }); d.scrollIntoView({ block: "nearest", inline: "nearest" }); }; c.appendChild(b);
    });
    [].forEach.call($("mural").children, function(b){ var m = MODS[b.dataset.id], ok = f[2](m) && q.every(function(p){ return texto(m).indexOf(p) >= 0; }); b.hidden = !ok; if(ok) total++; });
    $("conta").textContent = total === n ? n + " mods no app" : total === 1 ? "1 mod encontrado" : total + " mods encontrados"; $("vazio").hidden = !!total; if(!total) $("conta").textContent = "";
  }
  $("campo").addEventListener("input", filtra); $("busca").addEventListener("submit", function(e){ e.preventDefault(); $("campo").blur(); });
  $("limpa").onclick = function(){ $("campo").value = ""; filtro = "todos"; filtra(); $("campo").focus(); };
  $("verTodos").textContent = "Ver os " + n + " mods";

  /* ---------- acabou de chegar ---------- */
  function data(d){ return new Date(d + "T12:00:00").toLocaleDateString("pt-BR", { day: "numeric", month: "long" }); }
  function novas(){
    var l = $("listaNovas"); l.textContent = "";
    ids.filter(function(id){ return MODS[id].mudou; }).sort(function(a, b){ return MODS[b].mudou.localeCompare(MODS[a].mudou) || ids.indexOf(a) - ids.indexOf(b); }).slice(0, 4).forEach(function(id){
      var m = MODS[id], li = cria("li"), a = cria("a"), im = cria("img"), d = cria("div"); a.href = "#/mod/" + id; im.src = foto(id, true); im.alt = ""; im.loading = "lazy"; pinta(a, m.cores);
      var q = String((m.destaques || [])[0] || m.frase).replace(/^NOVO[^:]*:\s*/, ""); d.appendChild(cria("b", "", m.nome)); d.appendChild(cria("small", "", "Versão " + m.versao + ", " + data(m.mudou))); d.appendChild(cria("span", "", q.charAt(0).toUpperCase() + q.slice(1)));
      a.appendChild(im); a.appendChild(d); if(novidade(m)){ var p = cria("i", "ponto"); p.dataset.novo = id; a.appendChild(p); } li.appendChild(a); l.appendChild(li);
    });
    $("novas").hidden = !l.children.length;
  }
  /* a caneta só risca quando o título aparece */
  if("IntersectionObserver" in window){ var vigia = new IntersectionObserver(function(l){ l.forEach(function(e){ if(e.isIntersecting){ vigia.unobserve(e.target); Caneta.risca(e.target, "sublinha"); } }); }, { threshold: 1 }); [$("tPoderes"), $("novas").querySelector("h2")].forEach(function(e){ vigia.observe(e); }); }

  /* ---------- página do mod ---------- */
  var aberto = null, batidas = 0, esfria, vitrine = null;
  function humano(){ try{ return sessionStorage.getItem("njmods-human") === "1"; }catch(_){ return false; } }
  function botao(){
    var b = $("mBaixar"), t = $("mBaixarTexto"), j = $("mJa"), ja = baixados[aberto.id], peso = aberto.tamanho ? ", " + Download.tamanho(aberto.tamanho) : ""; b.classList.remove("r1", "r2"); b.disabled = !aberto.baixar; j.hidden = true;
    if(!aberto.baixar){ t.textContent = "Download em breve"; return; }
    if(batidas) b.classList.add("r" + batidas);
    t.textContent = batidas ? (batidas === 1 ? "Quebre o bloco: mais 2" : "Mais 1") : !ja ? "Baixar mod" + peso : ja === aberto.versao ? "Baixar de novo" + peso : "Atualizar pra " + aberto.versao + peso;
    if(ja && !batidas){
      j.textContent = ja === aberto.versao ? "Você já baixou esta versão. " : "Você tem a " + ja + ". "; j.hidden = false;
      if(Download.podeAbrir()){ var a = cria("button", "texto-botao", "Abrir o Minecraft"); a.type = "button"; a.onclick = Download.abrirJogo; j.appendChild(a); }
    }
  }
  /* primeiro download da visita: 3 toques pra quebrar o bloco. Entra no lugar dos 3 joguinhos de verificação. */
  $("mBaixar").addEventListener("click", function(e){
    if(!aberto || !aberto.baixar) return;
    if(!humano() && ++batidas < 3){
      clearTimeout(esfria); esfria = setTimeout(function(){ batidas = 0; if(aberto) botao(); }, 5000);
      if(navigator.vibrate) navigator.vibrate(12); if(e.clientX) Caneta.lascas(e.clientX, e.clientY, 10, 1.3); botao(); return;
    }
    clearTimeout(esfria); batidas = 0; try{ sessionStorage.setItem("njmods-human", "1"); }catch(_){}
    botao(); Download.iniciar(aberto);
  });
  document.addEventListener("baixou", function(e){ var m = e.detail; baixados[m.id] = m.versao; guarda("njmods_baixados", baixados); if(aberto) botao(); filtra(); });

  function fechaVitrine(){ if(vitrine){ vitrine.parar(); vitrine = null; } $("vitrine").hidden = true; $("vitrine").textContent = ""; $("tela").hidden = false; $("troca").setAttribute("aria-pressed", "false"); $("troca").textContent = "Ver em blocos"; }
  $("troca").onclick = function(){
    if(vitrine){ fechaVitrine(); return; }
    var c = cria("canvas", "mundo"), v = $("vitrine"); c.setAttribute("aria-hidden", "true"); v.appendChild(c); v.hidden = false; $("tela").hidden = true;
    try{ vitrine = Mundo.criar(c, { perdeu: fechaVitrine }); }catch(_){} if(!vitrine){ fechaVitrine(); $("troca").hidden = true; return; }
    vitrine.mostra(aberto.id, aberto.cores); maos(c, function(){ return vitrine; }); this.setAttribute("aria-pressed", "true"); this.textContent = "Ver a foto";
  };
  if(!palco) $("troca").hidden = true;

  /* baralho de poderes: a carta do meio fica de frente, as outras viram de lado */
  var baralho = $("mPartes"), marcou = false, meio = 0;
  function cartas(){
    marcou = false; if(!baralho.clientWidth) return; var c = baralho.scrollLeft + baralho.clientWidth / 2, melhor = 1e9;
    [].forEach.call(baralho.children, function(k, i){ var d = (k.offsetLeft - baralho.offsetLeft + k.offsetWidth / 2 - c) / k.offsetWidth; k.style.setProperty("--d", Math.max(-1.6, Math.min(1.6, d)).toFixed(3)); if(Math.abs(d) < melhor){ melhor = Math.abs(d); meio = i; } });
    $("cartaConta").textContent = (meio + 1) + " de " + baralho.children.length; $("cartaAntes").disabled = !meio; $("cartaDepois").disabled = meio === baralho.children.length - 1;
  }
  function carta(i){ var k = baralho.children[i]; if(k) baralho.scrollTo({ left: k.offsetLeft - baralho.offsetLeft - (baralho.clientWidth - k.offsetWidth) / 2, behavior: calmo ? "auto" : "smooth" }); }
  baralho.addEventListener("scroll", function(){ if(!marcou){ marcou = true; requestAnimationFrame(cartas); } }, { passive: true }); addEventListener("resize", cartas);
  $("cartaAntes").onclick = function(){ carta(meio - 1); }; $("cartaDepois").onclick = function(){ carta(meio + 1); };
  function lista(sim){ baralho.classList.toggle("aberto", sim); $("guia").hidden = sim; $("comoLista").setAttribute("aria-pressed", sim); $("comoLista").textContent = sim ? "Ver em cartas" : "Ver em lista"; if(!sim) cartas(); }
  $("comoLista").onclick = function(){ var s = !baralho.classList.contains("aberto"); lista(s); guarda("njmods_lista", s ? 1 : 0); };
  if(le("njmods_lista")) lista(true);

  function receita(r){
    $("mReceita").hidden = !r; if(!r) return; var g = $("rGrade"), l = $("rItens"), k = 0, qtd = {}; g.textContent = l.textContent = "";
    r.grade.join("").split("").forEach(function(c){ var d = cria("i", "casa"); if(c !== " "){ d.classList.add("cheia"); d.style.setProperty("--c", r.itens[c][1]); d.style.setProperty("--i", k++); qtd[c] = (qtd[c] || 0) + 1; } g.appendChild(d); });
    Object.keys(r.itens).forEach(function(c){ var li = cria("li"), i = cria("i"); i.style.setProperty("--c", r.itens[c][1]); li.appendChild(i); li.appendChild(document.createTextNode(qtd[c] + " " + r.itens[c][0])); l.appendChild(li); });
    $("rNome").textContent = r.nome; $("rObs").textContent = r.obs || ""; $("rObs").hidden = !r.obs;
  }
  function abre(m, novo){
    aberto = m; if(novo){ batidas = 0; fechaVitrine(); } corDaPagina(m);
    $("mFoto").src = foto(m.id, !m.largo); $("mFoto").alt = "Arte do mod " + m.nome; $("tela").classList.toggle("quadrada", !m.largo);
    $("mNome").textContent = m.nome; $("mFrase").textContent = m.frase; $("mSobre").textContent = m.sobre || "";
    var f = $("mFicha"); f.textContent = "";
    [["Versão", m.versao], ["Atualizado", m.mudou ? data(m.mudou) : null], ["Minecraft", m.minecraft], ["Idioma", m.idioma], ["Experimentos", m.semExperimentos ? "Não precisa ligar" : null]].forEach(function(x){
      if(!x[1]) return; var d = cria("div"); d.appendChild(cria("dt", "", x[0])); d.appendChild(cria("dd", "", x[1])); f.appendChild(d);
    });
    $("mAviso").hidden = !m.aviso; $("mAviso").textContent = m.aviso || ""; $("mBeta").hidden = !m.beta;
    if(novo){
      baralho.textContent = ""; m.partes.forEach(function(x){ var d = cria("li", "carta"); d.appendChild(cria("h3", "", x[0])); d.appendChild(cria("p", "", x[1])); baralho.appendChild(d); }); baralho.scrollLeft = 0;
      receita(m.receita); $("mComeco").textContent = m.comeco || "Ative o mod nas configurações do mundo e entre no jogo.";
      var c = $("mMais"); c.textContent = ""; ids.filter(function(id){ return id !== m.id; }).map(function(id, i){ var o = MODS[id]; return [o, (o.tipos || []).filter(function(t){ return (m.tipos || []).indexOf(t) >= 0; }).length * 10 - i * .1]; }).sort(function(a, b){ return b[1] - a[1]; }).slice(0, 4).forEach(function(x){ c.appendChild(bloco(x[0], true)); });
    }
    /* as novidades vêm do versions.json: só o que é novo, ou tudo quando a versão mudou */
    var nov = (m.destaques || []).filter(function(t){ return !/^(Não )?[Pp]recisa /.test(t) && (m.versao !== m.versaoBase || /^NOVO/.test(t)); });
    var ul = $("mNovidades").querySelector("ul"); ul.textContent = "";
    nov.forEach(function(t){ t = t.replace(/^NOVO[^:]*:\s*/, ""); ul.appendChild(cria("li", "", t.charAt(0).toUpperCase() + t.slice(1))); });
    $("mNovidades").hidden = !nov.length;
    var d = m.direitos || { quem: m.credito || "@0neajx", papel: "" }; $("mQuem").textContent = d.quem; $("mPapel").textContent = d.papel; botao();
  }
  $("manda").onclick = function(){
    var m = aberto, url = location.href.split("#")[0] + "#/mod/" + m.id;
    if(navigator.share) navigator.share({ title: m.nome, text: m.nome + ": " + m.frase, url: url }).catch(function(){});
    else navigator.clipboard.writeText(url).then(function(){ aviso("Link do mod copiado."); }, function(){ prompt("Copie o link do mod:", url); });
  };
  var quadroMod = $("quadro"), tela = $("tela");
  quadroMod.addEventListener("pointermove", function(e){
    if(calmo || vitrine) return; var r = quadroMod.getBoundingClientRect();
    tela.style.setProperty("--ry", ((e.clientX - r.left) / r.width - .5) * 40 + "deg"); tela.style.setProperty("--rx", (.5 - (e.clientY - r.top) / r.height) * 26 + "deg");
  });
  ["pointerleave", "pointercancel", "pointerup"].forEach(function(t){ quadroMod.addEventListener(t, function(){ tela.style.removeProperty("--ry"); tela.style.removeProperty("--rx"); }); });

  /* ---------- caminhos: #/, #/mods e #/mod/nome ---------- */
  var onde = null, rolagem = { inicio: 0, mods: 0 }, clicado = null, passou = 0;
  if("scrollRestoration" in history) history.scrollRestoration = "manual";
  addEventListener("scroll", function(){ if(rolagem.hasOwnProperty(onde)) rolagem[onde] = scrollY; }, { passive: true });
  document.addEventListener("click", function(e){ var a = e.target.closest && e.target.closest('a[href^="#/mod/"]'); clicado = a ? a.querySelector("img") : null; });
  $("volta").onclick = function(){ if(passou > 1) history.back(); else location.hash = "#/mods"; };
  function rota(ev){
    var x = location.hash.match(/^#\/mod\/([a-z]+)$/), m = x && MODS.hasOwnProperty(x[1]) ? MODS[x[1]] : null, destino = m ? "mod" : location.hash === "#/mods" ? "mods" : "inicio", veio = onde, antigo = aberto; passou++;
    function aplica(){
      onde = destino; ["inicio", "mods", "mod"].forEach(function(k){ $(k).hidden = k !== destino; }); document.body.classList.toggle("na-pagina", destino === "mod");
      document.querySelectorAll("[data-aba]").forEach(function(a){ if(a.dataset.aba === destino) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
      if(m){ abre(m, true); document.title = m.nome + " no NJ Mods"; scrollTo(0, 0); cartas(); apaga(m); if(ev) $("mNome").focus({ preventScroll: true }); return; }
      if(antigo) fechaVitrine(); aberto = null; document.title = destino === "mods" ? "Todos os mods no NJ Mods" : "NJ Mods, por @0neajx";
      if(destino === "inicio"){ if(antigo) pos = perto(antigo.id); mostra(); } else filtra();
      scrollTo(0, veio === "mod" ? rolagem[destino] : 0); if(ev && destino === "mods" && veio !== "mod") $("modsTitulo").focus({ preventScroll: true });
    }
    if(!ev || calmo || !document.startViewTransition || document.hidden){ aplica(); return; }
    /* a foto do bloco voa e vira o quadro da página, e volta pro mesmo lugar */
    var de = m ? clicado : veio === "mod" && !vitrine ? $("mFoto") : null, para = null; clicado = null; if(de) de.style.viewTransitionName = "foto";
    var t = document.startViewTransition(function(){
      if(de) de.style.viewTransitionName = ""; aplica(); if(!de) return;
      para = m ? $("mFoto") : destino === "mods" ? document.querySelector('#mural .bloco[data-id="' + antigo.id + '"]:not([hidden]) img') : null; if(para) para.style.viewTransitionName = "foto";
    });
    t.ready.catch(function(){}); t.finished.catch(function(){}).then(function(){ if(para) para.style.viewTransitionName = ""; });
  }
  addEventListener("hashchange", rota);

  /* ---------- aviso ---------- */
  var somAviso;
  function aviso(txt, rotulo, acao){ clearTimeout(somAviso); $("avisoTexto").textContent = txt; $("avisoVer").hidden = !rotulo; $("avisoVer").textContent = rotulo || ""; $("avisoVer").onclick = function(){ $("aviso").hidden = true; acao(); }; $("aviso").hidden = false; if(!rotulo) somAviso = setTimeout(function(){ $("aviso").hidden = true; }, 3500); }
  $("avisoFechar").onclick = function(){ $("aviso").hidden = true; };

  /* ---------- versões ao vivo ---------- */
  function busca(u){ return fetch(u, { cache: "no-store" }).then(function(r){ if(!r.ok) throw 0; return r.json(); }); }
  busca("https://raw.githubusercontent.com/jeanvicen/RIKA/main/versions.json").catch(function(){ return busca("versions.json"); }).then(function(j){
    var visto = le("njmods_seen") || {}, agora = {}, mudou = [], primeira = !Object.keys(visto).length, estreia = !abertos;
    if(estreia) abertos = {};
    ids.forEach(function(id){
      var d = j[id], m = MODS[id]; if(!d){ if(estreia) abertos[id] = selada(m); return; }
      if(d.version && String(d.version) !== m.versao){ m.versao = String(d.version); m.tamanho = d.size || null; }
      if(d.download_url) m.baixar = d.download_url; if(d.file_name) m.arquivo = d.file_name;
      if(Array.isArray(d.highlights)) m.destaques = d.highlights; m.criado = d.added; m.mudou = d.updated;
      if(estreia && dias(m.mudou) > RECENTE) abertos[id] = visto[id] || m.versao;
      agora[id] = m.versao; if(!primeira && visto[id] !== m.versao) mudou.push(m);
    });
    sabeDatas = true; guarda("njmods_abertos", abertos); guarda("njmods_seen", agora);
    if(aberto){ abre(aberto, false); apaga(aberto); } acende(); novas(); filtra();
    mudou = mudou.filter(function(m){ return m !== aberto; });
    if(mudou.length === 1) aviso(mudou[0].nome + (visto[mudou[0].id] ? " atualizou pra " + mudou[0].versao + "." : " chegou no app."), "Ver", function(){ location.hash = "#/mod/" + mudou[0].id; });
    else if(mudou.length) aviso(mudou.length + " mods novos ou atualizados.", "Ver", function(){ filtro = "novo"; filtra(); location.hash = "#/mods"; });
  }).catch(function(){ /* sem internet: valem os dados do mods.js */ });

  /* ---------- aplicativo ---------- */
  if("serviceWorker" in navigator){
    var tinhaDono = !!navigator.serviceWorker.controller, chegou = performance.now(), recarregou = false;
    navigator.serviceWorker.addEventListener("controllerchange", function(){
      if(!tinhaDono || recarregou) return;
      function recarrega(){ recarregou = true; location.reload(); }
      /* só recarrega sozinho logo na abertura; no meio do uso ou de um download, pergunta */
      if(!Download.ocupado() && performance.now() - chegou < 8000) recarrega(); else aviso("O app tem uma versão nova.", "Atualizar", recarrega);
    });
    addEventListener("load", function(){ navigator.serviceWorker.register("sw.js").then(function(reg){
      function confere(){ if(!document.hidden) reg.update().catch(function(){}); }
      setInterval(confere, 60000); document.addEventListener("visibilitychange", confere);
    }).catch(function(){}); });
  }
  var convite = null;
  addEventListener("beforeinstallprompt", function(e){ e.preventDefault(); convite = e; $("instalar").hidden = false; });
  $("instalar").onclick = function(){ if(!convite) return; convite.prompt(); convite.userChoice.then(function(){ convite = null; $("instalar").hidden = true; }); };
  addEventListener("appinstalled", function(){ $("instalar").hidden = true; });

  if(!palco) semPalco(); filtra(); rota();
})();
