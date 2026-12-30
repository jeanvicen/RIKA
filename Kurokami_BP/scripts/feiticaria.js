import { system, BlockPermutation } from '@minecraft/server';
import { cfgMundo, leve } from './config.js';
import { add, sub, norm, dist, frente, rnd, depois, repetir, tente, chao, pisoEm, solido, yawDe } from './util.js';
import { vfx, encerrar, mover, ajustar, part, som, golpe, impacto, tremer, anim, cinema, clarao, SEM_FIM } from './efeitos.js';
import { emRaio, corpo, puxar, empurrar, congelar, queimar, ferir } from './alvos.js';
import { escavar, mexivel } from './terreno.js';
import { emprestimo } from './emprestimo.js';
import { est, agora, dizer } from './estado.js';
import { mira, mao, olhar, livre, projetil, estouro, onda, somar, lentidao } from './base.js';
import { dominio } from './dominios.js';

const tubo = (dim, de, d, L, r) => {
  const b = add(de, d, L), g = r + 1;
  escavar(dim, { x: Math.floor(Math.min(de.x, b.x) - g), y: Math.floor(Math.min(de.y, b.y) - g), z: Math.floor(Math.min(de.z, b.z) - g) }, { x: Math.floor(Math.max(de.x, b.x) + g), y: Math.floor(Math.max(de.y, b.y) + g), z: Math.floor(Math.max(de.z, b.z) + g) }, (x, y, z) => {
    const v = { x: x + .5 - de.x, y: y + .5 - de.y, z: z + .5 - de.z }, t = v.x * d.x + v.y * d.y + v.z * d.z;
    return t > 2.5 && t < L && Math.hypot(v.x - d.x * t, v.y - d.y * t, v.z - d.z * t) < r;
  }, { origem: de });
};
export { tubo };

