import { system } from '@minecraft/server';
import { leve } from './config.js';
import { add, sub, norm, dist, distH, frente, rnd, yawDe, pitchDe, depois, repetir, pisoEm, tente, clamp, solido } from './util.js';
import { vfx, apagar, encerrar, mover, part, som, impacto, golpe, tremer, anim } from './efeitos.js';
import { emRaio, ferir, corpo, puxar, empurrar, ehChefe, ehAlvo } from './alvos.js';
import { escavar, cratera } from './terreno.js';
import { est, agora, dizer } from './estado.js';
import { paraAbismo } from './abismo.js';
import { alternarDominio } from './dominio.js';
import { apocalipse } from './apocalipse.js';
import { abrirMuralha } from './muralha.js';
import { disfarcar } from './disfarce.js';

/** multiplicadores por nível de carga (0 a 3) */
const F = [1, 1.35, 1.7, 2.2];

/** Ponto mirado: inimigo na linha de visão, senão bloco, senão o chão à frente. */
function mira(p, alc) {
  const o = p.getHeadLocation(), d = p.getViewDirection(), dim = p.dimension;
  try {
    for (const h of p.getEntitiesFromViewDirection({ maxDistance: alc })) if (ehAlvo(h.entity, p)) return { ...h.entity.location };
  } catch { /* fora do alcance */ }
  let L = alc;
  try {
    const h = p.getBlockFromViewDirection({ maxDistance: alc, includePassableBlocks: false, includeLiquidBlocks: true });
    if (h) { const b = h.block; L = Math.max(1, dist(o, { x: b.x + .5, y: b.y + .5, z: b.z + .5 }) - .8); }
  } catch { /* chunk */ }
  const q = add(o, d, L);
  return { x: q.x, y: pisoEm(dim, q.x, q.y, q.z, 16), z: q.z };
}

// ---------------------------------------------------------------- 1. CORTE DA ATMOSFERA
function corte(p, n) {
  const dim = p.dimension, l = p.location, yaw = p.getRotation().y, f = frente(yaw), k = F[n];
  anim(p, 'corte_ceu'); som(dim, 'corte', l, 1, .7);
  const esc = 2 + n * .5, ceu = add(add(l, f, 16), { x: 0, y: 15 + n * 3, z: 0 });
  part(dim, 'vento', l, { raio: 2 });
  depois(8, () => {
    vfx(dim, 'fenda', ceu, { escala: esc, yaw, dur: 4.6, pitch: -12, roll: 14 });
    som(dim, 'fenda', l, 1); tremer(dim, l, 40, .35, .8); part(dim, 'flash', ceu, { tam: 12 });
    golpe(dim, add(add(l, f, 2.5), { x: 0, y: 1.6, z: 0 }), 3.4);
  });
  // onda vertical que sai da lâmina e atravessa tudo
  depois(13, () => onda(p, l, yaw, { alc: 34 + n * 6, vel: 1.7, larg: 2.4 + n * .5, alt: 6, dano: 22 * k, escala: .95 + n * .2, corte: n >= 1 ? 1 : 0 }));
  // a fenda cospe raios nos inimigos
  repetir(3 + n, 14, i => {
    const alvos = emRaio(dim, add(l, f, 16), 20, p);
    const a = alvos[Math.floor(Math.random() * alvos.length)];
    const q = a ? corpo(a) : add(add(l, f, rnd(8, 26)), { x: rnd(-8, 8), y: 0, z: rnd(-8, 8) });
    if (!a) q.y = pisoEm(dim, q.x, l.y, q.z);
    raio(dim, ceu, q);
    if (a) ferir(a, p, 16 * k, .03);
  });
}
export function raio(dim, de, ate, dur = .45) {
  const d = sub(ate, de);
  vfx(dim, 'raio', de, { yaw: yawDe(d), pitch: pitchDe(d), dist: clamp(dist(de, ate), 1, 200), escala: 1.2, dur });
  impacto(dim, ate, 1.1); part(dim, 'rachadura', { x: ate.x, y: ate.y + .06, z: ate.z }, { tam: 1.6, vida: 2 });
  som(dim, 'raio', ate, .8, rnd(.9, 1.15));
}
/** Onda cortante: segue o relevo, fere uma vez cada inimigo e (opcional) rasga o chão. */
function onda(p, de, yaw, { alc, vel, larg, alt, dano, escala, corte: prof, roll = 90 }) {
  const dim = p.dimension, f = frente(yaw), lado = { x: f.z, y: 0, z: -f.x };
  const seg = alc / vel / 20;
  vfx(dim, 'onda', add(add(de, f, 2), { x: 0, y: roll ? 2.6 * escala : 1.2, z: 0 }), { yaw, roll, dist: alc, dur: seg, escala });
  som(dim, 'corte', de, 1, .8);
  const feitos = new Set(); let y = de.y;
  repetir(Math.ceil(alc / vel), 1, i => {
    const q = add(de, f, 2 + i * vel);
    y = pisoEm(dim, q.x, y, q.z, 8); q.y = Math.abs(y - de.y) > 14 ? de.y : y;
    if (i % 3 === 0) { part(dim, 'rachadura', { x: q.x, y: q.y + .06, z: q.z }, { tam: 1.5, vida: 3 }); part(dim, 'poeira', q, { x: 1, z: 1 }); }
    for (const e of emRaio(dim, { x: q.x, y: q.y + 1, z: q.z }, larg + 1.2, p)) {
      if (feitos.has(e.id) || Math.abs(e.location.y - q.y) > alt) continue;
      feitos.add(e.id); golpe(dim, corpo(e), 2.6); impacto(dim, corpo(e), .9);
      ferir(e, p, dano, .05); empurrar(e, f.x, f.z, .7, .35);
    }
  });
  if (prof > 0) {
    const g = { x: Math.floor(de.x), y: Math.floor(de.y), z: Math.floor(de.z) }, meia = Math.max(.7, prof * .55);
    const fim = add(de, f, alc);
    const alt0 = 4 + prof * 2;
    escavar(dim, { x: Math.floor(Math.min(de.x, fim.x) - 3), y: g.y - prof - 6, z: Math.floor(Math.min(de.z, fim.z) - 3) }, { x: Math.ceil(Math.max(de.x, fim.x) + 3), y: g.y + alt0, z: Math.ceil(Math.max(de.z, fim.z) + 3) }, (x, by, z) => {
      const rx = x + .5 - de.x, rz = z + .5 - de.z, a = rx * f.x + rz * f.z, b = Math.abs(rx * lado.x + rz * lado.z);
      return a > 2.5 && a < alc && by >= g.y - prof && b <= meia * (1 + .35 * Math.sin(a * .7)) + (by >= g.y ? .4 : 0);
    }, { origem: de });
  }
}

