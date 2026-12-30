import { leve } from './config.js';
import { add, sub, norm, dist, frente, rnd, depois, repetir, pisoEm, tente, yawDe } from './util.js';
import { vfx, apagar, encerrar, mover, ajustar, part, som, tremer, anim, neblina, semNeblina, clarao, cinema, SEM_FIM } from './efeitos.js';
import { emRaio, corpo, puxar, ferir, levitar } from './alvos.js';
import { cratera, tema } from './terreno.js';
import { est, agora } from './estado.js';
import { mira, miraChao, mao, projetil, estouro, raio, somar, lentidao } from './base.js';

// ================================================================ SUPERNOVA
export const supernova = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension, n = c.n;
    if (!c.pronto) {
      c.pronto = true; c.alvo = miraChao(p, 60); anim(p, 'erguer'); som(dim, 'estrela', p.location, .9);
      c.ents.push(vfx(dim, 'orbe', add(p.location, { x: 0, y: 4, z: 0 }), { cor: 5, escala: .3, dur: SEM_FIM }), vfx(dim, 'circulo', add(c.alvo, { x: 0, y: .06, z: 0 }), { cor: 5, escala: .5, dur: SEM_FIM }));
      neblina(p, 'estrela'); c.neblina = 'estrela';
    }
    c.esc = Math.min(2.6, .3 + t * .017); c.alto = 3.4 + c.esc * 1.6;
    mover(c.ents[0], add(p.location, { x: 0, y: c.alto, z: 0 })); ajustar(c.ents[0], { escala: c.esc }); ajustar(c.ents[1], { escala: .5 + n * .28 });
    if (t % 6 < 2) part(dim, 'convergir', add(p.location, { x: 0, y: c.alto, z: 0 }), { raio: 3 + c.esc * 1.5, cor: 5 });
    if (t % 50 === 48) som(dim, 'estrela', p.location, .7, 1 + n * .1);
    lentidao(p, 8, 2);
  },
  golpes: {
    usar(p, n, c) {
      const dim = p.dimension, alvo = c?.alvo ?? miraChao(p, 60), esc = c?.esc ?? .5, de = add(p.location, { x: 0, y: c?.alto ?? 4, z: 0 }), d = norm(sub(alvo, de));
      anim(p, 'arremesso'); som(dim, 'luz', de, 1, .7);
      projetil(p, 'orbe', { de, dir: d, cor: 5, escala: esc, vel: 2.2, alc: dist(de, alvo) + 3, raio: 1 + esc, noCaminho: q => { part(dim, 'rastro', q, { cor: 5 }); part(dim, 'fagulha', q, { tam: esc, cor: 5 }); },
        fim: q => {
          const R = [4.5, 7, 10, 14][n];
          estouro(p, q, { cor: 5, raio: R, dano: [24, 45, 85, 155][n], forca: 1.5, cratera: [2, 4, 6.5, 9.5][n], som: n >= 2 ? 'cataclismo' : 'explosao', pct: .1 });
          if (n >= 1) { vfx(dim, 'feixe', { ...q, y: q.y - 1 }, { cor: 5, escala: 1 + n * .7, dist: 24 + n * 10, dur: 1 + n * .3 }); depois(6, () => part(dim, 'anel', add(q, { x: 0, y: 2, z: 0 }), { raio: R * 1.7, vida: 1, cor: 5 })); }
          if (n >= 2) for (const j of dim.getPlayers({ location: q, maxDistance: 50 })) clarao(j, [1, .75, .9], .04, .08, .5);
        } });
    },
  },
};

