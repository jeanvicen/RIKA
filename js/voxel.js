/* Desenho dos voxels em canvas: a ilha da entrada e o bloco que é montado no download. */
var Voxel = (function(){
  function rgb(h){ return [1,3,5].map(function(i){ return parseInt(h.substr(i,2),16); }); }
  function tom(c, f){ return "rgb(" + rgb(c).map(function(v){ return Math.round(Math.max(0, Math.min(255, f > 1 ? v + (255 - v) * (f - 1) : v * f))); }) + ")"; }
  function acaso(n){ var s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); }
  function preparar(cv, w, h){
    var d = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = Math.round(w * d); cv.height = Math.round(h * d);
    var g = cv.getContext("2d"); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); return g;
  }
  function quad(g, cor, p){ g.fillStyle = cor; g.strokeStyle = cor; g.lineWidth = .6; g.beginPath(); g.moveTo(p[0], p[1]); for(var i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i+1]); g.closePath(); g.fill(); g.stroke(); }
  /* cubo isométrico: (x,y) é a ponta de cima, a é meia largura */
  function cubo(g, x, y, a, cima, esq, dir){
    var b = a / 2, h = a * 1.12;
    quad(g, esq, [x-a, y+b, x, y+a, x, y+a+h, x-a, y+b+h]);
    quad(g, dir, [x+a, y+b, x, y+a, x, y+a+h, x+a, y+b+h]);
    quad(g, cima, [x, y, x+a, y+b, x, y+a, x-a, y+b]);
  }

  function ilha(cv, cores, semente){
    var W = 430, H = 300, N = 11, a = 19, g = preparar(cv, W, H), m = (N - 1) / 2;
    for(var i = 0; i < N; i++) for(var j = 0; j < N; j++){
      var d = Math.hypot(i - m, j - m) + acaso(i * 17 + j * 31 + semente) * 1.1;
      if(d > m + .35) continue;
      var x = W / 2 + (i - j) * a, y = 26 + (i + j) * a / 2;
      var alto = d > 3.4 && acaso(i * 7 + j * 13 + semente * 3) > .72 ? 1 : 0;
      var fundo = Math.max(1, Math.round((m + 1 - d) * .8 + acaso(i + j * 5 + semente) * 1.3));
      for(var k = fundo; k >= -alto; k--){
        var v = .9 + acaso(i * 3 + j * 11 + k * 5) * .22, grama = k === -alto, base = grama ? cores.topo : cores.fundo;
        var f = grama ? 1 : 1.12;
        cubo(g, x, y + k * a * 1.12, a, tom(base, v * 1.14 * f), tom(base, v * .78 * f), tom(base, v * .56 * f));
      }
      if(!alto && d > 2.9 && acaso(i * 23 + j * 3 + semente) > .8) cubo(g, x, y - 2, a * .34, tom(cores.luz, 1.2), tom(cores.luz, .9), tom(cores.luz, .7));
    }
  }

  function granulado(){
    var c = document.createElement("canvas"), g = c.getContext("2d"); c.width = c.height = 8;
    for(var i = 0; i < 64; i++){ var v = Math.round(80 + acaso(i) * 150); g.fillStyle = "rgb(" + v + "," + v + "," + v + ")"; g.fillRect(i % 8, i >> 3, 1, 1); }
    return "url(" + c.toDataURL() + ")";
  }

  /* Bloco de N×N×N montado de baixo pra cima. As duas faces recebem fatias da arte do mod. */
  function obra(cv, cores, foto){
    var N = 5, W = 300, H = 336, a = 26, alt = a * 1.12, vivo = true, alvo = 0, atual = 0, solto = false, img = new Image(), pronta = false;
    var calmo = matchMedia("(prefers-reduced-motion:reduce)").matches, lista = [];
    img.onload = function(){ pronta = true; }; img.src = foto;
    for(var k = 0; k < N; k++){
      var camada = [];
      for(var i = 0; i < N; i++) for(var j = 0; j < N; j++) camada.push([i, j, k, acaso(i * 9 + j * 5 + k * 3)]);
      camada.sort(function(p, q){ return (p[0] + p[1]) - (q[0] + q[1]) || p[3] - q[3]; });
      lista = lista.concat(camada);
    }
    function fatia(g, i, linha, x, y, dir){
      /* leva um quadrado da arte pra dentro do paralelogramo da face */
      var s = img.width / N, u = dir ? N - 1 - i : i;
      g.save();
      if(dir) g.transform(a, -a / 2, 0, alt, x, y + a); else g.transform(a, a / 2, 0, alt, x - a, y + a / 2);
      g.drawImage(img, u * s, linha * s, s, s, 0, 0, 1.03, 1.03);
      if(dir){ g.fillStyle = "rgba(0,0,0,.38)"; g.fillRect(0, 0, 1.03, 1.03); }
      g.restore();
    }
    function quadro(t){
      if(!vivo) return;
      if(solto && !calmo){ var c = (t / 4200) % 1; atual = c < .8 ? c / .8 : 1; }
      else if(calmo) atual = alvo; else atual += (alvo - atual) * .12;
      if(alvo === 1 && atual > .999) atual = 1;
      var g = preparar(cv, W, H), feitos = atual * lista.length;
      /* base: contorno do que falta */
      var bx = W / 2, by = H - 14 - N * a;
      quad(g, tom(cores.fundo, .62), [bx, by - 6, bx + N * a + 12, by + N * a / 2, bx, by + N * a + 6, bx - N * a - 12, by + N * a / 2]);
      for(var n = 0; n < lista.length; n++){
        if(n >= feitos) break;
        var q = lista[n], p = Math.min(1, (feitos - n) / 7), cai = atual === 1 ? 0 : (1 - p) * (1 - p) * 110;
        var x = bx + (q[0] - q[1]) * a, y = by + (q[0] + q[1]) * a / 2 - (q[2] + 1) * alt - cai, v = .92 + q[3] * .16;
        g.globalAlpha = Math.min(1, p * 2.5);
        cubo(g, x, y, a, tom(cores.topo, v * 1.15), tom(cores.topo, v * .8), tom(cores.topo, v * .55));
        if(pronta){
          if(q[1] === N - 1) fatia(g, q[0], N - 1 - q[2], x, y, false);
          if(q[0] === N - 1) fatia(g, q[1], N - 1 - q[2], x, y, true);
        }
      }
      g.globalAlpha = 1;
      requestAnimationFrame(quadro);
    }
    requestAnimationFrame(quadro);
    return { progresso: function(p){ solto = false; alvo = p; }, semNumero: function(){ solto = true; if(calmo) alvo = 1; }, parar: function(){ vivo = false; } };
  }
  return { ilha: ilha, granulado: granulado, obra: obra };
})();