// ---------------------------------------------------------------- 2. PORTAL DO ABISMO
function portal(p, n) {
  const dim = p.dimension, c = mira(p, 22), k = F[n];
  anim(p, 'invocar'); som(dim, 'portal', c);
  const q = 1 + n, R = 9 + n * 2, dur = 4 + n * .5;
  const ps = [];
  for (let i = 0; i < q; i++) {
    const a = i / q * Math.PI * 2 + rnd(0, 1), r = q > 1 ? 4.2 : 0;
    const l = { x: c.x + Math.cos(a) * r, y: c.y + 3.2, z: c.z + Math.sin(a) * r };
    const d = q > 1 ? sub(c, l) : sub(p.location, l);
    ps.push(l); vfx(dim, 'portal', l, { yaw: yawDe(d), escala: q > 1 ? .85 : 1.15, dur });
    part(dim, 'flash', l, { tam: 4 });
  }
  part(dim, 'rachadura', { x: c.x, y: c.y + .06, z: c.z }, { tam: 5, vida: dur });
  const levados = new Set();
  repetir(Math.round(dur * 5) - 3, 4, i => {
    if (i < 2) return;
    if (i % 2 === 0) for (const l of ps) part(dim, 'convergir', l, { raio: 4 });
    for (const e of emRaio(dim, c, R, p)) {
      if (levados.has(e.id)) continue;
      const l = ps.reduce((a, b) => (dist(a, e.location) < dist(b, e.location) ? a : b));
      if (dist(l, corpo(e)) < 3 || (distH(l, e.location) < 2 && i > 6)) {
        if (ehChefe(e) || e.typeId === 'minecraft:player') { if (i % 5 === 0) { ferir(e, p, 14 * k, .02); golpe(dim, corpo(e), 2.4); } continue; }
        levados.add(e.id); part(dim, 'flash', corpo(e), { tam: 2 }); som(dim, 'passo', e.location, .8, .7);
        paraAbismo(e, p);
      } else puxar(e, l, 1.1);
    }
  }, () => { for (const l of ps) impacto(dim, l, 2); });
}

