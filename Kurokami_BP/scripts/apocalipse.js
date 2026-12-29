import { leve } from './config.js';
import { add, sub, dist, frente, rnd, yawDe, pitchDe, depois, repetir, pisoEm, tente, norm } from './util.js';
import { vfx, part, som, golpe, impacto, tremer, anim, neblina, semNeblina, clarao, cinema } from './efeitos.js';
import { emRaio, ferir, desintegrar, corpo, empurrar } from './alvos.js';
import { escavar } from './terreno.js';
import { est, agora, dizer } from './estado.js';

const R = 48;
/** Linha do tempo de 12 s: ergue, escurece, portais, lâmina, raios, corte horizontal, onda, explosão. */
export function apocalipse(p, n) {
  const s = est(p);
  if (s.dominio) { dizer(p, '§5Feche o domínio antes do Apocalipse'); return false; }
  const dim = p.dimension, c = { ...p.location }, yaw = p.getRotation().y, f = frente(yaw), lv = leve(p);
  const lado = { x: f.z, y: 0, z: -f.x }, olho = add(c, { x: 0, y: 1.6, z: 0 }), cima = y => ({ x: 0, y, z: 0 });
  s.apoc = true; s.imune = agora() + 250;
  const ok = fn => () => { if (p.isValid && s.apoc && p.dimension.id === dim.id) fn(); };
  const plateia = () => dim.getPlayers({ location: c, maxDistance: 90 });

  // 0: ergue a katana
  anim(p, 'apocalipse'); som(dim, 'apoc_sobe', c); part(dim, 'vento', c, { raio: 4 });
  tente(() => { p.addEffect('slowness', 215, { amplifier: 9, showParticles: false }); });
  for (const q of plateia()) { neblina(q, 'apocalipse'); tente(() => q.onScreenDisplay.setTitle('§5§lAPOCALIPSE', { subtitle: '§ddas Mil Dimensões', fadeInDuration: 10, stayDuration: 50, fadeOutDuration: 20 })); }
  cinema(p, [
    { t: 0, de: add(add(olho, f, 3.4), cima(-1)), para: add(olho, cima(.6)) },
    { t: 1, de: add(add(add(olho, f, 6), lado, 2.5), cima(-.9)), para: add(olho, cima(4)), seg: 2.6 },
    { t: 58, de: add(add(olho, f, 21), cima(5)), para: add(c, cima(19)), seg: 1.4 },
    { t: 112, de: add(add(add(olho, f, 25), lado, -9), cima(11)), para: add(c, cima(6)), seg: 2.1 },
    { t: 158, de: add(add(olho, f, -11), cima(9)), para: add(add(c, f, 14), cima(1)), seg: .5 },
  ], 222);
  const teto = Math.min(c.y, dim.heightRange.max - 70);
  // 20: o céu vira breu
  depois(16, ok(() => { vfx(dim, 'cupula', { ...c, y: teto }, { escala: 5.6, dur: 11.4, yaw, fixo: true }); vfx(dim, 'circulo', add(c, cima(.05)), { escala: 1.7, dur: 11, var: 1 }); tremer(dim, c, 70, .25, 6); }));
  // 30-90: dezenas de portais
  const N = lv ? 14 : 24, ps = [];
  for (let i = 0; i < N; i++) depois(30 + i * 60 / N, ok(() => {
    const a = i * 2.399 + yaw, r = 15 + (i * 7 % N) / N * 21, l = add(c, { x: Math.cos(a) * r, y: 15 + (i * 5 % 11) * 1.3, z: Math.sin(a) * r }), d = sub(add(c, cima(1)), l);
    ps.push(l); vfx(dim, 'portal', l, { yaw: yawDe(d), pitch: pitchDe(d), escala: rnd(1.1, 2), dur: 10 - (30 + i * 60 / N) / 20 + .8, fixo: true });
    part(dim, 'flash', l, { tam: 6 }); if (i % 3 === 0) som(dim, 'portal', l, .8, rnd(.7, 1));
  }));
  // 60: a lâmina colossal desce das nuvens (corta no tick 160)
  depois(60, ok(() => { vfx(dim, 'lamina_colossal', add(c, cima(.2)), { escala: 4.6, yaw, dur: 6.8, fixo: true }); som(dim, 'fenda', add(c, cima(20)), 1, .6); }));
  // 80-155: raios saem dos portais
  for (let i = 0; i < (lv ? 14 : 22); i++) depois(80 + i * (lv ? 5 : 3.4), ok(() => {
    if (!ps.length) return;
    const de = ps[Math.floor(Math.random() * ps.length)], alvos = emRaio(dim, c, 40, p, 60), a = alvos.length && Math.random() < .7 ? alvos[Math.floor(Math.random() * alvos.length)] : undefined;
    const g = rnd(0, 6.283), r = rnd(6, 34), q = a ? corpo(a) : add(c, { x: Math.cos(g) * r, y: 0, z: Math.sin(g) * r });
    if (!a) q.y = pisoEm(dim, q.x, c.y, q.z, 14);
    const d = sub(q, de);
    vfx(dim, 'raio', de, { yaw: yawDe(d), pitch: pitchDe(d), dist: dist(de, q), escala: 1.8, dur: .5, fixo: true });
    impacto(dim, q, 2); part(dim, 'rachadura', { x: q.x, y: q.y + .06, z: q.z }, { tam: 3, vida: 5 }); som(dim, 'raio', q, .9, rnd(.8, 1.15));
    for (const e of emRaio(dim, q, 4, p)) ferir(e, p, 45, .03);
  }));
  // 160: corte horizontal
  depois(158, ok(() => { som(dim, 'apoc_corte', c); for (const q of plateia()) clarao(q, [1, .92, 1], .04, .05, .35); tremer(dim, c, 90, 1.2, 1.2); golpe(dim, add(add(c, f, 3), cima(1.6)), 7); }));
  // 164-204: a onda atravessa tudo
  depois(164, ok(() => {
    const k = lv ? 8 : 12, seg = 1.9;
    for (let i = 0; i < k; i++) vfx(dim, 'onda', add(c, cima(1.6)), { yaw: yaw + i * 360 / k, escala: 3, dist: R, dur: seg, fixo: true });
    part(dim, 'anel', add(c, cima(.4)), { raio: R, vida: seg }); part(dim, 'anel', add(c, cima(2.6)), { raio: R * .9, vida: seg });
    const feitos = new Set();
    repetir(20, 2, i => {
      const r = R * (i + 1) / 20;
      for (const e of emRaio(dim, c, r, p, 120)) { if (feitos.has(e.id) || (feitos.size > 12 && Math.random() < .25 && i < 19)) continue; feitos.add(e.id); desintegrar(e, p, .3); const d = norm(sub(e.location, c)); empurrar(e, d.x, d.z, 1.4, .5); }
      if (i % 2 === 0) for (let j = 0; j < (lv ? 3 : 6); j++) { const a = rnd(0, 6.283), l = add(c, { x: Math.cos(a) * r, y: 0, z: Math.sin(a) * r }); l.y = pisoEm(dim, l.x, c.y, l.z, 10); part(dim, 'fumaca', l, { tam: 2.6 }); part(dim, 'estilhaco', l); }
    });
    // tudo acima do joelho some: morros, árvores, o que for natural
    const y0 = Math.floor(c.y) + 1, r2 = (R - 4) ** 2;
    escavar(dim, { x: Math.floor(c.x - R), y: y0, z: Math.floor(c.z - R) }, { x: Math.floor(c.x + R), y: y0 + 21, z: Math.floor(c.z + R) }, (x, y, z) => { const h = (x - c.x) ** 2 + (z - c.z) ** 2; return h < r2 && y - y0 < 22 * (1 - h / r2 * .55); }, { origem: c });
  }));
  // 205: explosão final
  depois(203, ok(() => {
    const m = add(c, cima(3)); som(dim, 'apoc_fim', c);
    vfx(dim, 'explosao', m, { escala: 11, dur: 1.9, fixo: true }); vfx(dim, 'explosao', m, { escala: 6, dur: 1.5, yaw: 70, fixo: true });
    part(dim, 'flash', m, { tam: 40 }); for (const q of plateia()) clarao(q, [.62, .3, 1], .1, .25, 1.1); tremer(dim, c, 100, 1.6, 1.6);
    for (const e of emRaio(dim, c, R + 4, p, 160)) desintegrar(e, p, .25);
  }));
  const fim = () => { s.apoc = false; for (const q of plateiaSegura()) semNeblina(q, 'apocalipse'); };
  const plateiaSegura = () => { try { return dim.getPlayers(); } catch { return []; } };
  depois(228, () => { if (s.apoc) fim(); if (p.isValid) { semNeblina(p, 'apocalipse'); s.imune = agora() + 20; } });
  s.pararApoc = fim;
  return true;
}
