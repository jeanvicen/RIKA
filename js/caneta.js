/* A caneta: tudo que é desenhado à mão no app. Dois usos:
   1. Caneta.risca(elemento, tipo) faz um traço torto (sublinha, circulo, seta) que se desenha na hora e fica "fervendo".
   2. Por cima da tela, o dedo ou o mouse deixam um risco da cor do mod, e cada toque solta lascas de bloco. */
var Caneta = (function(){
  var NS = "http://www.w3.org/2000/svg", calmo = matchMedia("(prefers-reduced-motion:reduce)").matches, semente = 1;
  function ac(){ semente = (semente * 16807) % 2147483647; return semente / 2147483647 - .5; }
  function curva(p){ var d = "M" + p[0][0].toFixed(1) + " " + p[0][1].toFixed(1); for(var i = 1; i < p.length - 1; i++) d += "Q" + p[i][0].toFixed(1) + " " + p[i][1].toFixed(1) + " " + ((p[i][0] + p[i+1][0]) / 2).toFixed(1) + " " + ((p[i][1] + p[i+1][1]) / 2).toFixed(1); var u = p[p.length - 1]; return d + "L" + u[0].toFixed(1) + " " + u[1].toFixed(1); }
  var formas = {
    sublinha: function(w, h){ var p = [], n = Math.max(4, Math.round(w / 40)), i; for(i = 0; i <= n; i++) p.push([w * i / n, h * .35 + ac() * 4]); for(i = n - 1; i > n * .25; i--) p.push([w * i / n, h * .78 + ac() * 4]); return [curva(p)]; },
    circulo: function(w, h){ var p = [], r = ac() * .3 - 2.3; for(var i = 0; i <= 22; i++){ var a = r + i / 20 * Math.PI * 2, k = .475 + i * .0009; p.push([w / 2 + Math.cos(a) * w * k + ac() * 3, h / 2 + Math.sin(a) * h * k + ac() * 3]); } return [curva(p)]; },
    seta: function(w, h){ var f = [w * .5, h - 3], p = []; for(var i = 0; i <= 8; i++){ var t = i / 8; p.push([w * (.12 + .38 * Math.sin(t * 1.57)) + ac() * 3 + Math.sin(t * 6.3) * w * .07, 3 + t * (h - 6) + ac() * 2]); } p[8] = f; return [curva(p), curva([[f[0] - 11 + ac() * 2, f[1] - 11], [f[0] - 4, f[1] - 4], f, [f[0] + 5, f[1] - 5], [f[0] + 10, f[1] - 12 + ac() * 2]])]; }
  };
  function risca(el, tipo, w, h){
    var s = document.createElementNS(NS, "svg"), r = el.getBoundingClientRect(); w = w || Math.max(30, r.width); h = h || (tipo === "sublinha" ? 16 : r.height);
    s.setAttribute("viewBox", "0 0 " + w + " " + h); s.setAttribute("class", "risco t-" + tipo); s.setAttribute("aria-hidden", "true"); s.setAttribute("preserveAspectRatio", "none");
    for(var k = 0; k < (calmo ? 1 : 3); k++){ var g = document.createElementNS(NS, "g"); formas[tipo](w, h).forEach(function(d, i){ var p = document.createElementNS(NS, "path"); p.setAttribute("d", d); p.setAttribute("pathLength", "1"); if(i) p.setAttribute("class", "depois"); g.appendChild(p); }); s.appendChild(g); }
    var velho = el.querySelector(":scope > .t-" + tipo); if(velho) velho.remove(); el.appendChild(s); return s;
  }

  /* ---------- risco do dedo e lascas ---------- */
  if(calmo) return { risca: risca, lascas: function(){} };
  var cv = document.createElement("canvas"), g = cv.getContext("2d"), tracos = [], solto = [], rodando = false, W = 0, H = 0, D = 1, cores = ["#ffd166", "#6b3fd1", "#1d1a52"];
  cv.className = "folha"; cv.setAttribute("aria-hidden", "true"); document.body.appendChild(cv);
  function medir(){ D = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; } medir(); addEventListener("resize", medir);
  function pega(){ var e = getComputedStyle(document.documentElement); cores = ["--luz", "--topo", "--fundo"].map(function(k){ return e.getPropertyValue(k).trim(); }); }
  var VIDA = 620;
  function quadro(t){
    g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); g.lineCap = g.lineJoin = "round"; g.strokeStyle = cores[0];
    tracos = tracos.filter(function(l){
      while(l.length && t - l[0].t > VIDA) l.shift();
      /* duas passadas tortas por cima uma da outra, como caneta de verdade */
      for(var v = 0; v < 2; v++) for(var i = 1; i < l.length; i++){ var a = l[i - 1], b = l[i], k = 1 - (t - b.t) / VIDA; if(k <= 0) continue; g.globalAlpha = v ? .35 : .9; g.lineWidth = Math.max(.6, (v ? 7 : 3.6) * k * b.f); g.beginPath(); g.moveTo(a.x + a.j * (v ? 3 : 1), a.y - a.j * (v ? 3 : 1)); g.lineTo(b.x + b.j * (v ? 3 : 1), b.y - b.j * (v ? 3 : 1)); g.stroke(); }
      return l.length || l.viva;
    });
    solto = solto.filter(function(p){
      var d = Math.min(40, t - p.u) / 16.7; p.u = t; p.vy += .42 * d; p.x += p.vx * d; p.y += p.vy * d; p.a += p.va * d; p.v -= .017 * d; if(p.v <= 0) return false;
      g.save(); g.globalAlpha = Math.min(1, p.v * 2); g.translate(p.x, p.y); g.rotate(p.a); var s = p.s, e = s * Math.abs(Math.cos(p.a * 1.7)) * .55;
      g.fillStyle = p.c; g.fillRect(-s / 2, -s / 2, s, s); g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(-s / 2, -s / 2 - e, s, e); g.restore(); return true;
    });
    if(tracos.some(function(l){ return l.length; }) || solto.length) requestAnimationFrame(quadro); else { rodando = false; g.clearRect(0, 0, W, H); tracos = tracos.filter(function(l){ return l.viva; }); }
  }
  function roda(){ if(!rodando){ rodando = true; requestAnimationFrame(quadro); } }
  var linha = null;
  function ponto(x, y){ if(!linha){ pega(); linha = []; linha.viva = true; tracos.push(linha); } var u = linha[linha.length - 1], d = u ? Math.hypot(x - u.x, y - u.y) : 0; if(u && d < 3) return; linha.push({ x: x, y: y, t: performance.now(), j: Math.random() * 1.6 - .8, f: Math.max(.45, Math.min(1.25, 1.35 - d / 70)) }); if(linha.length > 90) linha.shift(); roda(); }
  function fim(){ if(linha) linha.viva = false; linha = null; }
  function lascas(x, y, n, forca){ pega(); for(var i = 0; i < (n || 7); i++){ var a = Math.random() * 6.28, v = (1.5 + Math.random() * 3.5) * (forca || 1); solto.push({ x: x, y: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 3 * (forca || 1), a: a, va: Math.random() * .3 - .15, s: 4 + Math.random() * 7, v: 1, u: performance.now(), c: cores[i % 2] }); } if(solto.length > 160) solto.splice(0, solto.length - 160); roda(); }
  addEventListener("pointermove", function(e){ if(e.pointerType === "mouse") ponto(e.clientX, e.clientY); }, { passive: true });
  document.addEventListener("mouseleave", fim);
  addEventListener("touchmove", function(e){ var t = e.touches[0]; if(t) ponto(t.clientX, t.clientY); }, { passive: true });
  addEventListener("touchend", fim, { passive: true }); addEventListener("touchcancel", fim, { passive: true });
  addEventListener("click", function(e){ if(e.clientX || e.clientY) lascas(e.clientX, e.clientY); }, { passive: true });
  return { risca: risca, lascas: lascas };
})();
