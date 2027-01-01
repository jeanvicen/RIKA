/* O mundo 3D do app: WebGL puro, sem biblioteca. Uma ilha de blocos com a escultura do mod em cima.
   Trocar de mod faz os mesmos blocos voarem e se remontarem na escultura seguinte.
   Mundo.criar(canvas) devolve null quando o aparelho não tem WebGL 2; quem chama mostra a foto no lugar. */
var Mundo = (function(){
  var VS = "#version 300 es\n" +
    "layout(location=0) in vec3 v; layout(location=1) in vec3 n; layout(location=2) in vec4 p; layout(location=3) in vec4 c; layout(location=4) in float g;" +
    "uniform mat4 u; uniform mat4 r; out vec3 N; out vec4 C; out vec3 L; out float Y;" +
    "void main(){ float s = sin(g), k = cos(g); mat3 a = mat3(k,s,0.,-s,k,0.,0.,0.,1.) * mat3(k,0.,-s,0.,1.,0.,s,0.,k);" +
    " vec3 w = a * (v * p.w) + p.xyz; gl_Position = u * vec4(w, 1.); N = mat3(r) * (a * n); C = c; L = v * 2.; Y = p.y; }";
  var FS = "#version 300 es\nprecision mediump float; in vec3 N; in vec4 C; in vec3 L; in float Y; uniform vec3 z; uniform float e; out vec4 o;" +
    "void main(){ vec3 n = normalize(N); float d = max(dot(n, normalize(vec3(-.45,.75,.6))), 0.), h = .5 + .5 * n.y, b = pow(1. - abs(n.z), 2.5);" +
    /* quina clara em cada bloco, como bloco de verdade visto de perto */
    " vec3 a = abs(L); float m = max(min(max(a.x, a.y), max(a.y, a.z)), min(max(a.x, a.z), max(a.y, a.z))); m = a.x + a.y + a.z - max(a.x, max(a.y, a.z)) - min(a.x, min(a.y, a.z)); float q = smoothstep(.86, .99, m);" +
    " vec3 k = C.rgb * (.46 + .36 * h + .72 * d) + z * b * .22 + C.rgb * q * .07;" +
    " vec3 l = C.rgb * (1.06 + .10 * e) + vec3(q * .18); o = vec4(mix(k, l, C.a), 1.); }";
  var MAX = 1500, SOLO = 980, AR = 46, F = 9;
  function mat(a){ return new Float32Array(a); }
  function vezes(a, b){ var o = mat(16); for(var i = 0; i < 4; i++) for(var j = 0; j < 4; j++) o[j * 4 + i] = a[i] * b[j * 4] + a[4 + i] * b[j * 4 + 1] + a[8 + i] * b[j * 4 + 2] + a[12 + i] * b[j * 4 + 3]; return o; }
  function cor(h){ var n = parseInt(h.slice(1), 16); return [(n >> 16) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; }
  function suave(x){ return x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x); }
  function sobra(x){ x = x < 0 ? 0 : x > 1 ? 1 : x; var c = 1.3, y = x - 1; return 1 + (c + 1) * y * y * y + c * y * y; }
  var acaso = Esculturas.acaso;

  function criar(cv, op){
    op = op || {};
    var gl; try{ gl = cv.getContext("webgl2", { antialias: true, alpha: true, powerPreference: "low-power" }); }catch(_){} if(!gl) return null;
    function sh(t, s){ var x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; }
    var pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if(!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr); var U = {}; ["u", "r", "z", "e"].forEach(function(k){ U[k] = gl.getUniformLocation(pr, k); });
    var vs = []; [[0,0,1],[0,0,-1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]].forEach(function(n){
      var t = n[1] ? [1,0,0] : [0,1,0], b = [n[1]*t[2]-n[2]*t[1], n[2]*t[0]-n[0]*t[2], n[0]*t[1]-n[1]*t[0]];
      [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]].forEach(function(q){ for(var i = 0; i < 3; i++) vs.push((n[i] + b[i] * q[0] + t[i] * q[1]) / 2); vs.push(n[0], n[1], n[2]); }); });
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, mat(vs), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);
    var TOT = MAX + SOLO + AR, D = mat(TOT * F); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, D.byteLength, gl.DYNAMIC_DRAW);
    [[2, 4, 0], [3, 4, 16], [4, 1, 32]].forEach(function(a){ gl.enableVertexAttribArray(a[0]); gl.vertexAttribPointer(a[0], a[1], gl.FLOAT, false, F * 4, a[2]); gl.vertexAttribDivisor(a[0], 1); });
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.clearColor(0, 0, 0, 0);

    var calmo = matchMedia("(prefers-reduced-motion:reduce)").matches;
    /* de e para: x y z tam r g b brilho. emp e vel: empurrão do toque, que volta com mola */
    var de = mat(MAX * 8), para = mat(MAX * 8), emp = mat(MAX * 3), vel = mat(MAX * 3), atraso = mat(MAX), usados = 0, t0 = -1e9, DUR = 1500, mexeu = false;
    var solo = [], soloDe = [], giro = op.giro || .5, vGiro = 0, alvoGiro = null, tomba = .2, segura = false, obra = null, atual = null, vivo = true, visto = true, parado = false, marcado = 0, antes = 0, luz = [1, 1, 1], MV = null, P = null, festa = -1e9;
    for(var i = 0; i < MAX; i++) atraso[i] = acaso(i * 3.3);

    function ilha(c, semente){
      var R = 11.6, l = [], topo = cor(c.topo), fundo = cor(c.fundo), lz = cor(c.luz);
      for(var x = -12; x <= 12; x++) for(var z = -12; z <= 12; z++){
        var d = Math.hypot(x, z) + (acaso(x * 17 + z * 31 + semente) - .5) * 2.4; if(d > R) continue;
        var t = (.86 + acaso(x * 3 + z * 11) * .24) * (1 - .30 * Math.max(0, 1 - d / 8)); l.push([x, -1, z, topo[0] * t, topo[1] * t, topo[2] * t, 0, d]);
      }
      /* beirada e raiz de pedra pendurada embaixo da ilha */
      var b = []; l.forEach(function(v){ var d = v[7]; if(d > 7.6 || acaso(v[0] * 5 + v[2] * 9 + semente) > .86){ var n = 1 + Math.floor(acaso(v[0] * 7 + v[2] * 3 + semente) * 2.4); for(var k = 1; k <= n; k++){ var t = 1.25 - k * .16; b.push([v[0], -1 - k, v[2], fundo[0] * t + .05, fundo[1] * t + .05, fundo[2] * t + .05, 0]); } } });
      l = l.concat(b); if(l.length > SOLO) l.length = SOLO;
      for(var i = 0; i < 9 && l.length < SOLO; i++){ var a = i / 9 * 6.28 + acaso(i + semente), r = 8.4 + acaso(i * 3 + semente) * 2; l.push([Math.round(Math.cos(a) * r), 0, Math.round(Math.sin(a) * r), lz[0], lz[1], lz[2], .55, 0, .5]); }
      return l;
    }
    function agora(i, t, o){ /* posição do bloco i no meio do voo */
      var q = i * 8, x = (t - t0) / DUR, k = suave((x - atraso[i] * .42) / .58), v = Math.sin(k * Math.PI), a = atraso[i] * 6.28 + k * 3.2, f = mexeu ? 0 : v * (5 + atraso[(i * 7) % MAX] * 7);
      o[0] = de[q] + (para[q] - de[q]) * k + Math.cos(a) * f; o[1] = de[q + 1] + (para[q + 1] - de[q + 1]) * k + Math.sin(a * 1.3) * f * .5 + v * 3.5; o[2] = de[q + 2] + (para[q + 2] - de[q + 2]) * k + Math.sin(a) * f;
      for(var j = 3; j < 8; j++) o[j] = de[q + j] + (para[q + j] - de[q + j]) * k; o[3] *= 1 - v * .25; o[8] = v * 4 * (atraso[i] - .5) * 2;
    }
    var tmp = mat(9);
    function mostra(id, cores, o){
      o = o || {}; var t = performance.now(), l = Esculturas.monta(id, cores), i, q, n = l.length, lado = o.lado || 1, antigos = usados;
      for(i = 0; i < antigos; i++){ agora(i, t, tmp); for(q = 0; q < 8; q++) de[i * 8 + q] = tmp[q]; }
      /* cada bloco da escultura nova pega um bloco da antiga na mesma altura relativa; os que sobram encolhem */
      var m = Math.max(n, antigos), copia = antigos ? de.slice(0, antigos * 8) : null;
      for(i = 0; i < m; i++){
        q = i * 8;
        if(antigos){ var f = Math.floor(i / m * antigos) * 8, rep = Math.floor((i - 1) / m * antigos) * 8 === f && i; for(var j = 0; j < 8; j++) de[q + j] = copia[f + j]; if(rep) de[q + 3] = 0; }
        else { var a = acaso(i) * 6.28, r = 16 + acaso(i + 5) * 16; de[q] = Math.cos(a) * r; de[q + 1] = acaso(i + 9) * 34 - 4; de[q + 2] = Math.sin(a) * r; de[q + 3] = 0; }
        if(i < n){ var v = l[Math.floor(i)]; para[q] = v[0]; para[q + 1] = v[1]; para[q + 2] = v[2]; para[q + 3] = 1; para[q + 4] = v[3]; para[q + 5] = v[4]; para[q + 6] = v[5]; para[q + 7] = v[6]; if(!antigos) for(j = 4; j < 8; j++) de[q + j] = para[q + j]; }
        else { para[q] = de[q] * 1.5; para[q + 1] = -6; para[q + 2] = de[q + 2] * 1.5; para[q + 3] = 0; for(j = 4; j < 8; j++) para[q + j] = de[q + j]; }
      }
      usados = m; atual = id; t0 = calmo || o.ja ? -1e9 : t; luz = cor(cores.luz); DUR = o.dur || (antigos ? 1500 : 1900);
      soloDe = solo; solo = ilha(cores, id.length * 7 + id.charCodeAt(0)); if(!calmo && antigos){ vGiro += lado * .085; } acorda();
    }

    function medir(){
      var d = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if(!w || !h) return false;
      if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); return true;
    }
    function quadro(t){
      marcado = 0; if(!vivo || !visto || parado || document.hidden) return;
      var dt = Math.min(50, t - (antes || t)); antes = t; var p = dt / 16.7;
      if(!medir()){ acorda(); return; }
      if(alvoGiro !== null && !segura){ giro += (alvoGiro - giro) * .08 * p; if(Math.abs(alvoGiro - giro) < .002) alvoGiro = null; }
      if(!segura){ giro += vGiro * p; vGiro *= Math.pow(.955, p); if(!calmo && Math.abs(vGiro) < .004) giro += .0032 * p; tomba += (.2 - tomba) * .05 * p; }
      var asp = cv.width / cv.height, H = op.altura || 42, dist = Math.max(H, (op.largura || 33) / asp) / (2 * Math.tan(.30)), f = 1 / Math.tan(.30), n = 5, lo = 400;
      P = mat([f / asp, 0, 0, 0, 0, f, 0, 0, 0, 0, (lo + n) / (n - lo), -1, 0, 0, 2 * lo * n / (n - lo), 0]);
      var flu = calmo ? 0 : Math.sin(t / 1900) * .6, c = Math.cos(giro), s = Math.sin(giro), a = Math.cos(tomba), b = Math.sin(tomba);
      var R = vezes(mat([1,0,0,0, 0,a,b,0, 0,-b,a,0, 0,0,0,1]), mat([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1])), T = mat([1,0,0,0, 0,1,0,0, 0,0,1,0, 0, -(op.meio == null ? 10.5 : op.meio) + flu, 0, 1]), V = mat([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,-dist,1]);
      MV = vezes(vezes(V, R), T); var M = vezes(P, MV), k = 0, i, j, o = tmp, x = (t - t0) / DUR, vivoEmp = false;
      function poe(px, py, pz, ta, r, g, b, br, gi){ if(ta <= .01) return; var q = k++ * F; D[q] = px; D[q + 1] = py; D[q + 2] = pz; D[q + 3] = ta; D[q + 4] = r; D[q + 5] = g; D[q + 6] = b; D[q + 7] = br; D[q + 8] = gi; }
      var fe = (t - festa) / 1400, onda = fe > 0 && fe < 1;
      for(i = 0; i < usados; i++){
        if(x >= 1){ j = i * 8; for(var w = 0; w < 8; w++) o[w] = para[j + w]; o[8] = 0; if(!o[3]) continue; } else agora(i, t, o);
        j = i * 3;
        if(vel[j] || vel[j + 1] || vel[j + 2] || emp[j] || emp[j + 1] || emp[j + 2]){
          for(w = 0; w < 3; w++){ vel[j + w] = (vel[j + w] - emp[j + w] * .016 * p) * Math.pow(.90, p); emp[j + w] += vel[j + w] * p; }
          if(Math.abs(emp[j]) + Math.abs(emp[j + 1]) + Math.abs(emp[j + 2]) + Math.abs(vel[j]) + Math.abs(vel[j + 1]) < .02) for(w = 0; w < 3; w++) emp[j + w] = vel[j + w] = 0; else vivoEmp = true;
          o[0] += emp[j]; o[1] += emp[j + 1]; o[2] += emp[j + 2]; o[8] += (emp[j] + emp[j + 1]) * .22;
        }
        if(obra){ /* download: os blocos caem de cima, de baixo pra cima, conforme o arquivo chega */
          var z = obra.v * (usados + 60) - i; if(z <= 0) continue; z = Math.min(1, z / 60); o[1] += (1 - sobra(z)) * 16; o[3] *= Math.min(1, z * 2); o[8] += (1 - z) * 3;
        }
        if(onda){ var on = Math.sin(Math.max(0, Math.min(1, fe * 1.7 - o[1] / 28 * .7)) * Math.PI); o[3] *= 1 + on * .28; o[4] += on * .28; o[5] += on * .28; o[6] += on * .28; }
        poe(o[0], o[1], o[2], o[3], o[4], o[5], o[6], o[7], o[8]);
      }
      if(obra) obra.v += (obra.alvo - obra.v) * (calmo ? 1 : .09 * p);
      var mi = suave(x * 1.4);
      for(i = 0; i < solo.length; i++){ var v = solo[i], u = soloDe[i] || v, m2 = Math.min(1, Math.max(0, mi * 1.6 - Math.hypot(v[0], v[2]) / 22)); poe(v[0], v[1], v[2], v[8] || 1, u[3] + (v[3] - u[3]) * m2, u[4] + (v[4] - u[4]) * m2, u[5] + (v[5] - u[5]) * m2, v[6], 0); }
      if(!calmo) for(i = 0; i < AR; i++){ var ti = (t / (9000 + acaso(i) * 9000) + acaso(i + 50)) % 1, an = acaso(i + 20) * 6.28 + ti * 2, ra = 9 + acaso(i + 30) * 13; poe(Math.cos(an) * ra, op.chuva ? 30 - ti * 32 : -3 + ti * 32, Math.sin(an) * ra, .42 * Math.sin(ti * Math.PI), luz[0], luz[1], luz[2], .8, ti * 9 + i); }
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(U.u, false, M); gl.uniformMatrix4fv(U.r, false, R); gl.uniform3fv(U.z, luz); gl.uniform1f(U.e, calmo ? 0 : Math.sin(t / 420));
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, D.subarray(0, k * F)); gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, k);
      if(!calmo || x < 1 || vivoEmp || segura || obra || Math.abs(vGiro) > .0005 || onda) acorda();
    }
    function acorda(){ if(!marcado && vivo) marcado = requestAnimationFrame(quadro); }
    /* empurra os blocos perto do ponto tocado. forca pequena = mouse passando; grande = toque */
    function cutuca(cx, cy, forca, raio){
      if(!MV || calmo) return; var r = cv.getBoundingClientRect(), nx = (cx - r.left) / r.width * 2 - 1, ny = 1 - (cy - r.top) / r.height * 2, a = r.width / r.height, acertou = false;
      for(var i = 0; i < usados; i++){
        var q = i * 8; if(!para[q + 3]) continue; var x = para[q], y = para[q + 1], z = para[q + 2], M = MV, vx = M[0] * x + M[4] * y + M[8] * z + M[12], vy = M[1] * x + M[5] * y + M[9] * z + M[13], vz = M[2] * x + M[6] * y + M[10] * z + M[14];
        var dx = (P[0] * vx / -vz - nx) * a, dy = P[5] * vy / -vz - ny, d = Math.hypot(dx, dy); if(d > raio) continue;
        acertou = true; var k = (1 - d / raio) * forca, e = atraso[i] - .5, sx = dx / (d + .05) * k, sy = dy / (d + .05) * k + k * .35, sz = k * (.5 + e);
        /* do espaço da câmera de volta pro da escultura */
        vel[i * 3] += M[0] * sx + M[1] * sy + M[2] * sz; vel[i * 3 + 1] += M[4] * sx + M[5] * sy + M[6] * sz; vel[i * 3 + 2] += M[8] * sx + M[9] * sy + M[10] * sz;
      }
      acorda(); return acertou;
    }
    var olho = "IntersectionObserver" in window ? new IntersectionObserver(function(e){ visto = e[e.length - 1].isIntersecting; antes = 0; if(visto) acorda(); }) : null; if(olho) olho.observe(cv);
    function volta(){ antes = 0; if(!document.hidden) acorda(); } document.addEventListener("visibilitychange", volta); addEventListener("resize", acorda);
    cv.addEventListener("webglcontextlost", function(e){ e.preventDefault(); vivo = false; if(op.perdeu) op.perdeu(); });
    return {
      mostra: mostra, cutuca: cutuca, atual: function(){ return atual; },
      pega: function(){ segura = true; alvoGiro = null; vGiro = 0; acorda(); },
      arrasta: function(dx, dy){ giro += dx * .011; vGiro = dx * .011; tomba = Math.max(-.15, Math.min(.75, tomba + dy * .004)); acorda(); },
      solta: function(){ segura = false; acorda(); },
      obra: function(){ obra = { v: 0, alvo: 0 }; acorda(); }, progresso: function(f){ if(obra) obra.alvo = f; acorda(); },
      festa: function(){ obra = null; festa = performance.now(); if(!calmo) vGiro += .16; acorda(); },
      pausa: function(p){ parado = p; antes = 0; if(!p) acorda(); },
      parar: function(){ vivo = false; if(olho) olho.disconnect(); document.removeEventListener("visibilitychange", volta); removeEventListener("resize", acorda); var x = gl.getExtension("WEBGL_lose_context"); if(x) x.loseContext(); }
    };
  }
  return { criar: criar };
})();