// ================================================================ SINGULARIDADE
export const singularity = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension, n = c.n;
    if (!c.pronto) {
      c.pronto = true; c.tema = tema(dim, p.location); anim(p, 'erguer'); som(dim, 'gravidade', p.location);
      c.ents.push(vfx(dim, 'terra', mao(p, 5, 1), { cor: c.tema, escala: .3, dur: SEM_FIM }), vfx(dim, 'nucleo', mao(p, 5, 1), { cor: 1, escala: .25, dur: SEM_FIM }));
    }
    const q = mao(p, 4 + n * .8, 1.4 + n * .4); c.q = q;
    mover(c.ents[0], q); mover(c.ents[1], q); ajustar(c.ents[0], { escala: .3 + n * .28 }); ajustar(c.ents[1], { escala: .3 + n * .2 });
    if (c.engoliu !== n) {     // a cada estágio engole mais chão; os blocos voltam depois
      c.engoliu = n; const l = add(p.location, frente(p.getRotation().y), 7 + n); l.y = pisoEm(dim, l.x, p.location.y, l.z, 8);
      if (n) { cratera(dim, l, 1.4 + n * .7, { volta: 260 }); som(dim, 'rocha', l, .8); part(dim, 'cascalho', l, { tam: 1.5, cor: [.5, .45, .4] }); part(dim, 'poeira', l, { x: 2, z: 2, cor: [.5, .45, .4] }); }
    }
    if (t % 6 < 2) part(dim, 'convergir', q, { raio: 3 + n, cor: 1 });
    for (const e of emRaio(dim, q, 5 + n * 1.6, p, 16)) puxar(e, q, .7);
    if (t % 56 === 54) som(dim, 'gravidade', p.location, .8);
    lentidao(p, 8, 1);
  },
  golpes: {
    usar(p, n, c) {
      const dim = p.dimension, tm = c?.tema ?? tema(dim, p.location), de = c?.q ?? mao(p, 3, .6), esc = .3 + n * .28;
      const alvo = mira(p, 50).pos, d = norm(sub(alvo, de));
      anim(p, 'arremesso'); som(dim, 'rocha', de, 1, .8);
      vfx(dim, 'nucleo', de, { cor: 1, escala: esc * .7, yaw: yawDe(d), pitch: -Math.asin(d.y) * 57.2958, dist: 0, dur: .1 });
      projetil(p, 'terra', { de, dir: d, cor: tm, escala: esc, vel: 1.7, alc: Math.min(56, dist(de, alvo) + 4), raio: 1.4 + n * .5,
        noCaminho: (q, i) => { if (i % 2 === 0) part(dim, 'convergir', q, { raio: 3, cor: 1 }); for (const e of emRaio(dim, q, 5 + n, p, 12)) puxar(e, q, .8); },
        fim: q => {
          // colapso: puxa por um instante e devolve com juros
          const R = 5 + n * 2.4, o = add(q, { x: 0, y: 1, z: 0 }), v = vfx(dim, 'nucleo', o, { cor: 1, escala: .5 + n * .3, dur: 1.4 }), w = vfx(dim, 'terra', o, { cor: tm, escala: esc * .9, dur: 1.4 });
          som(dim, 'gravidade', q, 1, 1.4);
          repetir(12, 2, i => { if (!p.isValid) return false; if (i % 3 === 0) part(dim, 'convergir', o, { raio: R * .8, cor: 1 }); for (const e of emRaio(dim, o, R + 3, p)) { puxar(e, o, 1.2); if (i % 6 === 5) ferir(e, p, 5 + n * 2, .01); } },
            () => { apagar(v); apagar(w); if (p.isValid) estouro(p, o, { cor: 1, raio: R, dano: [20, 34, 60, 95][n], forca: 1.8, cratera: 1.6 + n * 1.1, volta: 300, terra: tm, pct: .08, extra: e => levitar(e, 8, 6) }); });
        } });
    },
  },
};

