// Os arquetipos de golpe. Cada poder do catalogo = arquetipo + parametros + cor da forma.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { NS, V, rnd, tenta, vivo, depois, repete, som, part, treme, fx, estouro, alvos, centro, fere, fereArea, foto, restaura, apagaEsfera, explode, imunes, quebraTerreno, podeFerir } from "./base.js";

export const CUSTO = { combo: 14, raio: 26, cratera: 20, rajada: 10, investida: 12, corte: 14, chuva: 24, mao: 26, vortice: 34, espinhos: 20, dreno: 18, domo: 28, orbita: 24, prisao: 22, lanca: 14, onda: 22, nova: 34, tempestade: 28, corrente: 20, clones: 34, pulso: 22, meteoro: 40, passo: 6, concentrar: 0, sentir: 4 };
export const RECARGA = { combo: 40, raio: 50, cratera: 50, rajada: 14, investida: 20, corte: 22, chuva: 60, mao: 60, vortice: 150, espinhos: 40, dreno: 60, domo: 160, orbita: 140, prisao: 90, lanca: 16, onda: 45, nova: 90, tempestade: 80, corrente: 40, clones: 260, pulso: 70, meteoro: 120, passo: 8, concentrar: 20, sentir: 40, v_fim: 200, v_todos: 60, v_metade: 100, parar: 300, c_segunda: 600, c_rebobinar: 80, c_treino: 200 };
const ANIM = { combo: "soco", raio: "raio", cratera: "chao", rajada: "apontar", investida: "soco", corte: "corte", chuva: "erguer", mao: "erguer", vortice: "raio", espinhos: "chao", dreno: "graca", domo: "graca", orbita: "graca", prisao: "apontar", lanca: "corte", onda: "chao", nova: "explodir", tempestade: "erguer", corrente: "apontar", clones: "graca", pulso: "explodir", meteoro: "erguer", passo: "", concentrar: "carregar", sentir: "graca", v_apagar: "apontar", v_esfera: "apontar", v_linha: "corte", v_todos: "estalar", v_metade: "estalar", v_fim: "explodir", v_banir: "apontar", parar: "estalar" };
export const anima = (e, a, o) => a && tenta(() => e.playAnimation("animation.nja.p." + a, o ?? { blendOutTime: .15 }));

// ---------- leitura de quem lanca (jogador ou rival)
const olho = (c) => tenta(() => c.e.getHeadLocation(), c.e.location);
const dir = (c) => (c.dirFixa ? c.dirFixa() : c.e.getViewDirection());
const mao = (c) => V.add(V.add(olho(c), dir(c), 1.1), { x: 0, y: -.35, z: 0 });
function mira(c, alc = 40) {
  const o = olho(c), d = dir(c);
  if (c.alvo && vivo(c.alvo)) return { loc: centro(c.alvo), e: c.alvo };
  const l = tenta(() => c.e.getEntitiesFromViewDirection({ maxDistance: alc }), []).map((h) => h.entity).filter((e) => podeFerir(c.e, e));
  if (l[0]) return { loc: centro(l[0]), e: l[0] };
  let m, md = .93; // ajuda de mira: cone de ~21 graus, essencial no celular
  for (const e of alvos(c.e, V.add(o, d, alc * .4), alc * .62, 24)) { const v = V.sub(centro(e), o), q = (v.x * d.x + v.y * d.y + v.z * d.z) / (V.len(v) || 1); if (q > md) { md = q; m = e; } }
  if (m) return { loc: centro(m), e: m };
  const b = tenta(() => c.dim.getBlockFromRay(o, d, { maxDistance: alc, includeLiquidBlocks: false, includePassableBlocks: false }));
  return { loc: b ? V.add(V.add(b.block.location, b.faceLocation), d, -.2) : V.add(o, d, alc) };
}
const solido = (dim, l) => tenta(() => { const b = dim.getBlock(l); return !!b && !b.isAir && !b.isLiquid; }, false);
function chao(dim, l, sobe = 6, desce = 24) {
  let y = Math.floor(l.y) + sobe;
  for (let i = 0; i < sobe + desce; i++, y--) if (solido(dim, { x: l.x, y, z: l.z }) && !solido(dim, { x: l.x, y: y + 1, z: l.z })) return { x: l.x, y: y + 1, z: l.z };
  return { ...l };
}
function dSeg(p, a, d, L) { const v = V.sub(p, a), t = Math.max(0, Math.min(L, v.x * d.x + v.y * d.y + v.z * d.z)); return V.dist(p, V.add(a, d, t)); }

// ---------- projeteis: um unico laco cuida de todos
const proj = new Set();
export function atira(c, o) {
  if (proj.size > 60) return;
  const q = { c, loc: { ...o.loc }, dir: V.norm(o.dir), vel: o.vel ?? 1.6, alc: o.alc ?? 48, r: o.r ?? 1.1, dano: o.dano, alvo: o.alvo, curva: o.curva ?? .16, fura: o.fura, tido: new Set(), ao: o.ao, v: fx(c.dim, o.nome ?? "esfera", c.f.cor, o.loc, { tam: o.tam ?? .5, giro: o.giro ?? 200, dir: o.dir, vida: 160, some: 0 }), n: 0 };
  proj.add(q);
}
export function tickProjeteis() {
  for (const q of proj) {
    let fim = !vivo(q.c.e);
    if (!fim) {
      if (q.alvo && vivo(q.alvo)) { q.dir = V.norm(V.mix(q.dir, V.norm(V.sub(centro(q.alvo), q.loc)), q.curva)); q.v.mira(q.dir); }
      const b = tenta(() => q.c.dim.getBlockFromRay(q.loc, q.dir, { maxDistance: q.vel, includeLiquidBlocks: false, includePassableBlocks: false }));
      const prox = b ? V.add(b.block.location, b.faceLocation) : V.add(q.loc, q.dir, q.vel);
      const meio = V.mix(q.loc, prox, .5);
      for (const e of alvos(q.c.e, meio, q.r + q.vel * .5 + .5, 6)) {
        if (q.tido.has(e.id)) continue; q.tido.add(e.id);
        fere(q.c.e, e, q.dano, { x: q.dir.x * .5, y: .12, z: q.dir.z * .5 }); part(q.c.dim, "fagulha", centro(e), q.c.f.a1, { n: 8, r: .3, v: 4 }); if (!q.fura) fim = true;
      }
      q.loc = prox; q.v.vai(prox); q.alc -= q.vel;
      if (++q.n % 2 === 0) part(q.c.dim, "fagulha", prox, q.c.f.a1, { n: 2, r: .15, v: .8 });
      if (b || q.alc <= 0) fim = true;
      if (fim && q.ao) tenta(() => q.ao(prox));
    }
    if (fim) { q.v.fim(); proj.delete(q); }
  }
}