// ================================================================ ROXO VAZIO
export const purple = {
  gesto: (p, seg, ag) => (ag ? 'horizonte' : seg ? (est(p).azul ? 'roxo' : 'vermelho') : 'azul'),
  carregar(p, c, t) {
    const roxo = c.golpe === 'roxo';
    if (!c.pronto) {
      c.pronto = true; anim(p, roxo ? 'erguer' : 'carregar'); som(p.dimension, roxo ? 'gravidade' : 'vermelho', p.location, roxo ? .8 : .35, roxo ? 1.2 : .7);
      c.ents.push(vfx(p.dimension, 'orbe', mao(p, 2), { cor: 2, escala: .3, dur: SEM_FIM }));
      if (roxo) { const a = est(p).azul; if (a) { a.preso = true; c.azul = a; } }
    }
    const q = mao(p, roxo ? 3 : 1.8, 0), n = c.n, d = p.getViewDirection(), l = norm({ x: d.z, y: 0, z: -d.x });
    if (roxo) {   // azul e vermelho se aproximam até virar roxo
      const k = Math.max(0, 1.7 - t / 26);
      mover(c.ents[0], add(q, l, k)); if (c.azul?.e) { mover(c.azul.e, add(q, l, -k)); ajustar(c.azul.e, { escala: .45 + n * .15 }); }
      ajustar(c.ents[0], { escala: .45 + n * .15 });
      if (k <= .05 && !c.fundiu) { c.fundiu = true; c.azul?.fim(); if (c.azul) c.azul = undefined; ajustar(c.ents[0], { cor: 0 }); part(p.dimension, 'flash', q, { tam: 5, cor: 0 }); som(p.dimension, 'nivel', q, 1, .6); }
      if (t % 6 < 2) part(p.dimension, 'convergir', q, { raio: 3, cor: c.fundiu ? 0 : 1 });
    } else { mover(c.ents[0], q); ajustar(c.ents[0], { escala: .22 + n * .14 }); if (t % 6 < 2) part(p.dimension, 'convergir', q, { raio: 1.6, cor: 2 }); }
  },
  cancelar(p, c) { c.azul?.fim(); },
  golpes: {
    // esfera que voa, para no ar e puxa tudo
    azul(p) {
      const dim = p.dimension, s = est(p); s.azul?.fim();
      const de = mao(p), alvo = mira(p, 24).pos, L = dist(de, alvo), d = norm(sub(alvo, de));
      anim(p, 'gesto'); som(dim, 'azul', de);
      const e = vfx(dim, 'orbe', de, { cor: 1, escala: .55, dur: SEM_FIM, fixo: true }), A = { e, preso: false, fim() { if (A.id === undefined) return; system.clearRun(A.id); A.id = undefined; encerrar(e, 6); if (s.azul === A) s.azul = undefined; }, id: /** @type {number|undefined} */ (undefined) };
      s.azul = A; let t = 0, x = 0;
      A.id = system.runInterval(() => {
        t += 2;
        if (!p.isValid || !e?.isValid || p.dimension.id !== dim.id || (t > 160 && !A.preso) || t > 600) return A.fim();
        if (!A.preso && x < L) { x = Math.min(L, x + 2.6); mover(e, add(de, d, x)); }
        const o = e.location;
        if (t % 6 === 0) part(dim, 'convergir', o, { raio: 4, cor: 1 });
        if (A.preso) return;
        for (const a of emRaio(dim, o, 9, p, 24)) { if (dist(corpo(a), o) > 1.4) puxar(a, o, 1); if (t % 10 === 0 && dist(corpo(a), o) < 4) ferir(a, p, 5, .01); }
      }, 2);
    },
    // empurra tudo para longe
    vermelho(p, n) {
      const k = [.7, 1, 1.3, 1.6][n];
      anim(p, 'gesto'); som(p.dimension, 'vermelho', p.location, 1, 1.1 - n * .08);
      projetil(p, 'orbe', { cor: 2, escala: .3 + n * .14, vel: 2.6, alc: 40, raio: 1.6, noCaminho: q => part(p.dimension, 'rastro', q, { cor: 2 }),
        fim: q => estouro(p, q, { cor: 2, raio: 4.5 + n * 1.2, dano: 26 * k, forca: 1.9, cratera: 2 + n * .8, som: 'vermelho' }) });
    },
    // a fusão: atravessa e apaga o que encontrar
    roxo(p, n, c) {
      const dim = p.dimension, i = Math.max(0, n - 1), R = 1.7 + i * .8, alc = 46 + i * 10, d = p.getViewDirection(), de = mao(p, 3, 0);
      c?.azul?.fim(); est(p).azul?.fim();
      anim(p, 'arremesso'); som(dim, 'roxo', de); tremer(dim, de, 40, .5, 1); part(dim, 'flash', de, { tam: 7, cor: 0 }); empurrar(p, -d.x, -d.z, .8, .15); est(p).semQueda = agora() + 60;
      const L = Math.min(alc, livre(dim, de, d, alc) + 14 + i * 6);
      tubo(dim, de, d, L, R);
      const v = projetil(p, 'orbe', { de, dir: d, cor: 0, escala: R * .72, vel: 1.9, alc: L, raio: R + 1.6, atravessa: true,
        noCaminho: (q, j) => { if (j % 2 === 0) { part(dim, 'estilhaco', q, { cor: 0 }); part(dim, 'rastro', q, { cor: 0 }); } if (j % 5 === 0) { raio3(dim, q, R); tremer(dim, q, 18, .25, .3); } },
        acertou: e => { golpe(dim, corpo(e), 3.4, 0); ferir(e, p, [60, 90, 140][i], .1); },
        fim: q => estouro(p, q, { cor: 0, raio: [6, 9, 13][i], dano: [50, 70, 110][i], forca: 1.3, cratera: [3.5, 5.5, 8][i], pct: .08 }) });
      return !!v || undefined;
    },
    horizonte: p => dominio(p, 'horizonte'),
  },
};
function raio3(dim, q, R) { const a = rnd(0, 6.283); vfx(dim, 'raio', q, { cor: 0, yaw: a * 57.3, pitch: rnd(-60, 60), dist: R * 2.4, escala: .7, dur: .25 }); }