// ================================================================ EU SOU ATÔMICO
export const atomic = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension, n = c.n, l = p.location;
    if (!c.pronto) {
      c.pronto = true; anim(p, 'tensao'); som(dim, 'atomico', l); neblina(p, 'atomico'); c.neblina = 'atomico';
      c.ents.push(vfx(dim, 'malha', l, { escala: .5, dur: SEM_FIM }));
    }
    mover(c.ents[0], l); ajustar(c.ents[0], { escala: .5 + Math.min(1.5, t * .011) });
    if (t % 6 < 2) { part(dim, 'convergir', corpo(p), { raio: 3 + n * 1.6, cor: 0 }); if (n >= 1) part(dim, 'aura_negra', l, { cor: 0 }); }
    if (n >= 1 && t % 14 < 2) { const a = rnd(0, 6.283), r = 4 + n * 2, q = add(l, { x: Math.cos(a) * r, y: 0, z: Math.sin(a) * r }); q.y = pisoEm(dim, q.x, l.y, q.z, 6); vfx(dim, 'raio', add(l, { x: 0, y: 4 + n, z: 0 }), { cor: 0, yaw: yawDe(sub(q, l)), pitch: Math.atan2(4 + n + l.y - q.y, r) * 57.2958, dist: Math.hypot(r, 4 + n), escala: .6, dur: .3 }); }
    if (t % 20 < 2) tremer(dim, l, 26, .08 + n * .08, 1);
    if (t % 88 === 86) som(dim, 'atomico', l, .9, 1 + n * .08);
    lentidao(p, 8, 6);
  },
  golpes: {
    usar(p, n) {
      const dim = p.dimension, l = { ...p.location }, s = est(p), R = [6, 10, 18, 28][n], esp = n >= 2 ? 26 : 12;
      s.imune = agora() + esp + 60; s.semQueda = agora() + 300; lentidao(p, esp + 4, 9); anim(p, 'erguer');
      neblina(p, 'atomico');
      const M = vfx(dim, 'malha', l, { escala: .6 + n * .5, dur: SEM_FIM, fixo: true });
      if (n >= 2) {
        const f = frente(p.getRotation().y), olho = add(l, { x: 0, y: 1.6, z: 0 });
        cinema(p, [{ t: 0, de: add(olho, f, 2.6), para: olho }, { t: 2, de: add(add(olho, f, 4), { x: 0, y: .3, z: 0 }), para: olho, seg: .9 }, { t: esp - 2, de: add(add(olho, f, R * .9 + 8), { x: 0, y: 14, z: 0 }), para: add(l, { x: 0, y: 3, z: 0 }), seg: .35 }], esp + 46);
        for (const j of dim.getPlayers({ location: l, maxDistance: 48 })) tente(() => j.onScreenDisplay.setTitle('§5EU SOU...', { fadeInDuration: 2, stayDuration: 16, fadeOutDuration: 2 }));
      }
      for (const t of [2, 6, 10]) depois(t, () => part(dim, 'convergir', corpo(p), { raio: 4 + n * 2, cor: 0 }));
      depois(esp, () => {
        encerrar(M, 8);
        if (!p.isValid) return;
        if (n >= 2) for (const j of dim.getPlayers({ location: l, maxDistance: 60 })) { tente(() => j.onScreenDisplay.setTitle('§d§lATÔMICO', { fadeInDuration: 0, stayDuration: 26, fadeOutDuration: 12 })); clarao(j, [.85, .6, 1], .03, .12, .7); }
        vfx(dim, 'feixe', l, { cor: 0, escala: 1.6 + n * 1.1, dist: 30 + n * 18, dur: 1.6 + n * .5, fixo: true });
        estouro(p, add(l, { x: 0, y: .6, z: 0 }), { cor: 0, raio: R, dano: [32, 65, 145, 300][n], forca: 1.8, cratera: [2.5, 6, 11, 17][n], som: n >= 1 ? 'cataclismo' : 'explosao', pct: [.05, .1, .18, .3][n], modelo: .9 });
        for (let i = 1; i <= 3; i++) depois(i * 5, () => { part(dim, 'anel', add(l, { x: 0, y: i * 1.6, z: 0 }), { raio: R * (1.5 - i * .2), vida: 1, cor: 0 }); tremer(dim, l, R * 3, .5, .4); });
        const k = leve(p) ? 3 : 3 + n * 2;
        for (let i = 0; i < k; i++) depois(4 + i * 3, () => { const a = rnd(0, 6.283), q = add(l, { x: Math.cos(a) * R * .7, y: 0, z: Math.sin(a) * R * .7 }); q.y = pisoEm(dim, q.x, l.y, q.z, 10); raio(dim, add(q, { x: 0, y: 16, z: 0 }), q, .4, 0, 1.4); part(dim, 'fumaca', q, { tam: 1.8, cor: 0 }); });
        depois(60, () => semNeblina(p, 'atomico'));
      });
    },
  },
};

