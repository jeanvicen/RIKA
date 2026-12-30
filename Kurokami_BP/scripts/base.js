import { system } from '@minecraft/server';
import { add, sub, dist, norm, frente, rnd, yawDe, pitchDe, clamp, repetir, pisoEm, tente } from './util.js';
import { TOM_TERRA } from './config.js';
import { vfx, apagar, part, som, impacto, golpe, tremer } from './efeitos.js';
import { emRaio, ferir, corpo, empurrar, ehAlvo } from './alvos.js';
import { escavar, cratera } from './terreno.js';

/** Distância até o primeiro bloco na direção d. */
export function livre(dim, o, d, alc) {
  try {
    const h = dim.getBlockFromRay(o, d, { maxDistance: alc, includePassableBlocks: false, includeLiquidBlocks: false });
    if (h) return Math.max(.6, dist(o, { x: h.block.x + .5, y: h.block.y + .5, z: h.block.z + .5 }) - .7);
  } catch { /* chunk descarregado */ }
  return alc;
}
/** Ponto mirado: inimigo na linha de visão (ou quase: o dedo no celular não é um mouse), senão bloco, senão o ar. */
export function mira(p, alc) {
  const o = p.getHeadLocation(), d = p.getViewDirection();
  try { for (const h of p.getEntitiesFromViewDirection({ maxDistance: alc })) if (ehAlvo(h.entity, p)) return { pos: corpo(h.entity), alvo: h.entity }; } catch { /* fora do alcance */ }
  const L = livre(p.dimension, o, d, alc);
  let melhor, nota = 0;
  for (const e of emRaio(p.dimension, p.location, Math.min(alc, 40), p, 40)) {
    const v = sub(corpo(e), o), D = Math.hypot(v.x, v.y, v.z) || 1, k = (v.x * d.x + v.y * d.y + v.z * d.z) / D;
    if (k < (D < 6 ? .8 : .975) || D > L + 2.5) continue;
    const q = k - D * .004; if (!melhor || q > nota) { melhor = e; nota = q; }
  }
  return melhor ? { pos: corpo(melhor), alvo: melhor } : { pos: add(o, d, L), alvo: undefined };
}
/** O mesmo ponto, só que no chão. */
export function miraChao(p, alc) { const q = mira(p, alc).pos; return { x: q.x, y: pisoEm(p.dimension, q.x, q.y, q.z, 16), z: q.z }; }
/** Ponto na frente do rosto, para o poder nascer. */
export function mao(p, d = 1.6, y = -.25) { return add(add(p.getHeadLocation(), p.getViewDirection(), d), { x: 0, y, z: 0 }); }
/** Yaw/pitch do olhar, no formato dos efeitos. */
export const olhar = p => { const d = p.getViewDirection(); return { yaw: yawDe(d), pitch: pitchDe(d) }; };

/**
 * Golpes em sequência no mesmo alvo: o jogo ignora dano novo por meio segundo depois de cada acerto.
 * Aqui o que chegar nesse intervalo é somado e sai no próximo acerto, então nada se perde.
 */
const fila = new Map();
export function somar(e, dono, dano, pct = .02) {
  if (!e?.isValid) return;
  const f = fila.get(e.id), t = system.currentTick;
  if (f) { f.dano += dano; f.pct = Math.min(.12, f.pct + pct * .4); return; }
  ferir(e, dono, dano, pct); fila.set(e.id, { e, dono, dano: 0, pct: 0, t: t + 11 });
}
export function iniciarSoma() {
  system.runInterval(() => {
    const t = system.currentTick;
    for (const [id, f] of fila) {
      if (f.t > t) continue;
      if (!f.e.isValid || !f.dano) { fila.delete(id); continue; }
      ferir(f.e, f.dono, f.dano, f.pct); f.dano = 0; f.pct = 0; f.t = t + 11;
    }
  }, 2);
}