// ================================================================ SANTUÁRIO CARMESIM
export const shrine = {
  gesto: (p, seg, ag) => (ag ? (seg ? 'mundo' : 'santuario') : seg ? 'retalhar' : 'rasgo'),
  carregar(p, c, t) {
    if (!c.pronto) { c.pronto = true; anim(p, c.golpe === 'mundo' ? 'erguer' : 'carregar'); som(p.dimension, 'carga', p.location, .7, .7); }
    if (t % 6 < 2) part(p.dimension, 'convergir', add(p.location, { x: 0, y: c.golpe === 'mundo' ? 2.8 : 1.2, z: 0 }), { raio: 2 + c.n * .7, cor: 2 });
    if (c.golpe === 'mundo') lentidao(p, 8, 4);
  },
  golpes: {
    rasgo(p) { anim(p, 'horizontal'); onda(p, { cor: 2, mirada: true, alc: 26, vel: 2.6, larg: 2, escala: .55, roll: rnd(-35, 35), dano: 20, corte: 0, tom: 1.15 }); },
    // rajada de cortes em quem estiver na frente
    retalhar(p, n) {
      const dim = p.dimension, m = mira(p, 14), c = m.pos, R = 4 + n * .8, k = 6 + n * 2;
      anim(p, 'rajada'); vfx(dim, 'milcortes', c, { cor: 2, escala: R / 4.5, dur: k * 3 / 20 + .4 });
      repetir(k, 3, i => {
        som(dim, 'corte', c, .8, rnd(.9, 1.4)); if (i % 3 === 0) tremer(dim, c, 14, .2, .2);
        for (const e of emRaio(dim, c, R, p, 14)) { golpe(dim, add(corpo(e), { x: rnd(-.5, .5), y: rnd(-.6, .7), z: rnd(-.5, .5) }), rnd(1.8, 3.2), 2); somar(e, p, 6 + n * 1.5, .012); lentidao(e, 10, 4); }
        if (i % 2 === 0) part(dim, 'rachadura', { x: c.x + rnd(-R, R) * .6, y: pisoEm(dim, c.x, c.y, c.z, 6) + .06, z: c.z + rnd(-R, R) * .6 }, { tam: 1.6, vida: 3, cor: 2 });
      }, () => { impacto(dim, c, 2.4, 2); for (const e of emRaio(dim, c, R, p, 14)) somar(e, p, 14 + n * 6, .04); });
    },
    santuario: p => dominio(p, 'santuario'),
    // o corte que parte o mundo ao meio
    mundo(p, n) {
      const dim = p.dimension, l = p.location, f = frente(p.getRotation().y), alc = 40 + n * 8, dano = [50, 70, 95, 120][n], esc = 2 + n * .5;
      anim(p, 'vertical'); lentidao(p, 16, 9);
      if (n >= 2) cinema(p, [{ t: 0, de: add(add(l, f, -7), { x: 0, y: 4.5, z: 0 }), para: add(add(l, f, 14), { x: 0, y: 4, z: 0 }) }], 34);
      depois(8, () => {
        if (!p.isValid) return;
        clarao(p, [1, .1, .1], 0, .03, .25); tremer(dim, l, 60, .9, .9); som(dim, 'fenda', l, 1, .8);
        for (let i = 1; i <= 3; i++) vfx(dim, 'fenda', add(add(l, f, i * alc / 3.4), { x: 0, y: 6 + i, z: 0 }), { cor: 2, escala: .8 + i * .3, yaw: yawDe(f) + 90, roll: 90, dur: 2.6 });
        onda(p, { cor: 2, alc, vel: 3, larg: 3.2 + n * .4, escala: esc, roll: 90, dano, pct: .14, corte: 4 + n * 2, fenda: 1 + n * .25, forca: 1, marca: true, tom: .6 });
      });
    },
  },
};

// ================================================================ FUGA (arco de fogo)
export const fuga = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const o = olhar(p);
    if (!c.pronto) { c.pronto = true; anim(p, 'arco'); som(p.dimension, 'arco', p.location, .9); c.ents.push(vfx(p.dimension, 'arco', mao(p, 1.1, -.2), { cor: 4, escala: .8, dur: SEM_FIM, ...o })); }
    mover(c.ents[0], mao(p, 1.1, -.2)); ajustar(c.ents[0], { ...o, escala: .8 + c.n * .12 });
    if (t % 4 < 2) part(p.dimension, 'fagulha', mao(p, 1.4), { tam: .6 + c.n * .2, cor: 4 });
    lentidao(p, 8, 1);
  },
  golpes: {
    usar(p, n) {
      const dim = p.dimension, R = [3.5, 5, 7, 10][n], dano = [18, 34, 62, 110][n];
      anim(p, 'gesto'); som(dim, 'fogo', p.location, .8, 1.3);
      projetil(p, 'flecha', { cor: 4, escala: .7 + n * .25, vel: 3.4, alc: 70, raio: 1.5, noCaminho: q => part(dim, 'fagulha', q, { tam: .5, cor: 4 }),
        fim: q => {
          estouro(p, q, { cor: 4, raio: R, dano, forca: .9, cratera: [1.5, 2.5, 4, 6][n], som: 'fogo', pct: .08, extra: e => queimar(e, 6 + n * 2) });
          part(dim, 'fumaca', q, { tam: 1.6 + n * .5, cor: 4 });
          const k = Math.min(leve(p) ? 4 : 8, 2 + n * 2);
          for (let i = 0; i < k; i++) { const a = i / k * 6.283, r = R * rnd(.35, .8), l = add(q, { x: Math.cos(a) * r, y: 0, z: Math.sin(a) * r }); l.y = pisoEm(dim, l.x, q.y, l.z, 6); depois(2 + i, () => vfx(dim, 'labareda', l, { cor: 4, escala: rnd(.6, 1) + n * .15, dur: 2.4 + n * .5 })); }
          // o chão segue queimando
          repetir(4 + n, 11, () => { if (!p.isValid) return false; for (const e of emRaio(dim, q, R * .85, p, 16)) { ferir(e, p, 5 + n * 2, .01); queimar(e, 3); } });
        } });
    },
  },
};

