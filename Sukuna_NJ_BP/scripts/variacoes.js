// Variações agachadas das técnicas: pegam uma área maior com dano menor por alvo.
import { system } from '@minecraft/server';
import { lamina, P, soma, volta } from './base.js';
import { DANO } from './config.js';

const NS = 'njsukuna';
const rnd = (a) => Math.random() * 2 * a - a;
const up = (l, y) => ({ x: l.x, y: l.y + y, z: l.z });
export function variacoes({ pose, area, quebra, ponto, eixos, criaturas, dano, som, jeito }) {
  const later = (p, t, f) => system.runTimeout(() => { try { if (p.isValid() && p.getComponent('minecraft:health').currentValue > 0) f(); } catch (e) { console.warn(`[Sukuna NJ] ${e}`); } }, t);

  // Dismantle: uma rede de cortes cruzados avança e passa por tudo
  function rede(p, i) {
    const dim = p.dimension, r = p.getRotation(), b = eixos(r.y, r.x), o = up(p.getHeadLocation(), -0.3), W = 2.6 + i * 1.3, hit = new Set(), N = 12 + i * 4;
    pose(p, 'solta_rede');
    som(dim, 'sussurro', p.location, 2, 0.85);
    for (let t = 0; t < N; t++) later(p, 4 + t, () => {
      const at = ponto(o, b, 0, 0, 2 + t * 2), lines = [-0.66, 0, 0.66];
      if (t % 2 === 0) {
        for (const k of lines) { lamina(dim, ponto(at, b, 0, k * W, 0), W * 1.15, 0, false); lamina(dim, ponto(at, b, k * W, 0, 0), W * 1.15, 90, false); }
        som(dim, 'corte_a', at, 1.4, 0.8 + t * 0.02);
      }
      for (const e of criaturas(dim, { location: up(at, -1), maxDistance: W + 1.2 }, p)) {
        if (hit.has(e.id)) continue;
        hit.add(e.id);
        dano(p, e, DANO.desmantelar[i] * 2.2, 'desmantelar');
        later(p, 12, () => { if (e.isValid()) { dano(p, e, DANO.desmantelar[i] * 1.2, 'desmantelar'); lamina(dim, up(e.location, 1), 2.4, rnd(80)); } });
      }
      if (t % 4 === 2) quebra(dim, lines.flatMap((k) => [...Array(9).keys()].flatMap((j) => { const x = ((j - 4) / 4) * W; return [ponto(at, b, x, k * W, 0), ponto(at, b, k * W, x, 0)]; })));
    });
  }
  // Cleave: gira e corta tudo em volta, duas vezes
  function giro(p) {
    const dim = p.dimension;
    pose(p, 'fatiar_giro');
    for (let k = 0; k < 22; k++) later(p, 2 + k, () => {
      const l = p.location, a = k * 0.72;
      for (const j of [0, 3.14]) { const r = 3 + (k % 11) * 0.45; lamina(dim, { x: l.x + Math.cos(a + j) * r, y: l.y + 0.7 + (k % 5) * 0.3, z: l.z + Math.sin(a + j) * r }, 2.6, rnd(30), false); }
      if (k % 4 === 0) som(dim, 'corte_b', l, 1.2, 1 + rnd(0.2));
    });
    for (const t of [5, 17]) later(p, t, () => { area(p, p.location, 9, 46, 'fatiar'); P(dim, 'onda', up(p.location, 0.3), { radius: 9 }); });
  }
  // Black Flash: rajada de socos que termina no clarão negro
  function rajada(p) {
    const dim = p.dimension, front = (d) => { const h = p.getHeadLocation(), v = p.getViewDirection(); return { x: h.x + v.x * d, y: h.y - 0.5 + v.y * d, z: h.z + v.z * d }; };
    pose(p, 'rajada');
    const v = p.getViewDirection();
    try { p.applyKnockback(v.x, v.z, 1.2, 0.1); } catch { }
    for (let k = 0; k < 9; k++) later(p, 3 + k * 2, () => {
      const at = front(2);
      P(dim, 'impacto', { x: at.x + rnd(0.6), y: at.y + rnd(0.5), z: at.z + rnd(0.6) }, { size: 1.2 });
      for (const e of criaturas(dim, { location: up(at, -0.6), maxDistance: 2.8 }, p)) dano(p, e, 11);
      som(dim, 'soco', at, 1.1, 1 + k * 0.06);
    });
    later(p, 28, () => {
      const at = front(2.2);
      area(p, at, 6, 100, 'eclipse', 2.6);
      for (let k = 0; k < 3; k++) P(dim, 'raio_negro', { x: at.x + rnd(1), y: at.y + rnd(0.6), z: at.z + rnd(1) });
      P(dim, 'eclipse', at, { size: 3.4 }); P(dim, 'clarao', at, { radius: 5 }); P(dim, 'onda', up(p.location, 0.3), { radius: 8 }); P(dim, 'impacto', at, { size: 4 });
      som(dim, 'eclipse', at, 2.2);
      jeito(p, 'hit');
    });
  }
  // Rising Kick: salta e desce com o pé, abrindo uma onda no chão
  function pisao(p) {
    const dim = p.dimension, v = p.getViewDirection();
    pose(p, 'pisao');
    try { p.applyKnockback(v.x, v.z, 0.7, 0.95); } catch { }
    let t = 0, done = false;
    const step = () => {
      if (done || !p.isValid()) return;
      if (++t === 13) try { p.applyKnockback(v.x, v.z, 0.2, -1.6); } catch { }
      if ((t > 8 && p.isOnGround) || t >= 34) {
        done = true;
        const l = { ...p.location };
        pose(p, 'anda_land', 0.2);
        area(p, l, 10, 74, 'chute', 1.4);
        for (let k = 1; k <= 4; k++) system.runTimeout(() => P(dim, 'onda', up(l, 0.2), { radius: k * 3 }), k);
        for (let k = 0; k < 12; k++) { const a = k * 0.524; P(dim, 'pedrinha', volta(l, 3, a, 0.2)); }
        P(dim, 'fumaca', up(l, 0.5)); P(dim, 'racha', up(l, 0.07), { size: 8 }); P(dim, 'pedra', l, { radius: 2, power: 8 });
        const locs = [];
        for (let x = -4; x <= 4; x++) for (let z = -4; z <= 4; z++) if (x * x + z * z < 5 || ((x === 0 || z === 0 || x === z) && x * x + z * z < 18)) locs.push({ x: l.x + x, y: l.y - 0.5, z: l.z + z });
        quebra(dim, locs);
        som(dim, 'explosao', l, 2, 0.6); som(dim, 'chute', l, 0.8, 0.5);
        for (const o of dim.getPlayers({ location: l, maxDistance: 24 })) jeito(o, 'quake');
      } else system.runTimeout(step, 1);
    };
    system.runTimeout(step, 1);
  }
  return { rede, fatiar: giro, eclipse: rajada, chute: pisao };
}