// ================================================================ PORTÃO SILENCIOSO
export const gate = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension;
    if (!c.pronto) { c.pronto = true; anim(p, 'erguer'); som(dim, 'carga', p.location, .8, 1.3); c.ents.push(vfx(dim, 'circulo', miraChao(p, 36), { cor: 7, escala: .5, dur: SEM_FIM })); }
    if (t % 4 < 2) mover(c.ents[0], add(miraChao(p, 36), { x: 0, y: .06, z: 0 }));
    ajustar(c.ents[0], { escala: .6 + c.n * .3 });
    if (t % 6 < 2) part(dim, 'convergir', add(p.location, { x: 0, y: 2.6, z: 0 }), { raio: 2.6 + c.n * .5, cor: 7 });
  },
  golpes: {
    usar(p, n) {
      const dim = p.dimension, c = miraChao(p, 36), R = 7 + n * 2.5, f = norm({ ...sub(c, p.location), y: 0 }), g = add(add(c, f, R * .6), { x: 0, y: 1.5 + n * 1.2, z: 0 }), esc = .9 + n * .3, seg = 4.5 + n * 1.1;
      anim(p, 'gesto'); som(dim, 'portao', c); tremer(dim, c, 40, .2, 1.4);
      vfx(dim, 'portao_luz', g, { cor: 7, escala: esc, yaw: yawDe(f) + 180, dur: seg, fixo: true });
      vfx(dim, 'circulo', add(c, { x: 0, y: .06, z: 0 }), { cor: 7, escala: R / 10, dur: seg });
      const topo = add(g, { x: 0, y: 4 * esc, z: 0 }), W = leve(p) ? 5 : 3;
      depois(34, () => {
        if (!p.isValid) return;
        part(dim, 'flash', topo, { tam: 9, cor: 7 }); part(dim, 'anel', add(c, { x: 0, y: .2, z: 0 }), { raio: R, vida: 1, cor: 7 });
        repetir(Math.floor((seg * 20 - 44) / W), W, i => {
          if (!p.isValid) return false;
          const al = emRaio(dim, c, R + 1, p, 30), a = al.length && i % 4 ? al[i % al.length] : undefined;
          const q = a ? { ...a.location } : add(c, { x: rnd(-R, R) * .7, y: 0, z: rnd(-R, R) * .7 }); if (!a) q.y = pisoEm(dim, q.x, c.y, q.z, 8);
          vfx(dim, 'feixe', q, { cor: 7, escala: .45 + n * .08, dist: 20, dur: .45 }); part(dim, 'impacto', add(q, { x: 0, y: .3, z: 0 }), { tam: .9, cor: 7 }); part(dim, 'brasas', q, { raio: 1.5, cor: 7 });
          if (i % 2 === 0) som(dim, 'luz', q, .7, rnd(.9, 1.3));
          for (const e of emRaio(dim, q, 2, p, 8)) somar(e, p, 12 + n * 3, .02);
        }, () => {   // último raio, no centro
          if (!p.isValid) return;
          vfx(dim, 'feixe', c, { cor: 7, escala: 1.6 + n * .5, dist: 40, dur: 1.1, fixo: true });
          estouro(p, add(c, { x: 0, y: .5, z: 0 }), { cor: 7, raio: R * .8, dano: 24 + n * 12, forca: 1, cratera: 1 + n * .8, som: 'explosao', pct: .06 });
        });
      });
    },
  },
};