// ---------- arquetipos
const G = {
  rajada(c, P) {
    const m = mira(c); 
    repete(P.n, P.n > 10 ? 2 : 3, (i) => {
      if (!vivo(c.e)) return false;
      const d = V.norm(V.add(V.norm(V.sub(m.e && vivo(m.e) ? centro(m.e) : m.loc, mao(c))), { x: rnd(-.12, .12), y: rnd(-.03, .14), z: rnd(-.12, .12) }, P.n > 3 ? 1 : .2));
      if (i % 2 === 0) { som(c.dim, "disparo", c.e.location, .8, rnd(.9, 1.25)); anima(c.e, "apontar"); }
      atira(c, { loc: mao(c), dir: d, dano: P.d * c.m, tam: .42 + P.d * .012, alvo: m.e, vel: 1.8, ao: (l) => { estouro(c.dim, l, c.f, .9); if (P.d >= 12 && i % 5 === 0) explode(c.e, l, 1.6); else som(c.dim, "impacto", l, .5, 1.3); } });
    });
  },
  lanca(c, P) {
    const m = mira(c, 60), d = V.norm(V.sub(m.loc, mao(c))); som(c.dim, "corte", c.e.location, 1, .8);
    atira(c, { nome: "lanca", loc: mao(c), dir: d, dano: P.d * c.m, tam: 1.1, giro: 0, alvo: m.e, vel: 2.6, fura: true, alc: 64, ao: (l) => { estouro(c.dim, l, c.f, 2.2, true); fereArea(c.e, l, 3, P.d * .5 * c.m, .6); if (P.d > 20) explode(c.e, l, 2); } });
  },
  raio(c, P) {
    const L = P.l; som(c.dim, "carga", c.e.location, 1, 1.5); const bola = fx(c.dim, "esfera", c.f.cor, mao(c), { tam: .1, vida: 14, giro: 400, some: 0 });
    repete(11, 1, (i) => { bola.vai(mao(c)).tam(.15 + L * .09 * i); if (i % 3 === 0) part(c.dim, "sumir", mao(c), c.f.a1, { n: 6, r: 1.6 + L, v: 4 }); }, () => {
      if (!vivo(c.e)) return bola.fim();
      bola.fim(); som(c.dim, "raio", c.e.location, 1.6, 1.15 - L * .12); if (L > 1.3) treme(c.dim, c.e.location, 40, .2 * L, 1.4);
      const o0 = mao(c), v = fx(c.dim, "feixe", c.f.cor, o0, { tam: L * 1.15, comp: 1, dir: dir(c), vida: 34 }), boca = fx(c.dim, "clarao", c.f.cor, o0, { tam: L * .8, giro: 500, vida: 32 }), pt = fx(c.dim, "esfera", c.f.cor, o0, { tam: L * 1.5, giro: 300, vida: 32 });
      const m0 = mira(c, P.c); let d = V.norm(V.sub(m0.loc, o0)); const seg = m0.e;
      repete(28, 1, (i) => {
        if (!vivo(c.e)) return false;
        const o = mao(c), q = seg && vivo(seg) ? V.norm(V.sub(centro(seg), o)) : dir(c); d = V.norm(V.mix(d, q, .3));
        const b = tenta(() => c.dim.getBlockFromRay(o, d, { maxDistance: P.c, includeLiquidBlocks: false, includePassableBlocks: false })), alc = Math.min(P.c, b ? V.dist(o, V.add(b.block.location, b.faceLocation)) + .3 : P.c, 6 + i * 9), f = V.add(o, d, alc);
        // o comprimento e multiplicado pelo tamanho da raiz no modelo
        v.vai(o).mira(d).comp(alc / (L * 1.15)); boca.vai(o); pt.vai(f);
        if (i % 10 === 2) for (const e of alvos(c.e, V.add(o, d, alc / 2), alc / 2 + L + 2, 60)) if (dSeg(centro(e), o, d, alc) < 1 + L) fere(c.e, e, P.d * .45 * c.m, { x: d.x * .7, y: .18, z: d.z * .7 });
        if (i % 4 === 0) part(c.dim, "fagulha", f, c.f.a1, { n: 12, r: L, v: 7 });
        if (b && i > 3 && i % 7 === 0) { explode(c.e, f, Math.min(7, 1.4 + L * 1.7)); }
      }, () => { v.fim(4); boca.fim(3); pt.fim(3); });
    });
  },
  corte(c, P) {
    const m = mira(c);
    repete(P.n, 4, (i) => { if (!vivo(c.e)) return false; anima(c.e, "corte"); som(c.dim, "corte", c.e.location, 1, rnd(.85, 1.3)); const d = V.norm(V.sub(m.e && vivo(m.e) ? centro(m.e) : m.loc, mao(c))); atira(c, { nome: "corte", loc: V.add(mao(c), { x: 0, y: (i % 2) * .5 - .2, z: 0 }), dir: d, dano: P.d * c.m, tam: 1.1 + P.d * .02, giro: 0, r: 2.1, vel: 1.9, alvo: m.e, curva: .1, fura: true, alc: 36, ao: (l) => part(c.dim, "fagulha", l, c.f.a1, { n: 14, r: 1, v: 5 }) }); });
  },
  investida(c, P) {
    const m = mira(c, P.c), a = c.e.location, d = V.norm(V.sub(m.loc, olho(c))), alc = Math.min(P.c, V.dist(a, m.loc)); let l = a;
    for (let k = 1; k <= alc; k++) { const q = V.add(a, d, k); if (solido(c.dim, q) || solido(c.dim, { ...q, y: q.y + 1 })) break; l = q; }
    som(c.dim, "passo", a, 1.2, .8); const r = fx(c.dim, "feixe", c.f.cor, V.add(a, { x: 0, y: 1, z: 0 }), { tam: .7, comp: V.dist(a, l) / .7, dir: V.sub(l, a), vida: 8 });
    c.imune(20); tenta(() => c.e.tryTeleport(l, { keepVelocity: false })); r.tam(.7);
    for (const e of alvos(c.e, V.mix(a, l, .5), alc / 2 + 3, 40)) if (dSeg(centro(e), a, d, alc + 2) < 2.6) { fere(c.e, e, P.d * c.m, { x: d.x * 1.4, y: .5, z: d.z * 1.4 }); part(c.dim, "fagulha", centro(e), c.f.a1, { n: 12, r: .4, v: 6 }); }
    depois(3, () => { estouro(c.dim, l, c.f, 3, true); som(c.dim, "impacto", l, 1.4); if (P.d >= 20) explode(c.e, l, 3); });
  },
  combo(c, P) {
    const m = mira(c, 28); if (!m.e) { // sem alvo: golpe no ar com onda curta
      const l = V.add(olho(c), dir(c), 3); estouro(c.dim, l, c.f, 2); som(c.dim, "impacto", l); fereArea(c.e, l, 3.5, P.d * c.m, 1); return; }
    const t = m.e, volta = c.e.location; c.imune(P.n * 3 + 25);
    repete(P.n, 3, (i) => {
      if (!vivo(c.e) || !vivo(t)) return false;
      const a = i * 2.4 + rnd(0, .5), q = centro(t), h = i % 3 === 2 ? 1.6 : 0, l = { x: q.x + Math.cos(a) * 1.9, y: t.location.y + h, z: q.z + Math.sin(a) * 1.9 };
      if (!solido(c.dim, l) && !solido(c.dim, { ...l, y: l.y + 1 })) tenta(() => c.e.teleport(l, { facingLocation: q }));
      if (i % 3 === 0) anima(c.e, "soco"); som(c.dim, i % 2 ? "impacto" : "passo", q, .9, rnd(1, 1.5)); fx(c.dim, "clarao", c.f.cor, q, { tam: .8, giro: 400, vida: 3, some: 0 }); part(c.dim, "fagulha", q, c.f.a1, { n: 9, r: .3, v: 6 });
      if (i % 3 === 0 || i === P.n - 1) fere(c.e, t, P.d * 3 * c.m * .8);
      else tenta(() => t.addEffect("slowness", 12, { amplifier: 6, showParticles: false }));
    }, () => { if (!vivo(c.e)) return; const q = vivo(t) ? centro(t) : c.e.location, d = V.norm(V.sub(q, volta)); som(c.dim, "kiai", q, 1.2); estouro(c.dim, q, c.f, 3.4, true); treme(c.dim, q, 20, .5, .3); if (vivo(t)) depois(4, () => vivo(t) && fere(c.e, t, P.d * 2 * c.m, { x: d.x * 3.2, y: .7, z: d.z * 3.2 })); });
  },
  nova(c, P) {
    som(c.dim, "carga", c.e.location, 1.3, 1.3); const o = () => centro(c.e), s = fx(c.dim, "esfera", c.f.cor, o(), { tam: .4, giro: 300, vida: 60 }); c.imune(40);
    repete(16, 1, (i) => { s.vai(o()).tam(.6 + i * .13); if (i % 3 === 0) part(c.dim, "sumir", o(), c.f.a1, { n: 14, r: P.r * .5, v: 9 }); }, () => {
      if (!vivo(c.e)) return s.fim();
      const l = o(); som(c.dim, "explosao", l, 2.4, .9); som(c.dim, "grito1", l, 1.2, c.f.grito); treme(c.dim, l, P.r * 4, .4 + P.r * .06, 1); s.tam(P.r * 1.1); depois(7, () => s.fim(5));
      for (const k of [0, 3, 6]) depois(k + 1, () => { const a = fx(c.dim, "anel", c.f.cor, V.add(l, { x: 0, y: k * .4 - .6, z: 0 }), { tam: .5, vida: 12, giro: 200 }); depois(1, () => a.tam(P.r * (1.2 - k * .08))); });
      fx(c.dim, "clarao", c.f.cor, l, { tam: P.r * .5, giro: 260, vida: 10 }); part(c.dim, "fagulha", l, c.f.a1, { n: 50, r: 1, v: P.r * 1.6 }); part(c.dim, "fumaca", c.e.location, [.6, .55, .5], { n: 18, r: 2, v: P.r });
      fereArea(c.e, l, P.r, P.d * c.m, 1.8, 60);
      if (P.crat && quebraTerreno(c.e)) { foto(c.dim, V.add(l, { x: -P.crat - 1, y: -P.crat - 1, z: -P.crat - 1 }), V.add(l, { x: P.crat + 1, y: P.crat + 1, z: P.crat + 1 })); apagaEsfera(c.dim, l, P.crat); tenta(() => c.e.addEffect("slow_falling", 80, { showParticles: false })); }
    });
  },
  pulso(c, P) { repete(P.n, 9, () => { if (!vivo(c.e)) return false; const l = c.e.location; som(c.dim, "pulso", l, 1.6); som(c.dim, "impacto", l, .6, .7); const a = fx(c.dim, "anel", c.f.cor, V.add(l, { x: 0, y: .7, z: 0 }), { tam: .4, vida: 9, giro: 120 }); depois(1, () => a.tam(P.r * .95)); part(c.dim, "onda", V.add(l, { x: 0, y: .15, z: 0 }), c.f.a1, { r: P.r }); fereArea(c.e, l, P.r, P.d * c.m, 1); }); },
  cratera(c, P) {
    tenta(() => c.e.applyKnockback({ x: 0, z: 0 }, 1.25)); som(c.dim, "vento", c.e.location, 1, 1.5); c.imune(80); let n = 0;
    depois(12, () => { tenta(() => c.e.applyKnockback({ x: dir(c).x * 1.1, z: dir(c).z * 1.1 }, -2.4)); anima(c.e, "chao"); });
    repete(60, 1, () => { if (!vivo(c.e)) return false; n++; if (n > 14 && (c.e.isOnGround || c.e.isInWater)) return false; }, () => { if (!vivo(c.e)) return; const l = c.e.location; estouro(c.dim, l, c.f, P.r, true); explode(c.e, V.add(l, { x: 0, y: -.5, z: 0 }), Math.min(6, P.r * .6)); fereArea(c.e, l, P.r, P.d * 1.5 * c.m, 1.3); part(c.dim, "fumaca", l, [.6, .52, .45], { n: 24, r: 1.4, v: P.r }); });
  },
  chuva(c, P) {
    const m = mira(c, 44), o = chao(c.dim, m.loc); som(c.dim, "sino", c.e.location, .7, 1.3); part(c.dim, "onda", V.add(o, { x: 0, y: .2, z: 0 }), c.f.a1, { r: P.r }); const aro = fx(c.dim, "anel", c.f.cor, V.add(o, { x: 0, y: 11, z: 0 }), { tam: P.r * .8, giro: 200, vida: 30 + P.n * 2 });
    const l = alvos(c.e, o, P.r, 12), nome = c.g.id === "c_penas" ? "pena" : "lanca";
    repete(P.n, 2, (i) => { const t = l[i % Math.max(1, l.length)], a = rnd(0, 6.3), q = rnd(0, P.r), f = t && i % 2 === 0 && vivo(t) ? t.location : { x: o.x + Math.cos(a) * q, y: o.y, z: o.z + Math.sin(a) * q }; atira(c, { nome, loc: { x: f.x + rnd(-1, 1), y: o.y + 11, z: f.z + rnd(-1, 1) }, dir: { x: 0, y: -1, z: .02 }, dano: P.d * c.m, tam: nome === "pena" ? 1.6 : .85, giro: 0, vel: 1.5, r: 1.3, alc: 18, ao: (h) => { part(c.dim, "fagulha", h, c.f.a1, { n: 10, r: .2, v: 5 }); fereArea(c.e, h, 2, P.d * .5 * c.m, .3); if (i % 3 === 0) som(c.dim, "impacto", h, .6, 1.4); } }); }, () => aro.fim(5));
  },
  meteoro(c, P) {
    const m = mira(c, 60), o = chao(c.dim, m.loc); som(c.dim, "trovao", c.e.location, 1.2, .6); treme(c.dim, o, 60, .3, 1.5);
    repete(P.n, 7, (i) => { const a = rnd(0, 6.3), q = P.n > 1 ? rnd(0, 5 + P.n) : 0, f = { x: o.x + Math.cos(a) * q, y: o.y, z: o.z + Math.sin(a) * q }, s = { x: f.x + 12, y: Math.min(f.y + 32, c.dim.heightRange.max - 2), z: f.z + rnd(-6, 6) }; if (i % 3 === 0) som(c.dim, "vento", f, 1.4, .8); atira(c, { nome: "meteoro", loc: s, dir: V.sub(f, s), dano: P.d * c.m, tam: P.s, giro: 260, vel: 1.7, r: 1.4 + P.s, alc: 60, ao: (l) => { estouro(c.dim, l, c.f, P.r * 1.3, true); fereArea(c.e, l, P.r * 1.6, P.d * c.m, 1.4); explode(c.e, l, P.r); } }); });
  },
  mao(c, P) {
    const m = mira(c, 40), o = m.e ? m.e.location : chao(c.dim, m.loc), h = 9, v = fx(c.dim, "mao", c.f.cor, V.add(o, { x: 0, y: h, z: 0 }), { tam: .2, vida: 60, dir: { ...dir(c), y: 0 } }); v.tam(P.r * .55); som(c.dim, "carga", o, 1, 1.4);
    depois(13, () => repete(6, 1, (i) => { v.vai(V.add(o, { x: 0, y: h - (i + 1) * (h / 6), z: 0 })); }, () => { som(c.dim, "explosao", o, 1.8, .8); treme(c.dim, o, 40, 1, .6); fereArea(c.e, o, P.r, P.d * c.m, .4); explode(c.e, o, Math.min(6, P.r * .6)); part(c.dim, "fumaca", o, [.6, .55, .5], { n: 26, r: P.r * .5, v: P.r }); part(c.dim, "onda", V.add(o, { x: 0, y: .2, z: 0 }), c.f.a1, { r: P.r * 1.5 }); depois(8, () => v.fim(6)); }));
  },
  vortice(c, P) {
    const m = mira(c, 30), o = V.add(m.loc, { x: 0, y: 1.6, z: 0 }), v = fx(c.dim, "vortice", c.f.cor, o, { tam: .1, giro: 420, vida: P.t + 30 }); som(c.dim, "apagar", o, 1.6, .7);
    repete(Math.floor(P.t / 2), 2, (i) => {
      if (!vivo(c.e)) return false; v.tam(Math.min(P.r * .2, .3 + i * .12)); if (i % 4 === 0) part(c.dim, "sumir", o, c.f.a1, { n: 12, r: P.r * .6, v: 9 }); if (i % 14 === 0) som(c.dim, "vento", o, 1.2, .6);
      for (const e of alvos(c.e, o, P.r, 30)) { const d = V.sub(o, centro(e)), L = V.len(d) || 1, k = .35 + .5 * (1 - L / P.r); tenta(() => e.applyKnockback({ x: d.x / L * k, z: d.z / L * k }, Math.max(-.3, Math.min(.4, d.y * .16)))); if (i % 6 === 0 && L < P.r * .5) fere(c.e, e, P.d * c.m); }
    }, () => { v.tam(.1); depois(4, () => { v.fim(); estouro(c.dim, o, c.f, P.fim ? P.r * .7 : 3, true); fereArea(c.e, o, P.fim ? P.r * .8 : 5, (P.fim ?? P.d * 2) * c.m, 1.6); if (P.fim) explode(c.e, o, 7); }); });
  },
  espinhos(c, P) {
    const y = V.ang(dir(c)).yaw, b = c.e.location; som(c.dim, "impacto", b, 1, .7);
    repete(P.n, 2, (i) => { const a = y + Math.sin(i * 1.3) * (P.n > 12 ? 24 : 11), l = chao(c.dim, V.add(b, V.deAng(a), 1.8 + i * 1.25), 4, 8), v = fx(c.dim, "espinho", c.f.cor, V.add(l, { x: 0, y: -1.6, z: 0 }), { tam: .2, vida: 34 }); depois(1, () => v.vai(l).tam(rnd(.95, 1.45))); part(c.dim, "fumaca", l, [.55, .5, .45], { n: 4, r: .5, v: 1.5 }); if (i % 2 === 0) som(c.dim, "gelo", l, .7, rnd(.6, .9)); for (const e of alvos(c.e, l, 2.3, 8)) fere(c.e, e, P.d * c.m, { x: 0, y: .75, z: 0 }); });
  },
  dreno(c, P) { const l = alvos(c.e, c.e.location, P.r, 8); if (!l.length) return c.avisa?.("§7Ninguém por perto para drenar."); som(c.dim, "apagar", c.e.location, 1, 1.4); l.forEach((e, i) => depois(1 + i * 2, () => { if (!vivo(e) || !vivo(c.e)) return; const a = centro(e), b = centro(c.e); fx(c.dim, "feixe", c.f.cor, a, { tam: .35, comp: V.dist(a, b) / .35, dir: V.sub(b, a), vida: 10 }); fere(c.e, e, P.d * c.m); part(c.dim, "sumir", b, c.f.a1, { n: 8, r: 1.4, v: 3 }); cura(c.e, P.d * .5); })); },
  domo(c, P) {
    const l = c.e.location, v = fx(c.dim, "domo", c.f.cor, l, { tam: .3, giro: 14, vida: P.t }); depois(1, () => v.tam(P.r)); som(c.dim, P.cura ? "sino" : "gelo", l, 1.3, .8);
    repete(Math.floor(P.t / 5), 5, (i) => {
      for (const p of c.dim.getPlayers({ location: l, maxDistance: P.r + 1 })) { tenta(() => p.addEffect("resistance", 12, { amplifier: P.cura ? 3 : 4, showParticles: false })); if (P.cura && i % 4 === 0) { cura(p, 4); part(c.dim, "brilho", centro(p), c.f.a1, { n: 6, r: .8, v: 1 }); } }
      for (const e of alvos(c.e, l, P.r + 1.4, 30)) { const d = V.norm(V.sub(e.location, l)); tenta(() => e.applyKnockback({ x: d.x * 1.3, z: d.z * 1.3 }, .28)); }
      for (const e of tenta(() => c.dim.getEntities({ location: l, maxDistance: P.r + 3 }), [])) if (e.getComponent("minecraft:projectile") && !e.typeId.startsWith(NS)) { part(c.dim, "fagulha", e.location, c.f.a1, { n: 8, r: .2, v: 3 }); e.remove(); }
    });
  },
  orbita(c, P) {
    const n = Math.min(P.n, 14), l = Array.from({ length: n }, () => fx(c.dim, "esfera", c.f.cor, centro(c.e), { tam: .42, giro: 260, vida: P.t + 6 })); som(c.dim, "sino", c.e.location, .8, 1.5);
    repete(Math.floor(P.t / 2), 2, (i) => { if (!vivo(c.e)) return false; const o = centro(c.e); l.forEach((v, k) => { const a = i * .26 + k * 2 * Math.PI / n, q = 2.4 + (k % 2) * .9; v.vai({ x: o.x + Math.cos(a) * q, y: o.y + Math.sin(a * 2 + k) * .7, z: o.z + Math.sin(a) * q }); }); if (i % 5 === 0) for (const e of alvos(c.e, o, 4.3, 16)) { fere(c.e, e, P.d * c.m, undefined); part(c.dim, "fagulha", centro(e), c.f.a1, { n: 6, r: .3, v: 4 }); som(c.dim, "impacto", e.location, .5, 1.5); } }, () => l.forEach((v) => v.fim(3)));
  },
  prisao(c, P) {
    const m = mira(c, 32), l = alvos(c.e, m.loc, P.r, 9); if (!l.length) return c.avisa?.("§7Nenhum alvo na área."); som(c.dim, "gelo", m.loc, 1.5, .8);
    for (const e of l) { const o = { ...e.location }, h = tenta(() => e.getHeadLocation().y - o.y, 1.6); const v = fx(c.dim, "prisao", c.f.cor, o, { tam: .1, vida: P.t }); depois(1, () => v.tam(Math.max(1.05, h * .75))); repete(Math.floor(P.t / 4), 4, (i) => { if (!vivo(e)) return false; tenta(() => e.addEffect("slowness", 10, { amplifier: 250, showParticles: false })); tenta(() => e.addEffect("weakness", 10, { amplifier: 250, showParticles: false })); if (V.dist(e.location, o) > .6) tenta(() => e.teleport(o)); if (i % 5 === 0) fere(c.e, e, P.d / 4 * c.m); }, () => { v.fim(2); if (vivo(e) && vivo(c.e)) { fere(c.e, e, P.d * c.m); part(c.dim, "fagulha", centro(e), c.f.a1, { n: 20, r: .8, v: 6 }); som(c.dim, "gelo", o, 1, 1.4); } }); }
  },
  onda(c, P) { const y = V.ang(dir(c)).yaw, d = V.deAng(y); som(c.dim, "vento", c.e.location, 1.5, .7); som(c.dim, "impacto", c.e.location); for (const k of [-1, 0, 1]) { let l = V.add(c.e.location, { x: d.z * k * 2.6, y: .9, z: -d.x * k * 2.6 }); const v = fx(c.dim, "corte", c.f.cor, l, { tam: 2.2, dir: d, vida: 60 }), tido = new Set(); repete(Math.floor(P.c / 1.1), 1, (i) => { if (!vivo(c.e)) return false; const g = chao(c.dim, V.add(l, d, 1.1), 3, 5); l = { ...g, y: g.y + .9 }; v.vai(l).tam(2 + i * .06); if (i % 3 === 0) part(c.dim, "subida", g, c.f.a1, { n: 9, r: 1.6, v: 5 }); for (const e of alvos(c.e, l, 3, 12)) if (!tido.has(e.id)) { tido.add(e.id); fere(c.e, e, P.d * c.m, { x: d.x * 1.8, y: .7, z: d.z * 1.8 }); } }, () => v.fim(4)); } },
  tempestade(c, P) { const m = mira(c, 44), o = m.loc; som(c.dim, "trovao", o, 1.6); repete(P.n, 5, (i) => { if (!vivo(c.e)) return false; const l = alvos(c.e, o, P.r, 20), t = l[i % Math.max(1, l.length)], a = rnd(0, 6.3), q = rnd(1, P.r), b = t ? t.location : chao(c.dim, { x: o.x + Math.cos(a) * q, y: o.y, z: o.z + Math.sin(a) * q }); fx(c.dim, "raio", c.f.cor, b, { tam: 1.5, yaw: 0, vida: 5, some: 0 }); fx(c.dim, "clarao", c.f.cor, V.add(b, { x: 0, y: .5, z: 0 }), { tam: 1.5, vida: 5, giro: 600 }); som(c.dim, "trovao", b, 1.1, rnd(.9, 1.4)); treme(c.dim, b, 18, .35, .2); part(c.dim, "fagulha", b, c.f.a1, { n: 20, r: .4, v: 8 }); fereArea(c.e, b, 3.2, P.d * c.m, .5); }); },
  corrente(c, P) { let o = mao(c); const m = mira(c, 32); if (!m.e) return c.avisa?.("§7Mire em alguém."); const tido = new Set(); let t = m.e; repete(P.n, 2, (i) => { if (!t || !vivo(t) || !vivo(c.e)) return false; const q = centro(t); fx(c.dim, "feixe", c.f.cor, o, { tam: .3, comp: V.dist(o, q) / .3, dir: V.sub(q, o), vida: 9 }); fx(c.dim, "clarao", c.f.cor, q, { tam: .9, vida: 5, giro: 500 }); som(c.dim, "trovao", q, .7, 1.6 + i * .03); fere(c.e, t, P.d * c.m); tido.add(t.id); o = q; t = alvos(c.e, q, 12, 16).find((e) => !tido.has(e.id)); }); },
  clones(c, P) {
    const tipo = P.tipo ?? "clone", eu = c.e.location; som(c.dim, "passo", eu, 1.2, .7);
    for (const v of tenta(() => c.dim.getEntities({ type: NS + tipo, location: eu, maxDistance: 64 }), [])) if (v.getDynamicProperty(NS + "dono") === c.e.id) tenta(() => v.remove());
    for (let i = 0; i < P.n; i++) { const a = i * 2 * Math.PI / P.n, l = chao(c.dim, { x: eu.x + Math.cos(a) * 2.5, y: eu.y, z: eu.z + Math.sin(a) * 2.5 }, 2, 5); const v = tenta(() => c.dim.spawnEntity(NS + tipo, l)); if (!v) continue; v.setDynamicProperty(NS + "dono", c.e.id); if (tipo === "clone") tenta(() => v.setProperty(NS + "cor", c.f.cor)); if (c.e.typeId === "minecraft:player") tenta(() => v.getComponent("minecraft:tameable")?.tame(c.e)); tenta(() => v.addEffect("strength", P.t, { amplifier: Math.floor(c.f.cor / 3), showParticles: false })); v.nameTag = tipo === "clone" ? "§7Eco de " + (c.e.name ?? "") : ""; fx(c.dim, "pilar", c.f.cor, l, { tam: 1.4, giro: 200, vida: 8 }); depois(P.t, () => { if (vivo(v)) { part(v.dimension, "sumir", centro(v), c.f.a1, { n: 24, r: .8, v: 2 }); v.remove(); } }); }
  },
  passo(c, P) {
    const o = olho(c), d = dir(c), b = tenta(() => c.dim.getBlockFromRay(o, d, { maxDistance: P.c, includeLiquidBlocks: false, includePassableBlocks: false })); let k = b ? V.dist(o, V.add(b.block.location, b.faceLocation)) - .8 : P.c, l;
    for (; k > 0; k -= .5) { const q = V.add(o, d, k), z = { ...q, y: q.y - (b && b.face === "Up" ? 0 : 1.2) }; if (!solido(c.dim, z) && !solido(c.dim, { ...z, y: z.y + 1 })) { l = z; break; } }
    if (!l) return; const a = c.e.location; part(c.dim, "sumir", centro(c.e), c.f.a1, { n: 26, r: .9, v: 3 }); som(c.dim, "passo", a, 1); fx(c.dim, "pilar", c.f.cor, a, { tam: 1, vida: 5, giro: 400 }); c.imune(20); c.e.teleport(l); som(c.dim, "passo", l, 1, 1.3); part(c.dim, "fagulha", V.add(l, { x: 0, y: 1, z: 0 }), c.f.a1, { n: 22, r: .6, v: 4 }); fx(c.dim, "pilar", c.f.cor, l, { tam: 1, vida: 5, giro: 400 });
  },
  concentrar(c) { const s = c.s; if (!s) return; if (s.conc) { s.conc = false; return; } s.conc = true; som(c.dim, "kiai", c.e.location, 1, c.f.grito); som(c.dim, "carga", c.e.location, 1); anima(c.e, "carregar"); const a = c.e.location; repete(90, 2, (i) => { if (!vivo(c.e) || !s.conc || V.dist(a, c.e.location) > 1.5) return false; s.ki = Math.min(c.kiMax, s.ki + c.kiMax * .025); if (i % 2 === 0) part(c.dim, "subida", c.e.location, c.f.a1, { n: 9, r: 1.3, v: 6 }); if (i % 8 === 0) { part(c.dim, "onda", V.add(c.e.location, { x: 0, y: .1, z: 0 }), c.f.a1, { r: 4 }); treme(c.dim, a, 8, .1, .3); } if (i % 45 === 44) som(c.dim, "carga", a, 1); if (s.ki >= c.kiMax) return false; }, () => { s.conc = false; anima(c.e, "parado"); som(c.dim, "estilhaco", a, .8, 1.4); }); },
  sentir(c, P) { const l = alvos(c.e, c.e.location, P.r, 14); som(c.dim, "sino", c.e.location, .8, 1.2); part(c.dim, "onda", V.add(c.e.location, { x: 0, y: .3, z: 0 }), c.f.a1, { r: 16 }); for (const e of l) fx(c.dim, "pilar", c.f.cor, e.location, { tam: .8, vida: 100, giro: 90 }); const q = l[0]; c.avisa?.(q ? `§b${l.length} presença(s). §7A mais próxima: §f${Math.round(V.dist(q.location, c.e.location))} m` : "§7Silêncio total em volta."); },
  restaurar(c) { const l = restaura(c.dim, c.e.location); if (!l) return c.avisa?.("§7Nada destruído por perto para desfazer."); som(c.dim, "tempo", l, 2); som(c.dim, "sino", l, 1.4, .8); part(c.dim, "sumir", l, c.f.a1, { n: 70, r: 9, v: 8 }); const a = fx(c.dim, "anel", c.f.cor, l, { tam: 12, vida: 24, giro: -500 }); depois(2, () => a.tam(1)); for (let i = 0; i < 8; i++) fx(c.dim, "laje", c.f.cor, V.add(l, { x: rnd(-6, 6), y: rnd(-1, 6), z: rnd(-6, 6) }), { tam: rnd(.5, 1), giro: -300, vida: 16 }); },
  parar(c, P) {
    const o = c.e.location, l = alvos(c.e, o, P.r, 40).map((e) => ({ e, l: { ...e.location } })), pr = tenta(() => c.dim.getEntities({ location: o, maxDistance: P.r }), []).filter((e) => !e.typeId.startsWith(NS) && e.getComponent("minecraft:projectile")).map((e) => ({ e, l: { ...e.location } }));
    som(c.dim, "tempo", o, 2, .8); const d = fx(c.dim, "domo", c.f.cor, V.add(o, { x: 0, y: -1, z: 0 }), { tam: 1, giro: 4, vida: 24 }); depois(1, () => d.tam(P.r)); for (const p of c.dim.getPlayers({ location: o, maxDistance: P.r })) tenta(() => p.camera.fade({ fadeColor: { red: c.f.a1[0], green: c.f.a1[1], blue: c.f.a1[2] }, fadeTime: { fadeInTime: .1, holdTime: .05, fadeOutTime: .5 } }));
    repete(Math.floor(P.t / 2), 2, (i) => { for (const q of [...l, ...pr]) if (vivo(q.e)) { tenta(() => q.e.teleport(q.l)); tenta(() => q.e.clearVelocity()); if (i % 10 === 0) { tenta(() => q.e.addEffect("slowness", 24, { amplifier: 250, showParticles: false })); tenta(() => q.e.addEffect("weakness", 24, { amplifier: 250, showParticles: false })); part(c.dim, "brilho", centro(q.e), c.f.a1, { n: 3, r: .7, v: .2 }); } } if (i % 20 === 0) som(c.dim, "ui", o, .5, .5); }, () => som(c.dim, "passo", o, 1.4, .6));
  },
  // ----- Soberano do Vazio
  v_apagar(c) { const m = mira(c, 72); if (!m.e) return c.avisa?.("§7Olhe para quem deve sumir."); apagaSer(c, m.e); },
  v_esfera(c, P) { const m = mira(c, 72); somePedaco(c, m.loc, P.r); },
  v_linha(c, P) { const o = olho(c), d = dir(c), L = Math.min(P.c, 56), f = V.add(o, d, L); foto(c.dim, V.add(V.mix(o, f, 0), { x: d.x > 0 ? -3 : 3, y: -4, z: d.z > 0 ? -3 : 3 }), V.add(f, { x: d.x > 0 ? 3 : -3, y: 4, z: d.z > 0 ? 3 : -3 })); som(c.dim, "apagar", o, 2, .8); const v = fx(c.dim, "corte", c.f.cor, o, { tam: 3.4, dir: d, vida: 60 }); repete(Math.floor(L / 3), 1, (i) => { const l = V.add(o, d, 4 + i * 3); v.vai(l); if (quebraTerreno(c.e)) apagaEsfera(c.dim, l, 3); part(c.dim, "sumir", l, c.f.a1, { n: 14, r: 3, v: 3 }); for (const e of alvos(c.e, l, 4, 12)) apagaSer(c, e, true); }, () => v.fim(3)); },
  v_todos(c, P) { const l = alvos(c.e, c.e.location, P.r, 60).filter((e) => e.matches({ families: ["monster"] })); som(c.dim, "sino", c.e.location, 1.5, .5); if (!l.length) return c.avisa?.("§7Não há hostis por perto."); repete(l.length, 2, (i) => { apagaSer(c, l[i], i % 3 !== 0); }); c.avisa?.(`§f${l.length} §7deixaram de existir.`); },
  v_metade(c, P) { const l = alvos(c.e, c.e.location, P.r, 80).filter((e) => e.typeId !== "minecraft:player" && !tenta(() => e.nameTag, "")).sort(() => Math.random() - .5); som(c.dim, "impacto", c.e.location, 1.5, 1.8); const k = Math.ceil(l.length / 2); depois(16, () => k && repete(k, 1, (i) => { apagaSer(c, l[i], i % 4 !== 0); })); c.avisa?.(`§7De §f${l.length}§7, ficam §f${l.length - k}§7.`); },
  v_banir(c) { const m = mira(c, 64); if (!m.e) return c.avisa?.("§7Olhe para quem deve ir embora."); const l = m.e.location; fx(c.dim, "vortice", c.f.cor, V.add(l, { x: 0, y: 1, z: 0 }), { tam: 1.4, giro: 600, vida: 16 }); som(c.dim, "apagar", l, 1.3, 1.3); part(c.dim, "sumir", l, c.f.a1, { n: 30, r: 1, v: 3 }); depois(10, () => vivo(m.e) && m.e.teleport({ x: l.x, y: c.dim.heightRange.max - 6, z: l.z })); },
  v_leveza(c, P) { const l = alvos(c.e, c.e.location, P.r, 40); som(c.dim, "vento", c.e.location, 1.5, .6); for (const e of l) { tenta(() => e.addEffect("levitation", 60, { amplifier: 5, showParticles: false })); fx(c.dim, "anel", c.f.cor, e.location, { tam: .9, vida: 60, giro: 200 }); } depois(64, () => { for (const e of l) if (vivo(e)) { fere(c.e, e, 24, undefined); tenta(() => e.applyKnockback({ x: 0, z: 0 }, -3)); } som(c.dim, "impacto", c.e.location, 1.6, .6); }); },
  v_selo(c) { if (!c.s) return; c.s.selo = system.currentTick + 240; som(c.dim, "sino", c.e.location, 1.2, .7); fx(c.dim, "prisao", c.f.cor, c.e.location, { tam: 1.3, vida: 20 }); c.avisa?.("§f12 segundos em que nada pode tocar você."); },
  v_decreto(c) { decreto(c); },
  v_fim(c, P) {
    const o = V.add(c.e.location, { x: 0, y: 1, z: 0 }); c.imune(200); som(c.dim, "carga", o, 2, .6); const v = fx(c.dim, "vortice", c.f.cor, V.add(o, { x: 0, y: 5, z: 0 }), { tam: .2, giro: 500, vida: 120 }); 
    repete(40, 1, (i) => { v.tam(i * .1); if (i % 5 === 0) { part(c.dim, "sumir", o, c.f.a1, { n: 26, r: P.r * .7, v: 12 }); treme(c.dim, o, 80, .2 + i * .01, .4); } }, () => { if (!vivo(c.e)) return v.fim(); som(c.dim, "apagar", o, 3, .5); som(c.dim, "explosao", o, 2, .5); const b = fx(c.dim, "esfera", c.f.cor, o, { tam: 1, giro: 60, vida: 46 }); depois(1, () => b.tam(P.r * 1.2)); for (const p of c.dim.getPlayers({ location: o, maxDistance: 80 })) tenta(() => p.camera.fade({ fadeColor: { red: .85, green: 1, blue: .96 }, fadeTime: { fadeInTime: .3, holdTime: .2, fadeOutTime: 1.2 } })); if (quebraTerreno(c.e)) { foto(c.dim, V.add(o, { x: -P.r, y: -P.r, z: -P.r }), V.add(o, { x: P.r, y: P.r, z: P.r })); apagaEsfera(c.dim, o, P.r); } for (const e of alvos(c.e, o, P.r + 2, 80)) apagaSer(c, e, true); tenta(() => c.e.addEffect("slow_falling", 200, { showParticles: false })); v.fim(8); });
  },
  // ----- Zelador Celeste
  c_rebobinar(c) { const h = c.s?.hist ?? []; if (h.length < 3) return; som(c.dim, "tempo", c.e.location, 1.6, 1.2); const l = h.slice().reverse(); c.imune(50); repete(l.length, 1, (i) => { const q = l[i]; if (q.dim !== c.e.dimension.id) return false; c.e.teleport(q.l); part(c.dim, "brilho", V.add(q.l, { x: 0, y: 1, z: 0 }), c.f.a1, { n: 5, r: .5, v: .3 }); const s = c.e.getComponent("minecraft:health"); if (s && q.hp > s.currentValue) s.setCurrentValue(Math.min(s.effectiveMax, q.hp)); }, () => { c.s.hist = []; estouro(c.dim, centro(c.e), c.f, 2); }); },
  c_curar(c, P) { som(c.dim, "cura", c.e.location, 1.5); part(c.dim, "onda", V.add(c.e.location, { x: 0, y: .2, z: 0 }), c.f.a1, { r: P.r }); const l = [...c.dim.getPlayers({ location: c.e.location, maxDistance: P.r }), ...tenta(() => c.dim.getEntities({ location: c.e.location, maxDistance: P.r, excludeFamilies: ["monster", "inanimate"], excludeTypes: ["minecraft:player", "minecraft:item"] }), [])]; for (const e of l.slice(0, 40)) { cura(e, 60); part(c.dim, "brilho", centro(e), c.f.a1, { n: 10, r: .8, v: 1 }); } },
  c_purificar(c, P) { som(c.dim, "sino", c.e.location, 1.2, 1.3); for (const p of c.dim.getPlayers({ location: c.e.location, maxDistance: P.r })) { for (const x of ["poison", "wither", "weakness", "slowness", "blindness", "darkness", "nausea", "hunger", "mining_fatigue", "levitation", "fatal_poison", "infested", "oozing", "weaving", "wind_charged"]) tenta(() => p.removeEffect(x)); tenta(() => p.extinguishFire(true)); fx(c.dim, "anel", c.f.cor, p.location, { tam: 1.2, vida: 16, giro: 300 }); part(c.dim, "subida", p.location, c.f.a1, { n: 16, r: 1, v: 4 }); } for (const e of alvos(c.e, c.e.location, P.r, 30)) if (e.matches({ families: ["undead"] })) fere(c.e, e, 40 * c.m); },
  c_treino(c, P) { som(c.dim, "sino", c.e.location, 1.3); for (const p of c.dim.getPlayers({ location: c.e.location, maxDistance: P.r })) { for (const x of ["strength", "speed", "haste", "resistance"]) tenta(() => p.addEffect(x, 2400, { amplifier: 1, showParticles: false })); tenta(() => p.addLevels(2)); fx(c.dim, "pilar", c.f.cor, p.location, { tam: 1.4, vida: 24, giro: 200 }); tenta(() => p.sendMessage("§eTreino Celeste: §72 min de força, velocidade, pressa e resistência, e +2 níveis.")); } },
  c_segunda(c) { if (!c.s) return; c.s.segunda = true; som(c.dim, "sino", c.e.location, 1.3, .8); fx(c.dim, "anel", c.f.cor, V.add(c.e.location, { x: 0, y: 1, z: 0 }), { tam: 1.6, vida: 30, giro: 300 }); c.avisa?.("§eO próximo golpe fatal não vai valer."); },
  c_colheita(c, P) { const o = c.e.location; som(c.dim, "cura", o, 1.2, 1.3); let n = 0; for (let x = -P.r; x <= P.r; x++) for (let z = -P.r; z <= P.r; z++) for (let y = -2; y <= 2; y++) tenta(() => { const b = c.dim.getBlock({ x: o.x + x, y: o.y + y, z: o.z + z }); if (!b || b.isAir) return; const g = b.permutation.getState("growth"); if (g !== undefined && g < 7) { b.setPermutation(b.permutation.withState("growth", 7)); n++; if (n % 4 === 0) part(c.dim, "brilho", b.center(), c.f.a1, { n: 3, r: .5, v: .5 }); } else if (b.typeId === "minecraft:dirt" && b.above()?.isAir) b.setType("minecraft:grass_block"); }); c.avisa?.(`§a${n} plantas amadureceram.`); },
  c_viagem(c) { viagem(c); },
};
export function cura(e, n) { tenta(() => { const h = e.getComponent("minecraft:health"); if (h && h.currentValue > 0) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + n)); }); }
function apagaSer(c, e, quieto) {
  if (!vivo(e)) return; const l = centro(e); if (!quieto) som(c.dim, "apagar", l, 1.4, rnd(1, 1.3)); part(c.dim, "sumir", l, c.f.a1, { n: 36, r: .9, v: 1.6 }); part(c.dim, "brilho", l, c.f.a1, { n: 10, r: .7, v: .6 });
  tenta(() => e.addEffect("slowness", 20, { amplifier: 250, showParticles: false }));
  depois(e.typeId === "minecraft:player" ? 1 : 6, () => { if (!vivo(e)) return; if (e.typeId === "minecraft:player") fere(c.e, e, 9999); else { if (e.matches({ families: ["nja_rival"] })) aoApagarRival.f?.(e, c.e); e.remove(); } });
}
export const aoApagarRival = { f: undefined };
function somePedaco(c, l, r) { som(c.dim, "apagar", l, 2, .8); const v = fx(c.dim, "esfera", c.f.cor, l, { tam: .3, giro: 80, vida: 22 }); depois(1, () => v.tam(r * 1.1)); part(c.dim, "sumir", l, c.f.a1, { n: 60, r, v: 5 }); if (quebraTerreno(c.e)) { const q = { x: r + 1, y: r + 1, z: r + 1 }; foto(c.dim, V.add(l, q, -1), V.add(l, q)); apagaEsfera(c.dim, l, r); } for (const e of alvos(c.e, l, r + .5, 40)) apagaSer(c, e, true); }
async function decreto(c) {
  const f = new ActionFormData().title("Decreto do Céu").body("O céu obedece. O que vai ser?"); const o = [["Amanhecer", () => world.setTimeOfDay(0)], ["Meio-dia", () => world.setTimeOfDay(6000)], ["Noite", () => world.setTimeOfDay(13500)], ["Meia-noite", () => world.setTimeOfDay(18000)], ["Céu limpo", () => c.dim.setWeather("Clear", 12000)], ["Chuva", () => c.dim.setWeather("Rain", 12000)], ["Tempestade", () => c.dim.setWeather("Thunder", 12000)]];
  for (const [n] of o) f.button(n); const r = await f.show(c.e); if (r.canceled) return; tenta(o[r.selection][1]); som(c.dim, "trovao", c.e.location, 1, .6);
}
async function viagem(c) {
  const p = c.e, m = JSON.parse(p.getDynamicProperty(NS + "marcas") ?? "[]"), f = new ActionFormData().title("Viagem Astral").body("Para onde?"), o = []; const vai = (d, l) => { som(p.dimension, "passo", p.location, 1.4, .6); part(p.dimension, "sumir", centro(p), c.f.a1, { n: 40, r: 1, v: 3 }); p.camera.fade({ fadeColor: { red: 1, green: .95, blue: .9 }, fadeTime: { fadeInTime: .2, holdTime: .4, fadeOutTime: .6 } }); depois(6, () => { p.teleport(l, { dimension: d }); som(d, "sino", l, 1); }); };
  const op = (n, fn) => { f.button(n); o.push(fn); }; const ow = world.getDimension("overworld");
  op("§2Marcar este lugar", () => { m.unshift({ n: `Marca ${m.length + 1}`, d: p.dimension.id, l: V.add(p.location, { x: 0, y: .1, z: 0 }) }); p.setDynamicProperty(NS + "marcas", JSON.stringify(m.slice(0, 6))); c.avisa?.("§aLugar marcado."); });
  const s = p.getSpawnPoint(); if (s) op("Minha cama", () => vai(s.dimension, { x: s.x + .5, y: s.y + 1, z: s.z + .5 }));
  op("Início do mundo", () => { const w = world.getDefaultSpawnLocation(); let y = w.y; if (y > 320 || y < -64) y = tenta(() => ow.getTopmostBlock({ x: w.x, z: w.z })?.y + 1, 120) ?? 120; p.addEffect("slow_falling", 400, { showParticles: false }); vai(ow, { x: w.x + .5, y, z: w.z + .5 }); });
  const mt = tenta(() => JSON.parse(p.getDynamicProperty(NS + "morte") ?? "null")); if (mt) op("Onde caí", () => vai(world.getDimension(mt.d), mt.l)); for (const q of m) op(`${q.n}\n§8${Math.round(q.l.x)}, ${Math.round(q.l.y)}, ${Math.round(q.l.z)}`, () => vai(world.getDimension(q.d), q.l));
  const r = await f.show(p); if (!r.canceled) tenta(o[r.selection]);
}
/** executa um golpe; c = {e, dim, f(forma), g(golpe), m(multiplicador), s?, kiMax?, avisa?, alvo?, dirFixa?} */
export function golpeia(c) { c.dim = c.e.dimension; c.imune = (t) => imunes.set(c.e.id, system.currentTick + t); if (c.e.typeId === "minecraft:player") anima(c.e, ANIM[c.g.arq] ?? "graca"); G[c.g.arq]?.(c, c.g.p); }
export const arquetipos = Object.keys(G);
