/* Download dos mods, todo dentro do app: robozinho, download, conferência e entrega.
   Os arquivos moram no próprio site (pasta arquivos/), então nenhuma página externa abre.
   Enquanto baixa, a escultura do mod é montada bloco por bloco (js/mundo.js). No fim, cada aparelho recebe o
   caminho que funciona nele pra abrir no Minecraft: navegador nenhum pode empurrar o arquivo sozinho pra dentro do jogo.
   A demora é de propósito: a barra leva no mínimo ESPERA pra encher, e nunca passa do que já baixou. */
var Download = (function(){
  var $ = function(id){ return document.getElementById(id); };
  var tela = $("baixando"), pilula = $("pilula"), obra = null, atual = null, voltarPara = null;
  var SEM_SINAL = 30000, ESPERA = 16000, LEITURA = 3200, CONFERENCIA = 2600, TROCA_DICA = 4200;
  var robo = $("bRobo"), prova = $("bProva"), dica = $("bDica");

  function mb(b){ var m = b / 1048576; return m < .1 ? Math.max(1, Math.round(b / 1024)) + " KB" : m.toFixed(m < 10 ? 1 : 0).replace(".", ",") + " MB"; }
  /* WebView não salva blob: ali a entrega usa o endereço do próprio site */
  function semBlob(){ return /; wv\)/.test(navigator.userAgent); }
  var UA = navigator.userAgent, APARELHO = semBlob() ? "webview" : /Android/.test(UA) ? "android" : /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1) ? "ios" : "pc";
  /* Android: se o jogo não estiver instalado, o próprio Chrome leva pra loja */
  function abrirJogo(){
    location.href = APARELHO === "android" ? "intent://#Intent;scheme=minecraft;package=com.mojang.minecraftpe;S.browser_fallback_url=" + encodeURIComponent("https://play.google.com/store/apps/details?id=com.mojang.minecraftpe") + ";end" : "minecraft://";
  }
  function construir(m){
    var c = $("obra"); c.textContent = ""; var cv = document.createElement("canvas"), w = null; c.appendChild(cv);
    try{ w = Mundo.criar(cv, { altura: 40, largura: 30, chuva: true }); }catch(_){}
    if(w){ w.mostra(m.id, m.cores, { ja: 1 }); w.obra(); return w; }
    c.textContent = ""; var im = document.createElement("img"); im.src = "images/mods/" + m.id + "-q.webp"; im.alt = ""; c.appendChild(im);
    return { progresso: function(f){ im.style.clipPath = "inset(" + (1 - f) * 100 + "% 0 0)"; }, festa: function(){ im.style.clipPath = ""; }, parar: function(){} };
  }
  function festejar(){
    if(obra) obra.festa(); if(navigator.vibrate) navigator.vibrate([14, 60, 14]);
    [0, 260, 520].forEach(function(ms, i){ setTimeout(function(){ var r = $("obra").getBoundingClientRect(); if(r.width) Caneta.lascas(r.left + r.width * [.5, .2, .8][i], r.top + r.height * .5, 22, 2); }, ms); });
  }
  function etapa(n){
    [].forEach.call($("bEtapas").children, function(li, i){ li.classList.toggle("feita", i < n); if(i === n) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current"); });
    robo.toggleAttribute("hidden", n !== 0); $("obra").hidden = n === 0;
  }
  /* espera que morre sozinha se o download for cancelado ou trocado */
  function depois(d, ms, f){ setTimeout(function(){ if(atual === d && !d.cancelado) f(); }, ms); }
  function sorteia(l){ l = l.slice(); for(var i = l.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), x = l[i]; l[i] = l[j]; l[j] = x; } return l; }
  function link(url, nome){
    var a = document.createElement("a"); a.href = url; a.download = nome || ""; a.rel = "noopener";
    document.body.appendChild(a); a.click(); a.remove();
  }
  function acoes(lista){
    var c = $("bAcoes"); c.textContent = "";
    lista.forEach(function(x){ var b = document.createElement("button"); b.type = "button"; b.className = "botao" + (x[2] ? " quieto" : ""); b.textContent = x[0]; b.onclick = x[1]; c.appendChild(b); });
  }
  function passos(m, comeco){
    var ol = $("bPassos"), p = [
      comeco,
      [["Espere o jogo avisar que a importação terminou."]],
      [["Nas configurações do mundo, ative o mod em "], ["Pacotes de Comportamento", "b"], [" e em "], ["Pacotes de Recursos", "b"], ["."]]
    ];
    if(m.beta) p.push([["No mesmo lugar, em Experimentos, ligue "], ["Beta APIs", "b"], ["."]]);
    ol.textContent = "";
    p.filter(Boolean).forEach(function(partes){
      var li = document.createElement("li"), d = document.createElement("div");
      partes.forEach(function(t){ var n = t[1] ? document.createElement(t[1]) : document.createTextNode(t[0]); if(t[1]) n.textContent = t[0]; d.appendChild(n); });
      li.appendChild(d); ol.appendChild(li);
    });
    ol.hidden = false;
  }
  function escreve(titulo, texto){ $("bTitulo").textContent = titulo; $("bTexto").textContent = texto; }
  function avisa(nome, x){ document.dispatchEvent(new CustomEvent(nome, { detail: x })); }
  function abrir(){ tela.hidden = false; avisa("baixando", true); pilula.hidden = true; document.body.style.overflow = "hidden"; $("bTitulo").focus({ preventScroll: true }); }
  function esconder(){
    tela.hidden = true; document.body.style.overflow = ""; avisa("baixando", false);
    if(atual && atual.andando) pilula.hidden = false; else limpar();
    if(voltarPara) voltarPara.focus({ preventScroll: true });
  }
  function limpar(){
    pilula.hidden = true;
    if(obra){ obra.parar(); obra = null; }
    if(atual && atual.blob) setTimeout(URL.revokeObjectURL, 60000, atual.blob);
    atual = null; $("bAbrir").hidden = true; tela.classList.remove("pronta");
  }

  /* ---------- 1. robozinho ---------- */
  function perguntar(m, d){
    etapa(0); robo.setAttribute("class", "robo");
    escreve("Opa, quem vem lá?", "O robozinho confere todo mundo antes de liberar o mod.");
    acoes([["Não sou um robô", function(){ ler(m, d); }], ["Voltar", esconder, 1]]);
  }
  function ler(m, d){
    robo.setAttribute("class", "robo lendo"); acoes([["Voltar", esconder, 1]]); $("bTitulo").focus({ preventScroll: true });
    escreve("Analisando você", "Fica paradinho aí.");
    depois(d, LEITURA / 2, function(){ $("bTexto").textContent = "Hmm, tem cara de quem joga Minecraft."; });
    depois(d, LEITURA, function(){ provar(m, d); });
  }
  function provar(m, d){
    var faltam = 3, outros = sorteia(Object.keys(MODS).filter(function(k){ return k !== m.id; })).slice(0, 6);
    robo.setAttribute("class", "robo");
    function conta(){ $("bTexto").textContent = faltam === 3 ? "São 3 blocos iguais." : faltam === 1 ? "Falta 1." : "Faltam " + faltam + "."; }
    escreve("Toque nos blocos: " + m.nome, ""); conta();
    prova.textContent = "";
    sorteia([m.id, m.id, m.id].concat(outros)).forEach(function(id){
      var b = document.createElement("button"), im = document.createElement("img");
      b.type = "button"; b.setAttribute("aria-label", MODS[id].nome); im.alt = ""; im.src = "images/mods/" + id + "-q.webp"; b.appendChild(im);
      b.onclick = function(){
        if(!faltam || b.className === "certo") return;
        if(id !== m.id){
          b.className = ""; void b.offsetWidth; b.className = "errado"; if(navigator.vibrate) navigator.vibrate(60);
          $("bTexto").textContent = "Esse é o " + MODS[id].nome + ". Procure outro."; return;
        }
        b.className = "certo"; b.setAttribute("aria-pressed", "true"); if(navigator.vibrate) navigator.vibrate(12);
        faltam--; conta(); if(!faltam) liberar(m, d);
      };
      prova.appendChild(b);
    });
    prova.hidden = false;
  }
  function liberar(m, d){
    robo.setAttribute("class", "robo feliz"); escreve("Tá liberado", "Humano confirmado. Bora montar o mod."); acoes([["Voltar", esconder, 1]]);
    depois(d, 1500, function(){ prova.hidden = true; baixar(m, d); });
  }

  /* ---------- 2. download ---------- */
  function dicas(m, d){
    var i = 0;
    (function troca(){
      if(atual !== d || !d.andando) return;
      var p = m.partes[i++ % m.partes.length], b = document.createElement("b"); b.textContent = p[0];
      dica.textContent = ""; dica.appendChild(b); dica.appendChild(document.createTextNode(p[1])); dica.hidden = false;
      setTimeout(troca, TROCA_DICA);
    })();
  }
  function baixar(m, d){
    var ctl = new AbortController(), vigia, relogio, total = m.tamanho || 0, lidos = 0, inteiro = false, comeco = performance.now(), encheu;
    var cheia = new Promise(function(ok){ encheu = ok; });
    function sinal(){ clearTimeout(vigia); vigia = setTimeout(function(){ ctl.abort(); }, SEM_SINAL); }
    function para(){ clearTimeout(vigia); clearInterval(relogio); d.andando = false; $("bPct").hidden = true; dica.hidden = true; }
    d.andando = true; d.cancelar = function(){ d.cancelado = true; ctl.abort(); para(); esconder(); };
    etapa(1); if(obra) obra.parar();
    obra = construir(m);
    $("bPct").hidden = false; $("bPct").textContent = "0%";
    escreve("Montando o mod", "Conectando");
    acoes([["Continuar navegando", esconder], ["Cancelar", d.cancelar, 1]]);
    dicas(m, d); sinal();
    relogio = setInterval(function(){
      var real = inteiro ? 1 : total ? Math.min(lidos / total, .99) : 0, f = Math.min(real, (performance.now() - comeco) / ESPERA), n = Math.floor(f * 100) + "%";
      $("bPct").textContent = n; pilula.textContent = m.nome + ": " + n;
      if(lidos) $("bTexto").textContent = total ? mb(total * f) + " de " + mb(total) : mb(lidos);
      if(obra) obra.progresso(f);
      if(f >= 1){ clearInterval(relogio); encheu(); }
    }, 100);
    fetch(m.baixar, { signal: ctl.signal }).then(function(r){
      if(!r.ok) throw new Error("HTTP " + r.status);
      var cl = +r.headers.get("content-length"); if(cl && !r.headers.get("content-encoding")) total = cl;
      var leitor = r.body.getReader(), pedacos = [];
      return (function ler(){
        return leitor.read().then(function(x){
          if(x.done) return new Blob(pedacos, { type: "application/octet-stream" });
          sinal(); pedacos.push(x.value); lidos += x.value.length; return ler();
        });
      })();
    }).then(function(arquivo){
      clearTimeout(vigia); inteiro = true; total = arquivo.size;
      return cheia.then(function(){ return conferir(m, d, arquivo); });
    }).then(function(x){ if(!d.cancelado){ para(); entregar(m, d, x); } }).catch(function(){
      if(d.cancelado) return;
      para();
      if(new URL(m.baixar, location.href).origin !== location.origin){ porFora(m, d); return; }
      etapa(1);
      escreve("O download parou", "Confira a internet e tente de novo.");
      acoes([["Tentar de novo", function(){ baixar(m, d); }], ["Fechar", esconder, 1]]);
      abrir();
    });
  }

  /* ---------- 3. conferência: lê o fim do zip, que só existe se o arquivo veio inteiro ---------- */
  function conferir(m, d, arquivo){
    etapa(2); $("bPct").hidden = true; pilula.textContent = m.nome + ": conferindo";
    escreve("Conferindo o pacote", "Abrindo o arquivo pra ver se veio inteiro.");
    var fim = arquivo.slice(Math.max(0, arquivo.size - 65557));
    return Promise.all([arquivo.slice(0, 2).arrayBuffer(), fim.arrayBuffer()]).then(function(p){
      var c = new Uint8Array(p[0]), v = new DataView(p[1]), i = v.byteLength - 22;
      while(i >= 0 && v.getUint32(i, true) !== 0x06054b50) i--;
      if(c[0] !== 80 || c[1] !== 75 || i < 0) throw new Error("arquivo incompleto");
      return { arquivo: arquivo };
    }).then(function(x){ return new Promise(function(ok){ setTimeout(ok, CONFERENCIA, x); }); });
  }

  /* Só pra link antigo de fora do site: baixa num quadro invisível, sem abrir página nenhuma. */
  function porFora(m, d){
    function puxa(){ var q = document.createElement("iframe"); q.hidden = true; q.src = m.baixar; document.body.appendChild(q); setTimeout(function(){ q.remove(); }, 120000); }
    puxa(); etapa(3); tela.classList.add("pronta"); if(obra) obra.festa(); avisa("baixou", m);
    escreve("O celular está baixando", m.arquivo);
    passos(m, [["Espere a notificação de download terminar, toque nela e escolha "], ["Minecraft", "b"], ["."]]);
    acoes([["Fechar", esconder], ["Baixar de novo", puxa, 1]]);
    abrir();
  }

  /* ---------- 4. entrega: salva e mostra como abrir no Minecraft daquele aparelho ---------- */
  function el(tag, classe, texto){ var e = document.createElement(tag); if(classe) e.className = classe; if(texto) e.textContent = texto; return e; }
  function avisoDesenhado(m, frase){
    var c = $("bAbrir"), f = el("div", "falso"), im = el("img"), d = el("div"), b = el("em", "", "Abrir"); c.textContent = ""; f.setAttribute("aria-hidden", "true");
    im.src = "images/mods/" + m.id + "-q.webp"; im.alt = ""; d.appendChild(el("b", "", "Download concluído")); d.appendChild(el("span", "", m.arquivo)); f.appendChild(im); f.appendChild(d); f.appendChild(b); c.appendChild(f);
    c.appendChild(el("p", "caneta", frase)); c.hidden = false; setTimeout(function(){ Caneta.risca(b, "circulo", 84, 52); }, 1100);
  }
  function frase(t){ var c = $("bAbrir"); c.textContent = ""; c.appendChild(el("p", "caneta", t)); c.hidden = false; }
  function entregar(m, d, x){
    d.blob = semBlob() ? null : URL.createObjectURL(x.arquivo);
    function salvar(){ link(d.blob || m.baixar, m.arquivo); }
    var ficha = null, saiu = false; try{ ficha = new File([x.arquivo], m.arquivo, { type: "application/octet-stream" }); }catch(_){}
    var manda = APARELHO === "ios" && ficha && navigator.canShare && navigator.canShare({ files: [ficha] });
    if(!manda) salvar();
    avisa("baixou", m); etapa(3); tela.classList.add("pronta"); festejar();
    escreve("Mod baixado", m.arquivo + ", " + mb(x.arquivo.size));
    if(manda){
      frase("Toque no botão e escolha Minecraft na lista.");
      acoes([["Abrir no Minecraft", function(){ navigator.share({ files: [ficha] }).then(perguntaSeDeu, function(e){ if(e.name !== "AbortError"){ salvar(); frase("O arquivo foi pros Downloads. Toque nele e escolha Minecraft."); } }); }], ["Salvar no aparelho", salvar, 1], ["Concluir", esconder, 1]]);
      passos(m, [["Se o Minecraft não aparecer, arraste a lista de apps pro lado e toque em "], ["Mais", "b"], ["."]]);
    } else if(APARELHO === "android"){
      avisoDesenhado(m, "Toque em Abrir no aviso do seu navegador. O Minecraft abre e instala sozinho.");
      acoes([["Abrir o Minecraft", abrirJogo], ["Salvar de novo", salvar, 1], ["Concluir", esconder, 1]]);
      passos(m, [["O aviso sumiu? O arquivo está na pasta "], ["Downloads", "b"], [" do celular. Toque nele e escolha Minecraft."]]);
      document.addEventListener("visibilitychange", function volta(){
        if(atual !== d){ document.removeEventListener("visibilitychange", volta); return; }
        if(document.hidden) saiu = true; else if(saiu){ document.removeEventListener("visibilitychange", volta); perguntaSeDeu(); }
      });
    } else if(APARELHO === "pc"){
      frase("Dê dois cliques no arquivo baixado. O Minecraft abre e instala sozinho.");
      acoes([["Abrir o Minecraft", abrirJogo], ["Salvar de novo", salvar, 1], ["Concluir", esconder, 1]]);
      passos(m, [["O arquivo está na pasta "], ["Downloads", "b"], [" do computador."]]);
    } else {
      frase("Toque na notificação de download e escolha Minecraft.");
      acoes([["Concluir", esconder], ["Salvar de novo", salvar, 1]]);
      passos(m, [["Sem notificação? Procure o arquivo na pasta "], ["Downloads", "b"], ["."]]);
    }
    function perguntaSeDeu(){
      if(atual !== d) return; $("bAbrir").hidden = true; escreve("E aí, instalou?", "O Minecraft avisa no topo da tela quando termina de importar.");
      acoes([["Deu certo", function(){ festejar(); escreve("Boa!", "Agora ligue o mod no seu mundo. O caminho está logo abaixo."); passos(m, null); acoes([["Concluir", esconder]]); }], ["Não abriu", socorro, 1]]);
    }
    function socorro(){
      escreve("Vamos resolver", "Tente nesta ordem.");
      var ol = $("bPassos"); ol.textContent = "";
      ["Abra a pasta Downloads do celular e toque em " + m.arquivo + ".", "Se o nome terminar em .zip, renomeie e apague só esse .zip do final.", "Ao tocar no arquivo, escolha Minecraft. Se ele não aparecer, abra o jogo uma vez, feche e toque no arquivo de novo.", "Confira a versão: este mod pede o Minecraft " + (m.minecraft || "mais recente") + "."].forEach(function(t){ var li = el("li"); li.appendChild(el("div", "", t)); ol.appendChild(li); });
      acoes([["Abrir o Minecraft", abrirJogo], ["Salvar de novo", salvar, 1], ["Concluir", esconder, 1]]);
    }
    abrir();
  }
  function iniciar(m){
    if(atual && atual.andando){ abrir(); return; }
    if(document.activeElement && !tela.contains(document.activeElement)) voltarPara = document.activeElement;
    limpar();
    atual = { m: m }; $("bPassos").hidden = true; pilula.textContent = m.nome;
    ["fundo", "topo", "luz"].forEach(function(c){ tela.style.setProperty("--" + c, m.cores[c]); pilula.style.setProperty("--" + c, m.cores[c]); });
    $("bPct").hidden = prova.hidden = dica.hidden = true; $("bPassos").hidden = true;
    perguntar(m, atual); abrir();
  }
  pilula.addEventListener("click", abrir);
  document.addEventListener("keydown", function(e){
    if(tela.hidden) return;
    if(e.key === "Escape") esconder();
    if(e.key === "Tab"){
      var f = tela.querySelectorAll("button"), p = f[0], u = f[f.length - 1];
      if(!p) return;
      if(e.shiftKey && (document.activeElement === p || !tela.contains(document.activeElement) || document.activeElement === $("bTitulo"))){ e.preventDefault(); u.focus(); }
      else if(!e.shiftKey && document.activeElement === u){ e.preventDefault(); p.focus(); }
    }
  });
  return { iniciar: iniciar, abrirJogo: abrirJogo, podeAbrir: function(){ return APARELHO !== "webview"; }, tamanho: mb, ocupado: function(){ return !tela.hidden || !!(atual && atual.andando); } };
})();