// ================================================================ DOMÍNIO DE GELO
export const ice = {
  gesto: (p, seg, ag) => (ag ? (seg ? 'domo' : 'corte') : seg ? 'aura' : 'lanca'),
  carregar(p, c, t) {
    if (!c.pronto) { c.pronto = true; anim(p, 'tensao'); som(p.dimension, 'gelo', p.location, .6, 1.3); }
    if (t % 6 < 2) { part(p.dimension, 'flocos', add(p.location, { x: 0, y: 1, z: 0 }), { tam: 1.4 + c.n * .6, cor: 3 }); part(p.dimension, 'convergir', corpo(p), { raio: 2.4 + c.n * .6, cor: 3 }); }
  },
  golpes: {
    lanca(p) {
      const dim = p.dimension; anim(p, 'gesto'); som(dim, 'gelo', p.location, .7, 1.4);
      projetil(p, 'lanca', { cor: 3, escala: .7, vel: 3, alc: 44, raio: 1.3, noCaminho: q => part(dim, 'rastro', q, { cor: 3 }),
        fim: (q, a) => { impacto(dim, q, 1.2, 3); som(dim, 'quebra', q, .8); part(dim, 'flocos', q, { tam: 1, cor: 3 }); for (const e of emRaio(dim, q, 2.2, p, 6)) { ferir(e, p, e === a || e.id === a?.id ? 18 : 10, .03); congelar(e, 50); } if (!a) vfx(dim, 'cristais', { ...q, y: pisoEm(dim, q.x, q.y, q.z, 3) }, { cor: 3, escala: .6, dur: 2.5 }); } });
    },
    aura(p, n) {
      const dim = p.dimension, l = { ...p.location }, R = 8 + n * 2;
      anim(p, 'cravar'); 
      depois(10, () => {
        if (!p.isValid) return;
        som(dim, 'gelo', l); tremer(dim, l, 24, .4, .5); part(dim, 'anel', add(l, { x: 0, y: .15, z: 0 }), { raio: R, vida: .8, cor: 3 }); part(dim, 'rachadura', add(l, { x: 0, y: .07, z: 0 }), { tam: R * .5, vida: 5, cor: 3 });
        const k = leve(p) ? 6 : 10;
        for (let i = 0; i < k; i++) { const a = i / k * 6.283 + rnd(-.2, .2), r = R * rnd(.45, .9), q = add(l, { x: Math.cos(a) * r, y: 0, z: Math.sin(a) * r }); q.y = pisoEm(dim, q.x, l.y, q.z, 6); depois(1 + r * .6, () => vfx(dim, 'cristais', q, { cor: 3, escala: rnd(.7, 1.3), yaw: rnd(-180, 180), dur: 4 })); }
        for (const e of emRaio(dim, l, R, p)) { ferir(e, p, 14 + n * 4, .04); congelar(e, 80 + n * 20); }
      });
    },
    corte(p) {
      const dim = p.dimension, f = frente(p.getRotation().y); anim(p, 'horizontal');
      onda(p, { cor: 3, alc: 26, vel: 2, larg: 3.2, escala: 1.1, roll: 0, dano: 22, som: 'gelo', tom: 1.1, acertou: e => congelar(e, 50),
        noCaminho: (q, i) => { if (i % 3 === 1) { const l = add(q, { x: f.z, y: 0, z: -f.x }, rnd(-2, 2)); l.y = pisoEm(dim, l.x, q.y, l.z, 5); vfx(dim, 'cristais', l, { cor: 3, escala: rnd(.5, .9), yaw: rnd(-180, 180), dur: 2.6 }); } } });
    },
    domo: p => dominio(p, 'gelo'),
  },
};

