(function(){
  var $ = function(id){ return document.getElementById(id); };
  var ids = Object.keys(MODS), n = ids.length, raiz = document.documentElement;
  ids.forEach(function(id){ MODS[id].id = id; MODS[id].versaoBase = MODS[id].versao; });
  function cria(tag, classe, texto){ var e = document.createElement(tag); if(classe) e.className = classe; if(texto != null) e.textContent = texto; return e; }
  function pinta(el, c){ el.style.setProperty("--fundo", c.fundo); el.style.setProperty("--topo", c.topo); el.style.setProperty("--luz", c.luz); }
  function corDaPagina(m){ pinta(raiz, m.cores); document.querySelector("meta[name=theme-color]").content = m.cores.fundo; }
  function foto(id, quadrada){ return "images/mods/" + id + (quadrada ? "-q" : "") + ".webp"; }

  /* ---------- bloco 3D da entrada ---------- */
  var cubo = $("cubo"), faces = cubo.querySelectorAll(".face:not(.tampa)"), pos = 0, giro = 0, quadro = 0;
  var REPOUSO = -26, vagas = [], calmo = matchMedia("(prefers-reduced-motion:reduce)").matches;
  var mod = function(a, b){ return ((a % b) + b) % b; };
  function doMod(p){ return MODS[ids[mod(p, n)]]; }
  cubo.querySelector(".tampa").style.backgroundImage = Voxel.granulado();
  function gira(g){
    giro = g; cubo.style.transform = "rotateY(" + (REPOUSO - g * 90) + "deg)";
    var perto = Math.round(g);
    for(var p = perto - 1; p <= perto + 2; p++){
      var f = faces[mod(p, 4)], m = doMod(p);
      if(f.dataset.id !== m.id){ f.dataset.id = m.id; f.style.backgroundImage = "url(" + foto(m.id, true) + ")"; f.style.setProperty("--c", m.cores.topo); }
      f.style.setProperty("--sombra", p === perto ? 0 : .45);
    }
  }
  function mostra(){
    var m = doMod(pos), i = mod(pos, n);
    corDaPagina(m);
    $("pNome").textContent = m.nome; $("pFrase").textContent = m.frase; $("pVer").href = "#/mod/" + m.id;
    Voxel.ilha($("ilha"), m.cores, i + 1);
    vagas.forEach(function(v, k){ v.setAttribute("aria-current", k === i); });
    var b = $("barrinha"), v = vagas[i]; b.scrollLeft = v.offsetLeft - b.offsetLeft - (b.clientWidth - v.offsetWidth) / 2;
  }
  function vaiPara(p){
    var de = giro, t0 = performance.now(), dur = Math.min(900, 420 + Math.abs(p - de) * 90);
    cancelAnimationFrame(quadro); var mudou = p !== pos; pos = p; if(mudou) mostra();
    if(calmo){ gira(p); return; }
    (function passo(t){
      var x = Math.max(0, Math.min(1, (t - t0) / dur)), e = 1 - Math.pow(1 - x, 3);
      gira(de + (p - de) * e); if(x < 1) quadro = requestAnimationFrame(passo);
    })(t0);
  }
  ids.forEach(function(id, i){
    var b = cria("button", "vaga"), im = cria("img"); b.type = "button"; b.setAttribute("aria-label", MODS[id].nome);
    im.src = foto(id, true); im.alt = ""; b.appendChild(im);
    b.onclick = function(){ var d = mod(i - pos, n); if(d > n / 2) d -= n; vaiPara(pos + d); };
    $("barrinha").appendChild(b); vagas.push(b);
  });
  var cena = $("cena"), toque = null;
  cena.addEventListener("pointerdown", function(e){ if(e.button) return; cancelAnimationFrame(quadro); toque = { x: e.clientX, g: giro, t: performance.now(), andou: 0 }; try{ cena.setPointerCapture(e.pointerId); }catch(_){} });
  cena.addEventListener("pointermove", function(e){ if(!toque) return; toque.andou = e.clientX - toque.x; gira(toque.g - toque.andou / (cubo.offsetWidth * 1.15)); });
  function solta(e){
    if(!toque) return; var t = toque; toque = null;
    if(e.type === "pointerup" && Math.abs(t.andou) < 7){ if(Math.abs(giro - pos) < .05) location.hash = "#/mod/" + doMod(pos).id; else vaiPara(pos); return; }
    var vel = t.andou / Math.max(1, performance.now() - t.t), alvo = Math.round(giro - vel * .5);
    if(alvo === pos && Math.abs(t.andou) > 40) alvo = pos - Math.sign(t.andou);
    vaiPara(alvo);
  }
  cena.addEventListener("pointerup", solta); cena.addEventListener("pointercancel", solta);
  document.addEventListener("keydown", function(e){
    if($("inicio").hidden || Download.ocupado()) return;
    if(e.key === "ArrowLeft") vaiPara(pos - 1); if(e.key === "ArrowRight") vaiPara(pos + 1);
  });

  /* ---------- mural ---------- */
  $("muralTitulo").textContent = "Todos os " + n + " mods";
  ids.forEach(function(id){
    var m = MODS[id], a = cria("a", "bloco" + (m.largo ? " largo" : "")), im = cria("img");
    a.href = "#/mod/" + id; a.dataset.id = id; pinta(a, m.cores);
    im.src = foto(id, !m.largo); im.alt = ""; im.loading = "lazy";
    a.appendChild(im); a.appendChild(cria("span", "", m.nome)); $("mural").appendChild(a);
  });

  /* ---------- página do mod ---------- */
  var aberto = null, batidas = 0, esfria;
  function humano(){ try{ return sessionStorage.getItem("njmods-human") === "1"; }catch(_){ return false; } }
  function botao(){
    var b = $("mBaixar"), t = $("mBaixarTexto"); b.classList.remove("r1", "r2"); b.disabled = !aberto.baixar;
    if(!aberto.baixar){ t.textContent = "Download em breve"; return; }
    if(batidas) b.classList.add("r" + batidas);
    t.textContent = batidas ? (batidas === 1 ? "Quebre o bloco: mais 2" : "Mais 1") : "Baixar mod" + (aberto.tamanho ? ", " + Download.tamanho(aberto.tamanho) : "");
  }
  /* primeiro download da visita: 3 toques pra quebrar o bloco. Entra no lugar dos 3 joguinhos de verificação. */
  $("mBaixar").addEventListener("click", function(){
    if(!aberto || !aberto.baixar) return;
    if(!humano() && ++batidas < 3){
      clearTimeout(esfria); esfria = setTimeout(function(){ batidas = 0; if(aberto) botao(); }, 5000);
      if(navigator.vibrate) navigator.vibrate(12); botao(); return;
    }
    clearTimeout(esfria); batidas = 0; try{ sessionStorage.setItem("njmods-human", "1"); }catch(_){}
    botao(); Download.iniciar(aberto);
  });
  function abre(m, novo){
    aberto = m; if(novo) batidas = 0; corDaPagina(m);
    $("mFoto").src = foto(m.id, false); $("mFoto").alt = "Arte do mod " + m.nome; $("tela").classList.toggle("quadrada", !m.largo); $("mod").classList.toggle("lado", !m.largo);
    $("mNome").textContent = m.nome; $("mFrase").textContent = m.frase;
    var f = $("mFicha"); f.textContent = "";
    [["Versão", m.versao], ["Minecraft", m.minecraft], ["Idioma", m.idioma], ["Experimentos", m.semExperimentos ? "Não precisa ligar" : null]].forEach(function(x){
      if(!x[1]) return; var d = cria("div"); d.appendChild(cria("dt", "", x[0])); d.appendChild(cria("dd", "", x[1])); f.appendChild(d);
    });
    $("mAviso").hidden = !m.aviso; $("mAviso").textContent = m.aviso || ""; $("mBeta").hidden = !m.beta;
    var p = $("mPartes"); p.textContent = "";
    m.partes.forEach(function(x){ var d = cria("div"); d.appendChild(cria("h3", "", x[0])); d.appendChild(cria("p", "", x[1])); p.appendChild(d); });
    /* as novidades vêm do versions.json: só o que é novo, ou tudo quando a versão mudou */
    var nov = (m.destaques || []).filter(function(t){ return !/^(Não )?[Pp]recisa /.test(t) && (m.versao !== m.versaoBase || /^NOVO/.test(t)); });
    var ul = $("mNovidades").querySelector("ul"); ul.textContent = "";
    nov.forEach(function(t){ t = t.replace(/^NOVO[^:]*:\s*/, ""); ul.appendChild(cria("li", "", t.charAt(0).toUpperCase() + t.slice(1))); });
    $("mNovidades").hidden = !nov.length;
    $("mCredito").textContent = m.credito || ""; botao();
  }
  var quadroMod = $("quadro"), tela = $("tela");
  quadroMod.addEventListener("pointermove", function(e){
    if(calmo) return; var r = quadroMod.getBoundingClientRect();
    tela.style.setProperty("--ry", ((e.clientX - r.left) / r.width - .5) * 34 + "deg"); tela.style.setProperty("--rx", (.5 - (e.clientY - r.top) / r.height) * 22 + "deg");
  });
  ["pointerleave", "pointercancel", "pointerup"].forEach(function(t){ quadroMod.addEventListener(t, function(){ tela.style.removeProperty("--ry"); tela.style.removeProperty("--rx"); }); });

  var rolagem = 0;
  function rota(ev){
    var x = location.hash.match(/^#\/mod\/([a-z]+)$/), m = x && MODS.hasOwnProperty(x[1]) ? MODS[x[1]] : null, vinhaDoInicio = !$("inicio").hidden;
    if(m){
      if(vinhaDoInicio) rolagem = scrollY;
      abre(m, true); $("inicio").hidden = true; $("mod").hidden = false; document.title = m.nome + " no NJ Mods"; scrollTo(0, 0);
      if(ev) $("mNome").focus({ preventScroll: true });
    } else {
      var ultimo = aberto; aberto = null; $("mod").hidden = true; $("inicio").hidden = false; document.title = "NJ Mods, por @0neajx";
      if(ultimo){ var d = mod(ids.indexOf(ultimo.id) - pos, n); if(d > n / 2) d -= n; pos += d; $("palco").classList.remove("cai"); }
      gira(pos); mostra(); if(ultimo) scrollTo(0, rolagem);
    }
  }
  addEventListener("hashchange", rota);

  /* ---------- aviso ---------- */
  function aviso(texto, rotulo, acao){ $("avisoTexto").textContent = texto; $("avisoVer").textContent = rotulo; $("avisoVer").onclick = function(){ $("aviso").hidden = true; acao(); }; $("aviso").hidden = false; }
  $("avisoFechar").onclick = function(){ $("aviso").hidden = true; };

  /* ---------- versões ao vivo ---------- */
  fetch("https://raw.githubusercontent.com/jeanvicen/RIKA/main/versions.json", { cache: "no-store" }).then(function(r){ if(!r.ok) throw 0; return r.json(); }).then(function(j){
    var visto = {}, agora = {}, mudou = [];
    try{ visto = JSON.parse(localStorage.getItem("njmods_seen") || "{}"); }catch(_){}
    var primeira = !Object.keys(visto).length;
    ids.forEach(function(id){
      var d = j[id], m = MODS[id]; if(!d) return;
      if(d.version && String(d.version) !== m.versao){ m.versao = String(d.version); m.tamanho = d.size || null; }
      if(d.download_url) m.baixar = d.download_url; if(d.file_name) m.arquivo = d.file_name;
      if(Array.isArray(d.highlights)) m.destaques = d.highlights;
      agora[id] = m.versao;
      if(!primeira && visto[id] !== m.versao){ mudou.push(m); m.novo = !visto[id]; }
    });
    try{ localStorage.setItem("njmods_seen", JSON.stringify(agora)); }catch(_){}
    mudou.forEach(function(m){ var b = document.querySelector('.bloco[data-id="' + m.id + '"]'); if(b) b.appendChild(cria("b", "selo", m.novo ? "Novo" : "Atualizou")); });
    if(mudou.length === 1) aviso(mudou[0].nome + (mudou[0].novo ? " chegou no app." : " atualizou pra " + mudou[0].versao + "."), "Ver", function(){ location.hash = "#/mod/" + mudou[0].id; });
    else if(mudou.length) aviso(mudou.length + " mods novos ou atualizados.", "Ver", function(){ location.hash = ""; setTimeout(function(){ $("mural").scrollIntoView({ behavior: "smooth" }); }, 60); });
    if(aberto) abre(aberto, false);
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

  rota();
})();