/** Projétil: o voo é desenhado no aparelho; aqui só se confere o que ele acerta. */
export function projetil(p, tipo, o) {
  const dim = p.dimension, de = o.de ?? mao(p, 1.2), m = o.dir ? undefined : mira(p, o.alc), d = o.dir ?? (m?.alvo ? norm(sub(m.pos, de)) : p.getViewDirection());
  const L = o.atravessa ? o.alc : livre(dim, de, d, o.alc), n = Math.max(1, Math.ceil(L / o.vel)), feitos = new Set();
  const e = vfx(dim, tipo, de, { cor: o.cor, escala: o.escala ?? 1, yaw: yawDe(d), pitch: pitchDe(d), dist: clamp(L, 0, 250), dur: n / 20, var: o.var ?? 0, fixo: true });
  let fim = false;
  const acabar = (q, alvo) => { if (fim) return; fim = true; apagar(e); o.fim?.(q, alvo); };
  repetir(n, 1, i => {
    if (!p.isValid) { fim = true; apagar(e); return false; }
    o.noCaminho?.(add(de, d, Math.min(L, (i + 1) * o.vel)), i);
    // confere pontos no meio do passo, na altura dos pés, para tiro rápido não atravessar ninguém
    for (let k = 0, K = Math.ceil(o.vel / 1.5); k < K; k++) {
      const q = add(de, d, Math.min(L, (i + (k + 1) / K) * o.vel - (i ? 0 : o.vel / K)));
      for (const a of emRaio(dim, { x: q.x, y: q.y - .9, z: q.z }, o.raio + .6, p, 12)) {
        if (feitos.has(a.id)) continue;
        feitos.add(a.id);
        if (!o.atravessa) { acabar(corpo(a), a); return false; }
        o.acertou?.(a, d);
      }
    }
  }, () => acabar(add(de, d, L)));
  return e;
}
/** Explosão com visual próprio: modelo 3D, clarão, anel, tremor, dano que cai com a distância e empurrão. */
export function estouro(p, pos, { cor = 0, raio: R, dano, forca = 1, cratera: c = 0, som: id = 'explosao', pct = .06, modelo = 1, terra = -1, volta = 0, extra = undefined }) {
  const dim = p.dimension;
  if (modelo) vfx(dim, 'explosao', pos, { cor, escala: R / 6 * modelo, dur: 1 + R * .05, fixo: R > 9 });
  impacto(dim, pos, Math.min(5, R * .42), cor); part(dim, 'anel', add(pos, { x: 0, y: .25, z: 0 }), { raio: R * 1.3, vida: .7, cor });
  if (terra >= 0) for (let i = 0; i < Math.min(5, R); i++) part(dim, 'cascalho', add(pos, { x: rnd(-1, 1), y: .3, z: rnd(-1, 1) }), { tam: R * .25, cor: TOM_TERRA[terra] });
  som(dim, id, pos, 1, rnd(.94, 1.06)); tremer(dim, pos, R * 3 + 8, Math.min(1.1, .15 + R * .06), .5 + R * .03);
  for (const e of emRaio(dim, pos, R, p)) {
    const v = sub(e.location, pos), h = Math.hypot(v.x, v.z) || 1, k = 1 - Math.min(.55, dist(e.location, pos) / R * .55);
    ferir(e, p, dano * k, pct); if (forca) empurrar(e, v.x / h, v.z / h, 1.5 * forca * k, .55 * Math.abs(forca) * k);
    extra?.(e, k);
  }
  if (c) cratera(dim, pos, c, { volta });
}
export function raio(dim, de, ate, dur = .45, cor = 0, esc = 1.2) {
  const d = sub(ate, de);
  vfx(dim, 'raio', de, { cor, yaw: yawDe(d), pitch: pitchDe(d), dist: clamp(dist(de, ate), 1, 200), escala: esc, dur });
  impacto(dim, ate, 1.1, cor); som(dim, 'raio', ate, .8, rnd(.9, 1.15));
}
/** Onda cortante. No chão segue o relevo; com `mirada` voa na direção do olhar. corte = profundidade do rasgo no terreno. */
export function onda(p, o) {
  const dim = p.dimension, de = o.de ?? p.location, d = o.mirada ? p.getViewDirection() : frente(p.getRotation().y);
  const f = norm({ x: d.x, y: 0, z: d.z }), lado = { x: f.z, y: 0, z: -f.x }, R = o.roll ?? 0, vert = Math.abs(Math.cos(R * Math.PI / 180)) < .7;
  const alt = o.alt ?? (vert ? 2.6 * o.escala : 1.2), larg = o.larg, n = Math.ceil(o.alc / o.vel), feitos = new Set();
  vfx(dim, 'onda', add(add(de, d, 2), { x: 0, y: alt, z: 0 }), { cor: o.cor, yaw: yawDe(d), pitch: o.mirada ? pitchDe(d) : 0, roll: R, dist: o.alc, dur: n / 20, escala: o.escala, fixo: true });
  som(dim, o.som ?? 'corte', de, 1, o.tom ?? .85);
  let y = de.y;
  repetir(n, 1, i => {
    if (!p.isValid) return false;
    const q = add(de, d, 2 + i * o.vel);
    if (!o.mirada) { y = pisoEm(dim, q.x, y, q.z, 8); q.y = Math.abs(y - de.y) > 14 ? de.y : y; } else q.y += 1;
    if (i % 2 === 0) part(dim, 'estilhaco', { x: q.x, y: q.y + .4, z: q.z }, { cor: o.cor });
    if (o.marca && i % 3 === 0) part(dim, 'rachadura', { x: q.x, y: q.y + .06, z: q.z }, { tam: larg * .7, vida: 4, cor: o.cor });
    for (const e of emRaio(dim, { x: q.x, y: q.y + 1, z: q.z }, Math.max(larg, vert ? 3 : 2) + 1.5, p)) {
      if (feitos.has(e.id)) continue;
      const v = sub(e.location, q); if (Math.abs(v.x * lado.x + v.z * lado.z) > larg + .8) continue;
      feitos.add(e.id); golpe(dim, corpo(e), 2.4, o.cor); ferir(e, p, o.dano, o.pct ?? .04); empurrar(e, f.x, f.z, o.forca ?? .7, .3); o.acertou?.(e);
    }
    o.noCaminho?.(q, i);
  });
  if (o.corte) {
    // rasgo fino e fundo acompanhando a lâmina
    const a = add(de, f, 3), b = add(de, f, o.alc), P = o.corte, w = o.fenda ?? .8, m = (k, q) => Math.floor(Math.min(a[k], b[k]) - q), M = (k, q) => Math.floor(Math.max(a[k], b[k]) + q);
    escavar(dim, { x: m('x', 2), y: Math.floor(de.y - P), z: m('z', 2) }, { x: M('x', 2), y: Math.floor(de.y + 5 + o.escala * 2), z: M('z', 2) }, (x, yy, z) => {
      const vx = x + .5 - de.x, vz = z + .5 - de.z, ao = vx * f.x + vz * f.z, la = Math.abs(vx * lado.x + vz * lado.z);
      return ao > 2.5 && ao < o.alc && la < w * (1.15 - Math.max(0, de.y - yy) / (P + 1) * .5);
    }, { origem: de });
  }
}
export function lentidao(p, ticks, amp = 3) { tente(() => p.addEffect('slowness', ticks, { amplifier: amp, showParticles: false })); }