// ================================================================ CAMINHO ESPACIAL
const PONTE = 'minecraft:light_blue_stained_glass';
export const path = {
  gesto: (p, seg, ag) => (ag ? 'ponte' : 'caminho'),
  golpes: {
    /** Abre um túnel na montanha mirada. A pedra volta sozinha quando ninguém estiver dentro. */
    caminho(p) {
      const dim = p.dimension, o = p.getHeadLocation(), f = frente(p.getRotation().y);
      if (cfgMundo().terreno === 'protegido') { dizer(p, '§eO Caminho precisa mexer no terreno, e o mundo está no modo Protegido'); return false; }
      const L = livre(dim, o, p.getViewDirection(), 12);
      if (L >= 12) { dizer(p, '§7Chegue perto e mire numa parede ou montanha'); return false; }
      const y0 = Math.floor(p.location.y + .1), a = add({ ...p.location, y: y0 }, f, Math.max(.5, L * .6)), lado = { x: f.z, y: 0, z: -f.x };
      // até onde a montanha vai (no máximo 40 blocos)
      let fim = 0, vazio = 0;
      for (let i = 1; i <= 40; i++) { const q = add(a, f, i); let b; try { b = dim.getBlock({ x: Math.floor(q.x), y: y0 + 1, z: Math.floor(q.z) }); } catch { break; } if (!b) break; if (solido(b)) { fim = i; vazio = 0; } else if (fim && ++vazio > 2) break; }
      if (!fim) { dizer(p, '§7Nada para atravessar aqui'); return false; }
      const q0 = chao(add(a, f, 1));
      if (!mexivel(dim, { x: q0.x, y: y0 + 1, z: q0.z })) { dizer(p, '§eTem construção aqui: o Caminho só atravessa natureza'); return false; }
      const b = add(a, f, fim + 2), R = 2.2;
      anim(p, 'gesto'); som(dim, 'caminho', p.location); tremer(dim, a, 24, .3, 1);
      escavar(dim, { x: Math.floor(Math.min(a.x, b.x) - 3), y: y0, z: Math.floor(Math.min(a.z, b.z) - 3) }, { x: Math.floor(Math.max(a.x, b.x) + 3), y: y0 + 4, z: Math.floor(Math.max(a.z, b.z) + 3) }, (x, y, z) => {
        const vx = x + .5 - a.x, vz = z + .5 - a.z, t = vx * f.x + vz * f.z, s = Math.abs(vx * lado.x + vz * lado.z);
        return t > -1.5 && t < fim + 2 && s < R - Math.max(0, y - y0 - 2) * .8;
      }, { origem: a, juntoDe: emprestimo(dim, 300, true) });
      const yaw = yawDe(f);
      vfx(dim, 'portal', add(a, { x: 0, y: 2.2, z: 0 }), { cor: 1, escala: .85, yaw, dur: 3 });
      depois(8, () => vfx(dim, 'portal', add(b, { x: 0, y: 2.2, z: 0 }), { cor: 1, escala: .85, yaw, dur: 3 }));
      tente(() => p.addEffect('speed', 160, { amplifier: 2, showParticles: false }));
      dizer(p, `§bCaminho aberto: ${fim} blocos`, 40);
    },
    /** Ponte de luz: some depois, quando ninguém estiver em cima. */
    ponte(p) {
      const dim = p.dimension, f = frente(p.getRotation().y), lado = { x: f.z, y: 0, z: -f.x }, y = Math.floor(p.location.y - .4), de = p.location, H = dim.heightRange;
      if (y <= H.min || y >= H.max) return false;
      const perm = BlockPermutation.resolve(PONTE), ar = BlockPermutation.resolve('minecraft:air'), emp = emprestimo(dim, 420, true), ja = new Set();
      anim(p, 'gesto'); som(dim, 'caminho', de, 1, 1.2);
      repetir(27, 1, i => {
        const c = add(de, f, i);
        for (let k = -1.5; k <= 1.5; k += .5) {
          const q = chao(add({ ...c, y }, lado, k)), id = q.x + ',' + q.z;
          if (ja.has(id)) continue;
          ja.add(id);
          const b = dim.getBlock(q);
          if (b?.isAir) { b.setPermutation(perm); emp.itens.push([q, ar, PONTE]); }
        }
        if (i % 3 === 0) part(dim, 'anel', { x: c.x, y: y + 1.1, z: c.z }, { raio: 2, vida: .6, cor: 1 });
      }, () => emp.gravar());
    },
  },
};