// ---------------------------------------------------------------- 3. MIL CORTES DO VAZIO
function mil(p, n) {
  const dim = p.dimension, k = F[n], R = 7 + n;
  anim(p, 'mil_cortes'); est(p).imune = Math.max(est(p).imune, agora() + 52);
  const e = vfx(dim, 'milcortes', p.location, { escala: 1.15 + n * .14, dur: 2.6 });
  repetir(26, 2, i => {
    if (!p.isValid || p.dimension.id !== dim.id) return false;
    const l = p.location; mover(e, l);
    if (i % 3 === 0) som(dim, 'corte', l, .8, rnd(.85, 1.3));
    if (i % 6 === 0) part(dim, 'anel', { x: l.x, y: l.y + .1, z: l.z }, { raio: R, vida: .5 });
    const alvos = emRaio(dim, l, R, p);
    for (const a of alvos.slice(0, 5)) if (Math.random() < .5) golpe(dim, add(corpo(a), { x: rnd(-.4, .4), y: rnd(-.5, .6), z: rnd(-.4, .4) }), rnd(1.3, 2.6));
    if (i % 5 === 4) for (const a of alvos) ferir(a, p, 11 * k, .012);
  }, () => {
    if (!p.isValid || p.dimension.id !== dim.id) return;
    const l = p.location; som(dim, 'explosao', l, .7, 1.4); impacto(dim, corpo(p), 3); tremer(dim, l, 16, .3, .3);
    for (const a of emRaio(dim, l, R + 1, p)) { ferir(a, p, 18 * k, .03); golpe(dim, corpo(a), 3); const d = norm(sub(a.location, l)); empurrar(a, d.x, d.z, 1.2, .5); }
  });
}

// ---------------------------------------------------------------- 4. NÚCLEO DA ANTIMATÉRIA
function nucleo(p, n) {
  const dim = p.dimension, k = F[n], R = 12 + n * 2;
  anim(p, 'nucleo');
  const c = mira(p, 24); c.y += 3.5;
  depois(10, () => {
    vfx(dim, 'nucleo', c, { escala: 1 + n * .25, dur: 4, pitch: 0 }); som(dim, 'nucleo', c);
    repetir(20, 4, i => {
      if (i % 2 === 0) part(dim, 'convergir', c, { raio: 5 + n });
      if (i % 5 === 0) part(dim, 'rachadura', { x: c.x, y: c.y - 3.4, z: c.z }, { tam: 1.5 + i * .16, vida: 1.6 });
      for (const e of emRaio(dim, c, R, p)) { puxar(e, c, 1.25); if (i % 5 === 4 && dist(corpo(e), c) < 4) ferir(e, p, 6 * k, .008); }
    }, () => estourar(p, dim, c, { r: 9 + n * 1.5, dano: 60 * k, pct: .12, esc: 2.4 + n * .5, buraco: 4 + n }));
  });
}
export function estourar(p, dim, c, { r, dano, pct, esc, buraco }) {
  vfx(dim, 'explosao', c, { escala: esc, dur: 1.6, yaw: rnd(-180, 180) }); som(dim, 'explosao', c);
  part(dim, 'flash', c, { tam: r * 1.3 }); part(dim, 'estilhaco', c); part(dim, 'fumaca', c, { tam: r * .3 }); part(dim, 'anel', { x: c.x, y: c.y - 1.5, z: c.z }, { raio: r * 1.4, vida: .8 });
  tremer(dim, c, r * 4, .8, .7);
  for (const e of emRaio(dim, c, r, p)) { ferir(e, p, dano * clamp(1.25 - dist(corpo(e), c) / r, .45, 1), pct); const d = norm(sub(e.location, c)); empurrar(e, d.x, d.z, 1.6, .7); }
  if (buraco > 0) cratera(dim, { x: c.x, y: c.y - 2.5, z: c.z }, Math.round(buraco));
}

