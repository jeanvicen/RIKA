/* Download dos mods.
   Arquivo no repositório (raw.githubusercontent.com): o site lê os bytes e mostra a porcentagem real.
   Arquivo em release do GitHub: o GitHub não deixa o site ler, então quem baixa é o navegador e
   a tela diz isso, sem inventar porcentagem. */
var Download = (function(){
  var $ = function(id){ return document.getElementById(id); };
  var tela = $("baixando"), pilula = $("pilula"), obra = null, atual = null, voltarPara = null;
  var SEM_SINAL = 30000;

  function mb(b){ var m = b / 1048576; return m < .1 ? Math.max(1, Math.round(b / 1024)) + " KB" : m.toFixed(m < 10 ? 1 : 0).replace(".", ",") + " MB"; }
  function leProgresso(m){
    var ua = navigator.userAgent, webview = /; wv\)/.test(ua), iosApp = navigator.standalone === true;
    return /^https:\/\/raw\.githubusercontent\.com\//.test(m.baixar) && window.ReadableStream && window.AbortController && !webview && !iosApp;
  }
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
      [["Toque no arquivo e escolha "], ["Minecraft", "b"], [". Ele também fica na pasta Downloads."]],
      [["Espere o jogo dizer que a importação terminou."]],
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
  function abrir(){ tela.hidden = false; pilula.hidden = true; document.body.style.overflow = "hidden"; $("bTitulo").focus({ preventScroll: true }); }
  function esconder(){
    tela.hidden = true; document.body.style.overflow = "";
    if(atual && atual.andando) pilula.hidden = false; else limpar();
    if(voltarPara) voltarPara.focus({ preventScroll: true });
  }
  function limpar(){
    pilula.hidden = true;
    if(obra){ obra.parar(); obra = null; }
    if(atual && atual.blob) setTimeout(URL.revokeObjectURL, 60000, atual.blob);
    atual = null;
  }

  function comReal(m, d){
    var ctl = new AbortController(), vigia, total = m.tamanho || 0;
    function sinal(){ clearTimeout(vigia); vigia = setTimeout(function(){ ctl.abort(); }, SEM_SINAL); }
    d.andando = true; d.cancelar = function(){ d.cancelado = true; ctl.abort(); };
    $("bPct").hidden = false; $("bPct").textContent = "0%";
    escreve("Montando o " + m.nome, "Conectando");
    acoes([["Continuar navegando", esconder], ["Cancelar", function(){ d.cancelar(); }, 1]]);
    sinal();
    fetch(m.baixar, { signal: ctl.signal, cache: "no-store" }).then(function(r){
      if(!r.ok) throw new Error("HTTP " + r.status);
      var cl = +r.headers.get("content-length"); if(cl && !r.headers.get("content-encoding")) total = cl;
      var leitor = r.body.getReader(), pedacos = [], lidos = 0;
      return (function ler(){
        return leitor.read().then(function(x){
          if(x.done) return { pedacos: pedacos, lidos: lidos };
          sinal(); pedacos.push(x.value); lidos += x.value.length;
          var f = total ? Math.min(lidos / total, .99) : 0, n = Math.floor(f * 100) + "%";
          $("bPct").textContent = n; pilula.textContent = m.nome + ": " + n;
          $("bTexto").textContent = mb(lidos) + (total ? " de " + mb(Math.max(total, lidos)) : "");
          if(obra) obra.progresso(f);
          return ler();
        });
      })();
    }).then(function(x){
      clearTimeout(vigia);
      if(d.cancelado) return;
      var c = x.pedacos[0];
      if(!c || c[0] !== 80 || c[1] !== 75) throw new Error("arquivo inválido");
      d.andando = false;
      d.blob = URL.createObjectURL(new Blob(x.pedacos, { type: "application/octet-stream" }));
      link(d.blob, m.arquivo);
      if(obra) obra.progresso(1);
      $("bPct").hidden = true;
      escreve("Mod baixado", m.arquivo + ", " + mb(x.lidos));
      passos(m, null);
      acoes([["Concluir", esconder], ["Salvar de novo", function(){ link(d.blob, m.arquivo); }, 1]]);
      abrir();
    }).catch(function(){
      clearTimeout(vigia); d.andando = false;
      if(d.cancelado){ esconder(); return; }
      $("bPct").hidden = true;
      escreve("O download parou", "Confira a internet e tente de novo. Se continuar, baixe direto pelo navegador.");
      acoes([["Tentar de novo", function(){ iniciar(m); }], ["Baixar pelo navegador", function(){ peloNavegador(m); }, 1], ["Fechar", esconder, 1]]);
      abrir();
    });
  }
  function peloNavegador(m){
    link(m.baixar, m.arquivo);
    $("bPct").hidden = true; if(obra) obra.semNumero();
    escreve("O navegador está baixando", m.arquivo + (m.tamanho ? ", " + mb(m.tamanho) : ""));
    passos(m, [["Acompanhe na notificação de download do celular até terminar."]]);
    acoes([["Fechar", esconder], ["Baixar de novo", function(){ link(m.baixar, m.arquivo); }, 1]]);
  }
  function iniciar(m){
    if(atual && atual.andando){ abrir(); return; }
    if(document.activeElement && !tela.contains(document.activeElement)) voltarPara = document.activeElement;
    limpar();
    atual = { m: m }; $("bPassos").hidden = true; pilula.textContent = m.nome;
    ["fundo", "topo", "luz"].forEach(function(c){ tela.style.setProperty("--" + c, m.cores[c]); pilula.style.setProperty("--" + c, m.cores[c]); });
    obra = Voxel.obra($("obra"), m.cores, "images/mods/" + m.id + "-q.webp");
    abrir();
    if(leProgresso(m)) comReal(m, atual); else peloNavegador(m);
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
  return { iniciar: iniciar, tamanho: mb, ocupado: function(){ return !tela.hidden || !!(atual && atual.andando); } };
})();
