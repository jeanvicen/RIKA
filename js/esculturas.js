/* Uma escultura de blocos pra cada mod. Tudo é desenhado por código, bloco por bloco.
   Pra criar a de um mod novo: uma função aqui embaixo com o mesmo <id> do mods.js.
   y cresce pra cima e o chão é 0. Cor com "*" na frente brilha no escuro (olho, joia, fogo).
   Mod sem escultura ganha um bloco com a cor dele. */
var Esculturas = (function(){
  function Obra(){ this.m = new Map(); }
  var o = Obra.prototype;
  o.p = function(x, y, z, c){ x = Math.round(x); y = Math.round(y); z = Math.round(z); this.m.set(x + "," + y + "," + z, [x, y, z, c]); return this; };
  o.tira = function(x, y, z){ this.m.delete(Math.round(x) + "," + Math.round(y) + "," + Math.round(z)); return this; };
  o.caixa = function(x0, y0, z0, x1, y1, z1, c){ for(var x = x0; x <= x1; x++) for(var y = y0; y <= y1; y++) for(var z = z0; z <= z1; z++) this.p(x, y, z, typeof c === "function" ? c(x, y, z) : c); return this; };
  o.bola = function(cx, cy, cz, r, c, ry, rz){
    ry = ry || r; rz = rz || r;
    for(var x = -Math.ceil(r); x <= r; x++) for(var y = -Math.ceil(ry); y <= ry; y++) for(var z = -Math.ceil(rz); z <= rz; z++)
      if(x * x / (r * r) + y * y / (ry * ry) + z * z / (rz * rz) <= 1.02) this.p(cx + x, cy + y, cz + z, typeof c === "function" ? c(x, y, z) : c);
    return this;
  };
  /* linha grossa de a até b; r pode afinar até r1 */
  o.linha = function(a, b, r, c, r1){
    var n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) * 1.6) || 1; if(r1 == null) r1 = r;
    for(var i = 0; i <= n; i++){ var t = i / n, q = r + (r1 - r) * t, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t, z = a[2] + (b[2] - a[2]) * t;
      var k = typeof c === "function" ? (c.length === 3 ? c(Math.round(x), Math.round(y), Math.round(z)) : c(t)) : c;
      if(q < .8) this.p(x, y, z, k); else this.bola(x, y, z, q, typeof c === "function" && c.length === 3 ? c : k); }
    return this;
  };
  /* anel: eixo "z" fica de frente pra você, "y" fica deitado */
  o.anel = function(cx, cy, cz, r, g, c, eixo){
    for(var i = 0, n = Math.ceil(r * 9); i < n; i++){ var a = i / n * Math.PI * 2, x = Math.cos(a) * r, y = Math.sin(a) * r, k = typeof c === "function" && c.length < 3 ? c(i / n) : c;
      if(!k) continue; if(eixo === "y") this.linha([cx + x, cy, cz + y], [cx + x, cy, cz + y], g, k); else this.linha([cx + x, cy + y, cz], [cx + x, cy + y, cz], g, k); }
    return this;
  };
  function acaso(n){ var s = Math.sin(n * 91.7 + 3.1) * 43758.5453; return s - Math.floor(s); }
  function mistura(){ var l = arguments; return function(x, y, z){ return l[Math.floor(acaso(x * 7 + y * 13 + z * 29) * l.length)]; }; }
  /* espada em pé ou inclinada, com fio claro e costas escuras */
  function espada(b, a, c, lam, fio, guarda, cabo, g){
    var d = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = Math.hypot(d[0], d[1], d[2]); d = d.map(function(v){ return v / n; });
    var l = [-d[1], d[0], 0], q = function(t, s){ return [a[0] + d[0] * t + l[0] * s, a[1] + d[1] * t + l[1] * s, a[2] + d[2] * t]; };
    for(var t = 0; t <= n; t += .5){ var w = t > n - 2 ? 0 : 1; b.p.apply(b, q(t, 0).concat(lam)); if(w){ b.p.apply(b, q(t, 1).concat(fio)); if(g) b.p.apply(b, q(t, -1).concat(g)); } }
    for(var s = -3; s <= 3; s += .5) b.p.apply(b, q(-1, s).concat(guarda));
    for(t = 2; t <= 6; t += .5) b.p.apply(b, q(-t, 0).concat(cabo)); b.p.apply(b, q(-7, 0).concat(guarda));
  }

  var M = {
    samuraisakura: function(b){
      var tronco = mistura("#4a2530", "#5b2f3a", "#3c1d28"), flor = mistura("#ffb7d5", "#ff9cc6", "#f783b4", "#ffd3e6", "#ff9cc6");
      b.linha([0, 0, 0], [1, 6, 0], 2.1, "#4a2530", 1.5).linha([1, 6, 0], [-1, 13, 0], 1.5, "#5b2f3a", 1.1).linha([0, 9, 0], [7, 14, 1], 1, "#4a2530").linha([0, 8, 0], [-7, 13, -1], 1, "#4a2530");
      [[-3, 0, 2], [3, 0, 2], [3, 0, -2], [-3, 0, -2]].forEach(function(r){ b.linha([0, 1, 0], r, .9, "#3c1d28"); });
      b.bola(-1, 18, 0, 6.3, flor, 4.3, 5).bola(7, 16, 1, 4.6, flor, 3.2, 4).bola(-7, 15, -1, 4.8, flor, 3.3, 4).bola(3, 21, -1, 4, flor, 2.6, 3.4);
      [[-10, 12, 0], [-8, 11, 2], [10, 13, 2], [8, 12, -1], [4, 13, 3], [-4, 13, 4], [-4, 12, 4], [9, 12, 2]].forEach(function(p){ b.p(p[0], p[1], p[2], "#ff9cc6").p(p[0], p[1] - 1, p[2], "#ffd3e6"); });
      for(var i = 0; i < 12; i++) b.p(-9 + i * 1.6, acaso(i) > .5 ? 0 : 1, 4 + Math.round(acaso(i + 9) * 3), "#ffb7d5");
      /* a katana de chapéu de palha cravada na frente da árvore */
      for(i = 0; i < 9; i++){ var kx = Math.round(9 - i * .34 - Math.sin(i / 9 * 3.1) * .9); b.p(kx, i, 7, "*#ffe6f2").p(kx - 1, i, 7, "#c9b4d6"); }
      b.caixa(4, 9, 6, 8, 9, 8, "#f2c14e"); for(i = 10; i < 14; i++) b.caixa(5, i, 7, 6, i, 7, i % 2 ? "#e0558f" : "#2b1a33");
    },
    arsenal: function(b){
      b.bola(0, 13, 0, 4.6, "#0b0718"); b.anel(0, 13, 0, 5.4, .5, "*#ffd166");
      b.anel(0, 13, 0, 8, 1, function(t){ return t * 40 % 2 < 1 ? "*#ffb640" : "#d9822b"; }, "y").anel(0, 13, 0, 10, .5, "#9a5cff", "y");
      for(var i = 0; i < 8; i++){ var a = i / 8 * Math.PI * 2 + .2, x = Math.cos(a), y = Math.sin(a), c = ["#cfd8ff", "#ffd166", "#b084ff", "#7ee0ff"][i % 4];
        b.linha([x * 9.5, 13 + y * 9.5, 0], [x * 13, 13 + y * 13, 0], .5, c); b.p(x * 13.8 - y, 13 + y * 13.8 + x, 0, "#f2c14e").p(x * 13.8 + y, 13 + y * 13.8 - x, 0, "#f2c14e").p(x * 13.8, 13 + y * 13.8, 0, "#f2c14e").p(x * 13.8, 13 + y * 13.8, 0, "#3b2466"); }
    },
    kurokami: function(b){
      espada(b, [-5, 7, 0], [9, 24, 0], "#1a1030", "*#b57bff", "#3a2266", "#7a3cff", "#2a1750");
      b.bola(-9, 18, 0, 3.3, function(x, y, z){ return x + y > 2 ? "*#bfe3ff" : "*#3f8cff"; }).bola(9, 9, 0, 3.3, function(x, y){ return x + y > 2 ? "*#ffc4c4" : "*#ff3d4f"; });
      b.anel(0, 14, 0, 12, .5, function(t){ return t * 60 % 3 < 2 ? "*#8f35ff" : null; });
      for(var i = 0; i < 9; i++) b.linha([-9 + i * 2.2, 0, -2 + acaso(i) * 4], [-9 + i * 2.2 + acaso(i + 3) * 2 - 1, 1 + acaso(i * 5) * 4, 0], .8, ["#3a1d78", "*#8f35ff", "#572bb0"][i % 3]);
    },
    mahoraga: function(b){
      b.anel(0, 14, 0, 8, 1.1, mistura("#f2c14e", "#e0a72f", "#ffd970"));
      for(var i = 0; i < 8; i++){ var a = i / 8 * Math.PI * 2, x = Math.cos(a), y = Math.sin(a);
        b.linha([x * 2, 14 + y * 2, 0], [x * 11, 14 + y * 11, 0], .9, i % 2 ? "#d99a2b" : "#f2c14e"); b.bola(x * 12.4, 14 + y * 12.4, 0, 1.3, "#ffe08a"); }
      b.bola(0, 14, 0, 2.6, "#c98522", 2.6, 2).bola(0, 14, 2, 1.2, "*#fff2c4").linha([0, 0, 0], [0, 2, 0], 1.6, "#8a5a1a"); b.caixa(-5, 0, -2, 5, 0, 2, "#a8701f");
    },
    hacknd: function(b){
      var f = mistura("#1b1030", "#261743", "#140b24", "#31205a");
      b.bola(0, 12, 0, 5.4, f, 6, 3.6).bola(0, 20, 0, 3.4, f, 3.4, 3).linha([-5, 15, 0], [-11, 8, 2], 2, "#261743", 1.4).linha([5, 15, 0], [11, 8, 2], 2, "#261743", 1.4);
      [[-11, 7], [11, 7]].forEach(function(p){ for(var i = -1; i <= 1; i++) b.linha([p[0] + i * 1.6, p[1], 2], [p[0] + i * 2.4, p[1] - 4, 3], .6, "#140b24"); });
      b.linha([-2, 22, 0], [-6, 27, 0], 1, "#31205a", .5).linha([2, 22, 0], [6, 27, 0], 1, "#31205a", .5).linha([-6, 27, 0], [-5, 29, 0], .5, "#5c4391").linha([6, 27, 0], [5, 29, 0], .5, "#5c4391");
      b.p(-2, 20, 3, "*#d28bff").p(-1, 20, 3, "*#d28bff").p(2, 20, 3, "*#d28bff").p(1, 20, 3, "*#d28bff").p(-2, 21, 3, "*#d28bff").p(2, 21, 3, "*#d28bff");
      b.bola(0, 12, 3, 1.5, "*#a03cff"); [[-1, 15], [1, 9], [3, 11], [-3, 10], [2, 14], [-2, 7]].forEach(function(p){ b.p(p[0], p[1], 4, "*#7a2bd6"); });
      for(var i = 0; i < 26; i++){ var a = i * 2.4, r = 2 + i * .28; b.bola(Math.cos(a) * r, 6 - i * .24, Math.sin(a) * r * .6, 1.1, ["#261743", "#1b1030", "#3d2a6b"][i % 3]); }
    },
    sukuna: function(b){
      var osso = mistura("#e9dcc3", "#f5ead4", "#d8c8aa");
      b.bola(0, 15, 0, 7, osso, 6.4, 6).caixa(-4, 7, -2, 4, 10, 5, osso); b.caixa(-5, 9, 2, 5, 10, 5, osso);
      [[-3, 15], [3, 15], [-3, 18.6], [3, 18.6]].forEach(function(p, i){ var r = i < 2 ? 1.9 : 1.2; for(var z = 2; z <= 7; z++) for(var x = -2; x <= 2; x++) for(var y = -2; y <= 2; y++) if(x * x + y * y <= r * r){ b.tira(p[0] + x, p[1] + y, z); } b.bola(p[0], p[1], 3, r, "#2a0d0c", r, 1).p(p[0], p[1], 4, "*#ff4a2e"); if(i < 2) b.p(p[0] + 1, p[1], 4, "*#ff4a2e"); });
      b.p(0, 12, 6, "#2a0d0c").p(0, 13, 6, "#2a0d0c"); for(var x = -4; x <= 4; x++){ b.p(x, 8, 6, x % 2 ? "#2a0d0c" : "#fff6e0").p(x, 7, 6, x % 2 ? "#2a0d0c" : "#fff6e0"); }
      [-1, 1].forEach(function(s){ b.linha([s * 6, 18, 0], [s * 11, 21, 0], 1.6, "#5a1d18", 1.2).linha([s * 11, 21, 0], [s * 11, 27, 0], 1.2, "#431310", .5); });
      for(var i = 0; i < 9; i++){ var a = -4 + i; b.linha([a * 2.4, 0, 0], [a * 1.5, 3 + (i % 2) * 2, 0], .9, i % 2 ? "#a5342a" : "#7c221b", .5); } b.caixa(-5, 3, -2, 5, 5, 3, mistura("#7c221b", "#5a1713")); b.anel(0, 13, -5, 11, .5, function(t){ return t * 70 % 4 < 2 ? "*#ff5a36" : null; });
    },
    demonblood: function(b){
      var v = mistura("#b3152a", "#c91d33", "#8f0f21");
      b.bola(0, 12, 0, 7, v, 7.5, 4.6); b.caixa(-5, 4, -1, 5, 6, 4, v);
      [-1, 1].forEach(function(s){
        b.linha([s * 5, 17, 1], [s * 10, 21, 0], 1.7, "#1f0d12", 1.3).linha([s * 10, 21, 0], [s * 8, 28, 0], 1.3, "#33151c", .5);
        b.linha([s * 1.5, 14, 5], [s * 5, 16, 4], 1, "#4d0716"); b.p(s * 2, 12, 5, "*#ffd84d").p(s * 3, 12, 5, "*#ffd84d").p(s * 4, 13, 4, "*#ffd84d").p(s * 3, 13, 5, "*#ffb640");
        b.linha([s * 3, 7, 5], [s * 3.4, 11, 6], .6, "#fff3dc").linha([s * 7, 11, 0], [s * 9, 8, 0], 1, "#8f0f21", .5);
      });
      b.caixa(-1, 9, 5, 1, 11, 6, "#8f0f21"); for(var x = -4; x <= 4; x++) b.p(x, 6, 5, x % 2 ? "#fff3dc" : "#2b060d").p(x, 7, 5, "#2b060d");
      b.bola(0, 18, 4, 1.1, "*#ff4a5e"); for(var i = 0; i < 7; i++) b.linha([-6 + i * 2, 4, 1], [-6 + i * 2, 4 - acaso(i) * 4, 1], .6, "#c4162c");
    },
    chastiefol: function(b){
      b.linha([-6, 1, 0], [3, 16, 0], .9, mistura("#d8a93a", "#b98420")); var d = [.515, .857], n = [-.857, .515];
      for(var t = 0; t <= 12; t += .5){ var w = t < 3 ? t * 1.25 : (12 - t) * .42; for(var s = -w; s <= w; s += .5) for(var z = -1; z <= 1; z++) if(!z || Math.abs(s) < w - 1) b.p(3 + d[0] * t + n[0] * s, 16 + d[1] * t + n[1] * s, z, Math.abs(s) < .6 ? "*#ffe45c" : Math.abs(s) > w - .9 ? "#3f8f35" : "#7cc84a"); }
      b.bola(2.4, 15, 0, 1.7, "*#9dff7a"); b.linha([1, 12, 0], [-4, 14, 0], .7, "#3f8f35").linha([2, 12, 0], [7, 11, 0], .7, "#3f8f35");
      [[-9, 3], [-2, 3], [4, 3], [9, 2]].forEach(function(p, i){ var h = 4 + i % 2 * 2; b.linha([p[0], 0, p[1]], [p[0], h, p[1]], .5, "#3f8f35"); for(var a = 0; a < 8; a++) b.p(p[0] + Math.cos(a * .785) * 1.6, h + 1 + Math.sin(a * .785) * 1.6, p[1], "#ffd23d"); b.p(p[0], h + 1, p[1], "#6b3f16").p(p[0], h + 1, p[1] + 1, "#6b3f16"); });
    },
    gauntlet: function(b){
      var o = mistura("#e8b83a", "#d49f27", "#f6cf5e");
      b.caixa(-4, 0, -3, 4, 8, 3, o).caixa(-5, 7, -4, 5, 9, 4, "#b57f18").caixa(-5, 0, -4, 5, 1, 4, "#b57f18").caixa(-5, 10, -3, 5, 17, 3, o);
      for(var i = 0; i < 4; i++){ var x = -5 + i * 2.8; b.caixa(Math.round(x), 18, -2, Math.round(x) + 1, 22 + [0, 2, 1, -1][i], 1, o); b.caixa(Math.round(x), 17, 2, Math.round(x) + 1, 18, 3, ["*#a24dff", "*#4d8dff", "*#ff4d4d", "*#ff9a3d"][i]); }
      b.caixa(6, 11, -1, 8, 14, 2, o).caixa(8, 14, -1, 9, 18, 1, o).caixa(7, 12, 3, 8, 13, 3, "*#5dff8f"); b.bola(0, 13, 3.4, 1.9, "*#ffe94d", 1.9, 1.4).caixa(-3, 3, 4, 3, 5, 4, "#f6cf5e");
    },
    godcaster: function(b){
      b.anel(0, 15, 0, 9, 1.5, function(t){ return ["*#a24dff", "*#7a2bd6", "*#d28bff"][Math.floor(t * 30) % 3]; });
      b.bola(0, 15, -1, 7.2, function(x, y, z){ return (x * x + y * y) > 34 ? "#4a1a7a" : "#12061f"; }, 7.2, 1);
      b.linha([0, 0, 4], [0, 17, 4], .8, "#3b2050").bola(0, 20, 4, 2.2, "*#ffb070").linha([-3, 17, 4], [0, 15, 4], .6, "#9a2f6b").linha([3, 17, 4], [0, 15, 4], .6, "#9a2f6b").linha([-3, 17, 4], [-3, 21, 4], .6, "#c4457f").linha([3, 17, 4], [3, 21, 4], .6, "#c4457f");
      for(var i = 0; i < 13; i++){ var a = i / 13 * Math.PI * 2; b.bola(Math.cos(a) * 12.6, 15 + Math.sin(a) * 12.6, 0, .9, ["*#ff6b6b", "*#7ee0ff", "*#ffd166", "*#9dff7a"][i % 4]); }
    },
    pactocelestial: function(b){
      b.anel(0, 23, 0, 4.4, .8, "*#ffe9a8", "y").bola(0, 17, 0, 2.6, "#f6e3c8").linha([0, 2, 0], [0, 13, 0], 3.4, "#fff8ea", 1.8); b.linha([0, 12, 2], [0, 4, 3.4], .6, "#d8a93a"); b.bola(0, 18.6, -.6, 2.9, "#e9c25a", 1.8, 2.8);
      b.p(-1, 17, 3, "#3a5fb0").p(1, 17, 3, "#3a5fb0");
      [-1, 1].forEach(function(s){ for(var i = 0; i < 7; i++){ var y = 14 + i * 1.3, l = 6 + i * .9; b.linha([s * 2, 12 + i * .5, -2], [s * (4 + l * .8), y + 1, -2.5], .9, i % 2 ? "#ffffff" : "#f3ead8", .6).linha([s * (4 + l * .8), y + 1, -2.5], [s * (3 + l), y - 6 + i * .5, -2.5], .8, i > 4 ? "#ffe3a1" : "#ffffff", .5); } });
      b.linha([6, 1, 3], [6, 14, 3], .6, "#c99a2b").bola(6, 15.6, 3, 1.5, "*#c17bff").caixa(-4, 0, -2, 4, 1, 3, "#7c4bd1");
    },
    heavenspell: function(b){
      var m = mistura("#a8541b", "#b96324", "#97470f"), d = [.34, .94], q = function(t, s, z){ return [-3 + d[0] * t - d[1] * s, 2 + d[1] * t + d[0] * s, z]; };
      for(var t = 0; t <= 14; t += .5){ var w = t < 6 ? 5 * Math.sin((t + 1.2) / 7.4 * Math.PI) + .6 : 3.9 * Math.sin((t - 4.8) / 9.6 * Math.PI) + .5; if(t > 5 && t < 8) w = Math.min(w, 2.7); for(var s = -w; s <= w; s += .5) for(var z = -1; z <= 1; z++){ var a = q(t, s, z); b.p(a[0], a[1], a[2], z === 1 && Math.abs(s) < w - .8 ? "#cf7a2f" : m(Math.round(a[0]), Math.round(a[1]), z)); } }
      b.linha(q(6, 0, 2), q(23, 0, 2), .8, "#22110a").linha(q(3, 0, 2), q(6, 0, 2), .6, "#22110a"); b.bola.apply(b, q(24, 0, 1).concat([1.5, "#7a3a10"]));
      [-1, 1].forEach(function(k){ b.linha(q(22, k * 2, 1), q(22, 0, 1), .5, "#22110a").linha(q(4.5, k * 2, 2), q(8, k * 1.6, 2), .5, "#3b1a08"); }); b.linha(q(6.5, -1, 3), q(6.5, 1, 3), .5, "#f3e0c0");
      b.linha([-9, 21, 4], [10, 9, 4], .5, "#f3e0c0").linha([-9, 20, 4], [10, 8, 4], .5, "#6b3410");
      [[-10, 12], [11, 20], [-8, 26]].forEach(function(p){ b.bola(p[0], p[1], 0, 1.2, "*#ffcb5c").linha([p[0] + 1, p[1], 0], [p[0] + 1, p[1] + 4, 0], .5, "*#ffcb5c").linha([p[0] + 1, p[1] + 4, 0], [p[0] + 3, p[1] + 3, 0], .5, "*#ffcb5c"); });
    },
    voidscythe: function(b){
      b.linha([7, 0, 0], [-3, 22, 0], 1.1, function(t){ return t * 12 % 2 < .5 ? "#d6a94a" : "#2b2358"; }).bola(-3, 22, 0, 2, "#3b2f7a").bola(-3, 22, 2, .9, "*#b06bff");
      for(var a = 0; a <= 1; a += .012){ var t = Math.PI * (.62 - a * .78), x = 1 + Math.cos(t) * 13.5, y = 12 + Math.sin(t) * 13.5, w = (1 - a) * 3.2 + .3; for(var s = 0; s <= w; s += .5) b.p(x - Math.cos(t) * s, y - Math.sin(t) * s, 0, s < .8 ? "*#b06bff" : s < 1.8 ? "#4c38b8" : "#231a5c").p(x - Math.cos(t) * s, y - Math.sin(t) * s, 1, s > .8 && s < w - .5 ? "#31268a" : "*#7a45ff"); }
      for(var i = 0; i < 10; i++) b.p(-10 + acaso(i) * 20, 4 + acaso(i + 20) * 20, -4 + acaso(i + 40) * 3, "*#c9a4ff");
    },
    villagernews: function(b){
      var p = mistura("#c08a6a", "#bb8363", "#c79272");
      b.caixa(-5, 9, -4, 5, 21, 4, p).caixa(-1, 9, 5, 1, 14, 7, "#a86f50").caixa(-5, 17, 5, 5, 17, 5, "#4a2c1c"); b.caixa(-5, 22, -4, 5, 22, 4, p);
      [-1, 1].forEach(function(s){ b.p(s * 2, 15, 5, "#3fae5a").p(s * 3, 15, 5, "#ffffff").p(s * 2, 16, 5, "#3fae5a").p(s * 3, 16, 5, "#ffffff"); });
      b.caixa(-7, 1, -3, 7, 8, 3, mistura("#3b2b4a", "#33243f")).caixa(-1, 3, 4, 1, 8, 4, "#b8323a").caixa(-3, 5, 4, -2, 8, 4, "#f2ead8").caixa(2, 5, 4, 3, 8, 4, "#f2ead8");
      b.caixa(-9, 0, 5, 9, 2, 8, mistura("#8a5a30", "#7a4d27", "#96653a")); b.linha([7, 3, 7], [6, 8, 7], .6, "#2a2f45").bola(5.6, 10, 7, 1.7, "#8d97b8"); b.caixa(-7, 3, 6, -4, 5, 6, "#2b3a6b").caixa(-6, 4, 7, -5, 4, 7, "*#ffc06b");
    },
    aottitans: function(b){
      var c = mistura("#b5523c", "#c8644a", "#9c4130", "#d27a5c"), M = mistura("#5f7486", "#54687a", "#6b8093");
      b.caixa(-13, 0, 1, 13, 7, 5, M); for(var x = -13; x <= 13; x += 4) b.caixa(x, 8, 2, x + 1, 9, 5, M);
      b.bola(0, 16, -2, 6.6, c, 8, 5.4); [[-3, 18], [3, 18]].forEach(function(p){ b.bola(p[0], p[1], 3, 1.6, "#2a100b", 1.4, 1).p(p[0], p[1], 4, "*#ffe08a"); });
      for(x = -4; x <= 4; x++) b.p(x, 11, 4, "#f6ead0").p(x, 12, 4, x % 2 ? "#e2d0ac" : "#f6ead0").p(x, 13, 3, "#7c2a1d"); b.linha([0, 14, 4], [0, 17, 4], .6, "#7c2a1d");
      [-1, 1].forEach(function(s){ b.linha([s * 2, 22, 2], [s * 5, 14, 3], .7, "#e9a07e"); for(var i = 0; i < 4; i++) b.linha([s * (7 + i * 1.6), 10, 3], [s * (7 + i * 1.6), 6, 6], .8, i % 2 ? "#c8644a" : "#b5523c"); });
      for(var i = 0; i < 9; i++) b.bola(-6 + i * 1.5, 25 + acaso(i) * 3, -3 + acaso(i + 4) * 3, .9 + acaso(i + 8), "#dfe6ec");
    },
    legendaryfight: function(b){
      espada(b, [-7, 7, 1], [8, 25, 1], "*#ffc94d", "*#fff0b8", "#8a5a1a", "#2b2018", "#d98a1f"); espada(b, [7, 7, -2], [-8, 25, -2], "*#ff5a36", "*#ffb07a", "#5a1713", "#2b2018", "#a8231a");
      b.linha([0, 1, -5], [0, 27, -5], .9, "#6a3bc4").linha([1, 4, -5], [1, 25, -5], .5, "*#b98bff").linha([-4, 20, -5], [4, 20, -5], .8, "#3b2466"); b.bola(0, 15, 0, 1.8, "*#fff6d8");
      b.caixa(-8, 0, -3, 8, 1, 3, mistura("#4b4640", "#3c3833", "#5a544c")); for(var i = 0; i < 12; i++) b.p(-9 + acaso(i) * 18, 3 + acaso(i + 30) * 22, 3, "*#ffb14a");
    },
    demonvamp: function(b){
      for(var y = 9; y <= 27; y++){ var w = y > 24 ? 28 - y : 3 - (y % 3 === 0 ? 1 : 0), s = Math.round(Math.sin(y * .5) * .8); for(var x = -w; x <= w; x++) b.p(x + s, y, 0, Math.abs(x) === w ? "#2a0a0c" : (x + y) % 4 === 0 ? "*#ff5a36" : "#8f1f18"); b.p(s, y, 1, "*#ff3a2a"); }
      [-1, 1].forEach(function(k){ b.linha([0, 7, 0], [k * 6, 8, 0], 1.2, "#2a1516", .9).linha([k * 6, 8, 0], [k * 8, 13, 0], .9, "#3b1d1e", .5).linha([k * 3, 7, 0], [k * 5, 4, 0], .8, "#2a1516", .5); });
      b.linha([0, 0, 0], [0, 6, 0], .9, "#4a1a18").bola(0, 8, 1, 1.6, "*#ff3a2a"); for(var i = 0; i < 9; i++) b.linha([-9 + i * 2.2, 0, 2], [-9 + i * 2.2, acaso(i + 2) * 3, 2], .8, "#3b0f0e");
    },
    /* planeta com anel de ouro nas mãos abertas do Criador, e duas luas em volta */
    criador: function(b){
      b.bola(0, 15, 0, 6, function(x, y, z){ var n = Math.sin(x * .8 + 1) + Math.cos(z * .7 + y * .5) + Math.sin(y * .9); return Math.abs(y) > 4.6 ? "#eef6ff" : n > .5 ? "#5fa043" : n > .2 ? "#c9b26a" : acaso(x + y * 9 + z * 5) > .8 ? "#4aa0e6" : "#2468b8"; });
      for(var i = 0; i < 110; i++){ var a = i / 110 * Math.PI * 2; [9, 10, 11].forEach(function(r){ b.p(Math.cos(a) * r, 15 + Math.cos(a) * r * .32, Math.sin(a) * r, r === 10 ? "*#ffe08a" : "#d99a2e"); }); }
      b.bola(-9, 23, 2, 1.8, mistura("*#ff8a3a", "#a8321a")).bola(9, 8, 3, 1.6, mistura("*#d08cff", "#6a2cc0"));
      [-1, 1].forEach(function(k){ b.linha([k * 2, 0, 0], [k * 5, 6, 1], 1.5, mistura("#2a1660", "#1c0f48", "#3b2080"), 1.1); for(var d = -1; d <= 1; d++) b.linha([k * 5, 6, 1 + d], [k * 7, 9, 1 + d * 2], .6, "#f1e6c8"); });
      b.bola(0, 3, 0, 1.6, "*#ffd27a").anel(0, 0, 0, 7, .5, "#d99a2e", "y");
    },
    besouroserra: function(b){
      /* busto do besouro com as duas mandíbulas de serra e o motor no peito */
      var casco = mistura("#1b7480", "#186873", "#218390"), serra = function(x0, y0, x1, y1, z){ var n = Math.ceil(Math.hypot(x1 - x0, y1 - y0)), dx = (x1 - x0) / n, dy = (y1 - y0) / n;
        for(var i = 0; i <= n; i++){ var x = x0 + dx * i, y = y0 + dy * i; for(var w = -1; w <= 1; w++) b.p(x - dy * w, y + dx * w, z, w ? "#2a2e33" : "#8a9098"); if(i % 2 === 0) [-2, 2].forEach(function(w){ b.p(x - dy * w, y + dx * w, z, "#eef2f5"); }); } b.p(x1 + dx, y1 + dy, z, "#eef2f5"); };
      b.caixa(-5, 0, -2, 5, 7, 2, casco).caixa(-6, 6, -2, 6, 9, 2, casco).caixa(-3, 1, 3, 3, 5, 3, "#c8783c").caixa(-2, 2, 4, 2, 4, 4, "#2a2e33").p(0, 3, 5, "*#ffb43c").p(-1, 3, 5, "#c8783c").p(1, 3, 5, "#c8783c");
      b.linha([3, 2, 4], [6, 0, 5], .6, "#8a9098").caixa(6, 0, 5, 8, 0, 5, "#d8302a");
      [-1, 1].forEach(function(s){ b.bola(s * 8, 8, 0, 2.6, casco).p(s * 3, 7, 3, "*#ffb43c").linha([s * 9, 6, 0], [s * 10, 3, 2], 1.3, "#26282c"); serra(s * 10, 2, s * 15, -0 + 9, 3); });
      b.caixa(-3, 10, -2, 3, 15, 3, casco).caixa(-1, 15, -2, 1, 16, 3, "#c8783c").caixa(-2, 10, 4, 2, 11, 4, "#26282c");
      [-1, 1].forEach(function(s){ b.caixa(s * 2, 13, 4, s * 2, 13, 4, "*#ffb43c").p(s * 3, 13, 4, "*#ffb43c").p(s * 4, 14, 1, "#c8783c").p(s * 5, 15, 1, "#c8783c"); serra(s * 5, 16, s * 8, 26, 1); });
      for(var i = 0; i < 8; i++) b.p(-10 + acaso(i) * 20, 11 + acaso(i + 20) * 14, 4, "*#ffd27a");
    },
    monarcasombras: function(b){
      b.bola(0, 11, 0, 5.4, function(x, y, z){ var k = Math.sin(Math.atan2(x, z) * 2 + y * .8); return k > .72 ? "*#e9ccff" : k > .35 ? "*#9a45ff" : "#0c0618"; });
      for(var i = 0; i < 64; i++){ var a = i / 64 * 6.283; if(i % 16 > 2) b.p(Math.cos(a) * 9, 11 + Math.sin(a) * 3.4, Math.sin(a) * 9, "*#b45cff"); }
      b.caixa(-5, 20, -5, 5, 21, 5, function(x, y){ return y === 20 && (x + 5) % 2 === 0 ? "*#b45cff" : "#2b1847"; }); for(var x = -4; x <= 4; x++) for(var z = -4; z <= 4; z++) for(var y = 20; y <= 21; y++) b.tira(x, y, z);
      [[-5, -5, 5], [5, -5, 5], [-5, 5, 5], [5, 5, 5], [0, 5, 8], [0, -5, 4], [-5, 0, 4], [5, 0, 4]].forEach(function(p){ for(var y = 0; y < p[2]; y++) b.p(p[0], 22 + y, p[1], y > p[2] - 3 ? "*#d59cff" : "#4a2390"); }); b.bola(0, 21, 5.6, 1.2, "*#f3e4ff");
      [[-10, 5], [10, 5], [-12, -3], [12, -3]].forEach(function(s){ var x = s[0], z = s[1]; b.caixa(x - 1, 0, z, x + 1, 5, z + 1, mistura("#150b24", "#1f1136", "#0d0717")).caixa(x - 1, 6, z - 1, x + 1, 8, z + 1, "#1a0e2c"); b.p(x - 1, 7, z + 1, "*#e9ccff").p(x + 1, 7, z + 1, "*#e9ccff"); });
      for(var j = 0; j < 70; j++){ var q = acaso(j) * 6.283, r = 5 + acaso(j + 90) * 8; b.p(Math.cos(q) * r, 0, Math.sin(q) * r, acaso(j + 7) > .7 ? "*#9a45ff" : "#1c0f30"); }
    },
    reinodanoite: function(b){
      /* três zumbis saindo do chão na frente da lua de sangue */
      var pele = mistura("#5b8a3c", "#4c7a32", "#67994a"), blusa = mistura("#0aa3a3", "#089090", "#12b0ae"), calca = mistura("#4a3aa8", "#3f3194");
      for(var x = -9; x <= 9; x++) for(var y = -9; y <= 9; y++) if(x * x + y * y <= 84) b.p(x, 17 + y, -6, acaso(x * 7 + y * 13) > .78 ? "*#b02424" : "*#e8463a");
      function zumbi(cx, cz, h, bravo){
        if(h > 3) b.caixa(cx - 2, 1, cz - 1, cx + 1, h - 1, cz, calca);
        b.caixa(cx - 2, h, cz - 1, cx + 1, h + 5, cz, blusa).caixa(cx - 2, h + 6, cz - 2, cx + 1, h + 9, cz + 1, pele);
        [-2, 1].forEach(function(s){ b.p(cx + s, h + 8, cz + 1, "*#ff5a3c"); }); b.caixa(cx - 1, h + 6, cz + 1, cx, h + 6, cz + 1, "#2c4a1e");
        [-1, 1].forEach(function(s){ var o = s < 0 ? cx - 3 : cx + 2; if(bravo){ b.linha([o, h + 5, cz], [o + s * 3, h + 9, cz + 1], .9, function(t){ return t < .35 ? "#0aa3a3" : "#5b8a3c"; }); } else { b.caixa(o, h + 4, cz - 1, o, h + 5, cz, blusa).caixa(o, h + 4, cz + 1, o, h + 5, cz + 5, pele); } });
      }
      zumbi(0, 2, 6, true); zumbi(-8, 4, 2, false); zumbi(9, 4, 2, false);
      for(var i = -13; i <= 13; i++) for(var z = -6; z <= 9; z++) if(i * i / 180 + (z - 1) * (z - 1) / 72 <= 1) b.p(i, 0, z, acaso(i * 5 + z * 17) > .7 ? "#3a1a24" : "#26121c");
      for(var j = 0; j < 10; j++) b.p(-11 + acaso(j) * 22, 5 + acaso(j + 30) * 20, 5, "*#ff9a5c");
    },
    frutasdodiabo: function(b){
      var casca = function(x, y, z){ var a = Math.atan2(z, x), h = (y - 12) / 8, k = Math.sin(a * 3 + h * 5 + Math.sin(h * 6 + a) * 1.8); return k > .62 ? "*#ffd27a" : k > .05 ? "#e0562a" : k > -.5 ? "#c23a22" : "#8a2418"; };
      b.bola(0, 11, 0, 8.4, casca, 8, 8.4); [[-5, 7, 3], [5, 7, 3], [0, 6, -5], [-4, 16, -3], [4, 16, 3]].forEach(function(p){ b.bola(p[0], p[1], p[2], 4.6, casca, 4.2, 4.6); });
      b.linha([0, 18, 0], [1, 24, 0], 1.2, "#5b3a1e", .9).linha([1, 24, 0], [4, 26, 0], .9, "#6f4a28", .6); b.linha([1, 21, 0], [6, 22, 2], 1.1, "#3f9a4a", .5).linha([1, 21, 0], [-5, 23, 1], 1.1, "#57b85c", .5);
      b.anel(0, 1, 0, 10, .8, function(t){ return Math.floor(t * 16) % 3 ? "#2f7fc4" : "*#9fe4ff"; }, "y"); b.caixa(-6, 0, -6, 6, 1, 6, mistura("#1f5f9c", "#2f7fc4", "#3b93d8"));
      for(var i = 0; i < 12; i++) b.p(Math.cos(i * .52) * 11, 6 + acaso(i) * 14, Math.sin(i * .52) * 11, "*#ffb14a");
    }
  };
  function bloco(b, c){ b.caixa(-6, 5, -6, 6, 17, 6, function(x, y, z){ return acaso(x * 3 + y * 7 + z * 11) > .6 ? c.luz : c.topo; }); }

  /* tira o miolo (ninguém vê) e devolve [x, y, z, r, g, b, brilho] por bloco, no máximo LIMITE */
  var LIMITE = 1500, pronto = {};
  function monta(id, cores){
    if(pronto[id]) return pronto[id];
    var b = new Obra(), m = b.m; if(M.hasOwnProperty(id)) M[id](b); else bloco(b, cores);
    var l = []; m.forEach(function(v){
      var x = v[0], y = v[1], z = v[2], k = function(a, b, c){ return m.has(a + "," + b + "," + c); };
      if(k(x + 1, y, z) && k(x - 1, y, z) && k(x, y + 1, z) && k(x, y - 1, z) && k(x, y, z + 1) && k(x, y, z - 1)) return;
      var h = v[3], br = h[0] === "*" ? 1 : 0, n = parseInt(h.slice(1 + br), 16);
      /* sombra de contato: quanto mais vizinho em cima, mais escuro */
      var so = 0; for(var a = -1; a <= 1; a++) for(var c = -1; c <= 1; c++) if(k(x + a, y + 1, z + c)) so++;
      var t = br ? 1 : (1 - so * .016) * (.93 + acaso(x * 5 + y * 3 + z * 17) * .13);
      l.push([x, y, z, (n >> 16) / 255 * t, (n >> 8 & 255) / 255 * t, (n & 255) / 255 * t, br]);
    });
    if(l.length > LIMITE) l = l.filter(function(_, i){ return Math.floor(i * LIMITE / l.length) !== Math.floor((i - 1) * LIMITE / l.length); });
    l.sort(function(p, q){ return p[1] - q[1] || p[0] * p[0] + p[2] * p[2] - q[0] * q[0] - q[2] * q[2]; });
    return pronto[id] = l;
  }
  return { monta: monta, limite: LIMITE, acaso: acaso };
})();