// ---------------------------------------------------------------- 5. PASSO ENTRE MUNDOS
/** @param {import('@minecraft/server').Block|undefined} b */
const vazio = b => !!b && !b.isLiquid && !solido(b);
/** Destino seguro na direção d: recua até achar 2 blocos livres. */
export function destino(p, d, alc) {
  const dim = p.dimension, o = p.getHeadLocation();
  let L = alc;
  try { const h = dim.getBlockFromRay(o, d, { maxDistance: alc, includePassableBlocks: false }); if (h) L = Math.max(0, dist(o, { x: h.block.x + .5, y: h.block.y + .5, z: h.block.z + .5 }) - .6); } catch { L = Math.min(L, 6); }
  for (let k = L; k >= 1; k -= .5) {
    const q = add(o, d, k);
    for (const dy of [0, -1, 1]) {
      const b = { x: Math.floor(q.x), y: Math.floor(q.y - 1.5) + dy, z: Math.floor(q.z) };
      try { if (b.y > dim.heightRange.min && vazio(dim.getBlock(b)) && vazio(dim.getBlock({ x: b.x, y: b.y + 1, z: b.z }))) return { x: b.x + .5, y: b.y + .05, z: b.z + .5 }; } catch { /* chunk fora */ }
    }
  }
  return undefined;
}
function passo(p, n) {
  const dim = p.dimension, de = { ...p.location }, d = p.getViewDirection();
  const q = destino(p, d, 14 + n * 6);
  if (!q || dist(q, de) < 1.5) { dizer(p, '§5Sem espaço para atravessar'); return false; }
  ecos(p, de, q); anim(p, 'passo');
  p.teleport(q, { dimension: dim, rotation: p.getRotation(), keepVelocity: false });
  est(p).semQueda = agora() + 80;
  som(dim, 'passo', de); som(dim, 'passo', q, 1, 1.15);
  part(dim, 'flash', add(de, { x: 0, y: 1, z: 0 }), { tam: 2 }); part(dim, 'flash', add(q, { x: 0, y: 1, z: 0 }), { tam: 2.4 });
  // corta quem estava no caminho
  const L = dist(de, q), u = norm(sub(q, de)), feitos = new Set();
  for (let i = 0; i <= L; i += 1.5) for (const e of emRaio(dim, add(add(de, u, i), { x: 0, y: 1, z: 0 }), 2, p)) if (!feitos.has(e.id)) {
    feitos.add(e.id); depois(4, () => { if (e.isValid) { golpe(dim, corpo(e), 3); ferir(e, p, 16 * F[n], .025); som(dim, 'corte', e.location); } });
  }
  return true;
}
export function ecos(p, de, ate) {
  const dim = p.dimension, u = sub(ate, de), L = dist(de, ate), q = leve(p) ? 3 : 5, yaw = yawDe(L > .5 ? u : frente(p.getRotation().y));
  for (let i = 0; i < q; i++) { const l = add(de, u, i / q); vfx(dim, 'eco', l, { yaw, dur: .7 + i * .15 }); part(dim, 'rastro', l); }
}

// ---------------------------------------------------------------- 6. MANTO DO INFINITO
function manto(p, n) {
  const s = est(p), dim = p.dimension, dur = 12 + n * 2;
  anim(p, 'manto'); som(dim, 'escudo', p.location);
  if (s.escudo) apagar(s.escudo.e);
  const e = vfx(dim, 'escudo', p.location, { escala: 1.05, dur: dur + 2 });
  const meu = s.escudo = { e, ate: agora() + dur * 20, seg: dur };
  part(dim, 'anel', p.location, { raio: 4, vida: .6 });
  const ciclo = system.runInterval(() => tente(() => {
    const fora = !p.isValid || p.dimension.id !== dim.id || s.escudo !== meu;
    if (fora || agora() >= meu.ate) {
      system.clearRun(ciclo); encerrar(e, 8);
      if (s.escudo === meu) s.escudo = undefined;
      if (!fora) { // estilhaça para fora
        const l = p.location; impacto(dim, corpo(p), 3.5); som(dim, 'bloqueio', l, 1, .6);
        for (const a of emRaio(dim, l, 6, p)) { ferir(a, p, 14 * F[n]); const d = norm(sub(a.location, l)); empurrar(a, d.x, d.z, 1.5, .4); }
      }
      return;
    }
    if (e?.isValid) { const v = p.getVelocity(); mover(e, add(p.location, v, 1.5)); }
  }), 1);
}
/** Chamado quando o manto segura um golpe. */
export function mantoSegurou(p, atacante) {
  const l = corpo(p); som(p.dimension, 'bloqueio', l, .8, rnd(.9, 1.2)); part(p.dimension, 'anel', l, { raio: 2.2, vida: .35 });
  if (atacante?.isValid && dist(atacante.location, p.location) < 6 && ehAlvo(atacante, p)) { const d = norm(sub(atacante.location, p.location)); empurrar(atacante, d.x, d.z, 1.3, .35); golpe(p.dimension, corpo(atacante), 2); ferir(atacante, p, 8); }
}

// ---------------------------------------------------------------- 7. CHUVA DE FENDAS
function chuva(p, n) {
  const dim = p.dimension, c = mira(p, 28), k = F[n], q = (leve(p) ? 6 : 9) + n * 2, R = 8 + n * 1.5;
  anim(p, 'chuva'); som(dim, 'portal', add(c, { x: 0, y: 12, z: 0 }));
  part(dim, 'anel', { x: c.x, y: c.y + .1, z: c.z }, { raio: R, vida: 1.2 });
  let y = 17;
  try { const t = dim.getBlockAbove({ x: c.x, y: c.y + 1, z: c.z }, { maxDistance: 18 }); if (t) y = clamp(t.y - c.y - 1, 4, 17); } catch { /* céu aberto */ }
  repetir(q, 5, i => {
    const alvos = emRaio(dim, c, R + 2, p);
    const a = alvos.length && Math.random() < .75 ? alvos[Math.floor(Math.random() * alvos.length)] : undefined;
    const g = rnd(0, 6.283), r = Math.sqrt(Math.random()) * R;
    const l = a ? { ...a.location } : { x: c.x + Math.cos(g) * r, y: c.y, z: c.z + Math.sin(g) * r };
    l.y = pisoEm(dim, l.x, l.y, l.z);
    vfx(dim, 'portal', { x: l.x, y: l.y + y, z: l.z }, { pitch: 90, escala: .55, dur: 1.5 });
    depois(9, () => {
      vfx(dim, 'lamina', l, { escala: .75 + n * .1, dist: y, dur: 2.6, yaw: rnd(-180, 180), roll: rnd(-10, 10) });
      depois(8, () => {
        som(dim, 'lamina', l, 1, rnd(.9, 1.15)); impacto(dim, add(l, { x: 0, y: .3, z: 0 }), 1.8); part(dim, 'estilhaco', l); part(dim, 'rachadura', { x: l.x, y: l.y + .06, z: l.z }, { tam: 2.4, vida: 3 });
        tremer(dim, l, 18, .25, .2);
        for (const e of emRaio(dim, l, 3.4, p)) ferir(e, p, 26 * k, .035);
        if (i % 3 === 0) cratera(dim, l, 2, { novo: i === 0 });
      });
    });
  });
}

// ---------------------------------------------------------------- 8. DIVISOR DE REALIDADES
function divisor(p, n) {
  const dim = p.dimension, l = { ...p.location }, yaw = p.getRotation().y, f = frente(yaw);
  anim(p, 'divisor'); som(dim, 'carga', l, .7, 1.6);
  depois(8, () => {
    som(dim, 'fenda', l); tremer(dim, l, 40, .6, .9); part(dim, 'flash', add(l, f, 2), { tam: 5 });
    const alc = 42 + n * 10;
    onda(p, l, yaw, { alc, vel: 1.9, larg: 3 + n * .6, alt: 9, dano: 40 * F[n], escala: 1.7 + n * .35, corte: 3 + n });
    // a realidade abre atrás do corte
    repetir(4 + n, 5, i => { const q = add(l, f, 7 + i * 9); q.y = pisoEm(dim, q.x, l.y, q.z, 8); vfx(dim, 'fenda', add(q, { x: 0, y: 2.4, z: 0 }), { yaw: yaw + 90, escala: .55, dur: 1.8, roll: rnd(-14, 14) }); part(dim, 'fumaca', q, { tam: 1.4 }); });
  });
}

/** id -> função(jogador, nível). Devolver false = não gastou recarga. */
export const EXEC = {
  corte, portal, mil, nucleo, passo, manto, chuva, divisor,
  dominio: alternarDominio, apocalipse, muralha: abrirMuralha,
  casa: p => disfarcar(p, 'casa'), arvore: p => disfarcar(p, 'arvore'),
};
