import { world, system, BlockPermutation } from '@minecraft/server';
import { TOM_TERRA, cfgMundo, leve } from './config.js';
import { add, sub, norm, dist, frente, rnd, depois, repetir, pisoEm, chao, yawDe, pitchDe, avisar } from './util.js';
import { vfx, apagar, encerrar, mover, ajustar, part, som, golpe, tremer, anim, SEM_FIM } from './efeitos.js';
import { emRaio, corpo, empurrar, ferir } from './alvos.js';
import { cratera, tema } from './terreno.js';
import { emprestimo } from './emprestimo.js';

import { est, agora, dizer, recarregar } from './estado.js';
import { mira, mao, olhar, livre, projetil, estouro, somar, lentidao } from './base.js';
import { tubo } from './feiticaria.js';

// ================================================================ CHUVA DE ESPADAS
/** lugar da espada i de n: leque atrás e acima do jogador */
function vaga(p, i, n) {
  const f = frente(p.getRotation().y), l = { x: -f.z, y: 0, z: f.x }, fila = Math.floor(i / 6), k = Math.min(6, n - fila * 6), a = k > 1 ? (i % 6) / (k - 1) * 2 - 1 : 0;
  return add(add(add(p.location, f, -1.1 - fila * .7), l, a * (2.6 + fila * .8)), { x: 0, y: 3 + fila * 1.2 + (1 - a * a) * 1.1, z: 0 });
}
const espada = (p, i, n) => vfx(p.dimension, 'espada', vaga(p, i, n), { cor: 6, escala: .3, ...olhar(p), roll: i * 24, dur: SEM_FIM });
export const swords = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension, n = c.n;
    if (!c.pronto) { c.pronto = true; anim(p, 'erguer'); }
    const quer = Math.min([4, 8, 12, 18][n], leve(p) ? 8 : 18);
    if (c.ents.length < quer) { c.ents.push(espada(p, c.ents.length, quer)); if (c.ents.length % 2) som(dim, 'espada', p.location, .5, rnd(.9, 1.3)); }
    const o = olhar(p); c.ents.forEach((e, i) => { mover(e, vaga(p, i, c.ents.length)); if (t % 6 < 2) ajustar(e, o); });
  },
  golpes: {
    usar(p, n, c) {
      const dim = p.dimension, m = mira(p, 48), ents = c?.ents.length ? c.ents.splice(0) : [0, 1, 2, 3].map(i => espada(p, i, 4));
      // no modo leve são menos espadas na tela, com mais dano cada uma
      const dano = [7, 9, 11, 13][n] * Math.max(1, [4, 8, 12, 18][n] / ents.length);
      anim(p, 'arremesso');
      const al = emRaio(dim, m.pos, 6 + n * 1.5, p, 20);
      ents.forEach((e, i) => depois(3 + i * 2, () => {
        if (!e?.isValid || !p.isValid) return apagar(e);
        const vivos = al.filter(a => a.isValid), a = vivos[i % (vivos.length || 1)];
        const q = a ? corpo(a) : add(m.pos, { x: rnd(-2.5, 2.5), y: 0, z: rnd(-2.5, 2.5) }), o = e.location, d = sub(q, o), L = dist(q, o);
        ajustar(e, { yaw: yawDe(d), pitch: pitchDe(d), dist: Math.min(200, L), var: 1 }); som(dim, 'espada', o, .6, rnd(1.1, 1.5));
        depois(6, () => {
          som(dim, 'lamina', q, .55, rnd(.9, 1.3)); part(dim, 'impacto', q, { tam: 1, cor: 6 }); part(dim, 'anel', q, { raio: 1.8, vida: .35, cor: 6 }); part(dim, 'rachadura', { x: q.x, y: pisoEm(dim, q.x, q.y, q.z, 4) + .06, z: q.z }, { tam: 1.2, vida: 3, cor: 6 });
          if (p.isValid) for (const v of emRaio(dim, q, 2.2, p, 8)) { golpe(dim, corpo(v), 2.2, 6); somar(v, p, v.id === a?.id ? dano : dano * .5, .02); }
          if (i % 4 === 0) tremer(dim, q, 14, .18, .2);
        });
        depois(24, () => encerrar(e, 6));
      }));
    },
  },
};

// ================================================================ BROCA DE TERRA
export const drill = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension, o = olhar(p), q = mao(p, 2.6 + c.n * .3, 0);
    if (!c.pronto) { c.pronto = true; c.tema = tema(dim, p.location); anim(p, 'carregar'); som(dim, 'broca', p.location, .6, .8); c.ents.push(vfx(dim, 'broca', q, { cor: c.tema, escala: .25, dur: SEM_FIM, ...o })); }
    mover(c.ents[0], q); ajustar(c.ents[0], { ...o, escala: .28 + c.n * .17 });
    if (t % 6 < 2) { part(dim, 'cascalho', q, { tam: .8, cor: TOM_TERRA[c.tema] }); part(dim, 'poeira', p.location, { x: 1.4, z: 1.4, cor: TOM_TERRA[c.tema] }); }
    if (t % 42 === 40) som(dim, 'broca', p.location, .6, .9 + c.n * .1);
    lentidao(p, 8, 1);
  },
  golpes: {
    usar(p, n, c) {
      const dim = p.dimension, tm = c?.tema ?? tema(dim, p.location), de = mao(p, 2.4, 0), d = p.getViewDirection(), R = 1.1 + n * .45, alc = 18 + n * 8;
      // vai até onde a mira bate e perfura mais um tanto
      const L = Math.min(alc + 10, livre(dim, de, d, alc) + 7 + n * 4);
      anim(p, 'arremesso'); som(dim, 'broca', de, 1, 1.1); tubo(dim, de, d, L, R);
      projetil(p, 'broca', { de, dir: d, cor: tm, escala: .3 + n * .17, vel: 1.5, alc: L, raio: R + 1.3, atravessa: true,
        noCaminho: (q, i) => { if (i % 2 === 0) { part(dim, 'cascalho', q, { tam: R, cor: TOM_TERRA[tm] }); part(dim, 'poeira', q, { x: R, z: R, cor: TOM_TERRA[tm] }); } if (i % 6 === 0) tremer(dim, q, 18, .3, .4); },
        acertou: (e, v) => { ferir(e, p, [18, 30, 50, 80][n], .06); golpe(dim, corpo(e), 2.4, 6); empurrar(e, v.x, v.z, 1.8, .5); },
        fim: q => estouro(p, q, { cor: 6, raio: 3 + n, dano: 14 + n * 8, cratera: 1.4 + n * .7, som: 'rocha', terra: tm, modelo: 0 }) });
    },
  },
};

// ================================================================ CANHÃO DE PEDRA
export const cannon = {
  gesto: () => 'usar',
  carregar(p, c, t) {
    const dim = p.dimension, q = mao(p, 2 + c.n * .35, .9 + c.n * .3);
    if (!c.pronto) { c.pronto = true; c.tema = tema(dim, p.location); anim(p, 'erguer'); som(dim, 'rocha', p.location, .7, .8); c.ents.push(vfx(dim, 'rocha', q, { cor: c.tema, escala: .2, dur: SEM_FIM })); }
    c.q = q; mover(c.ents[0], q); ajustar(c.ents[0], { escala: .25 + c.n * .24 });
    if (c.som !== c.n) { c.som = c.n; if (c.n) som(dim, 'rocha', p.location, .7, .8 + c.n * .1); }
    if (t % 6 < 2) { part(dim, 'cascalho', add(p.location, { x: rnd(-1.5, 1.5), y: .3, z: rnd(-1.5, 1.5) }), { tam: .5, cor: TOM_TERRA[c.tema] }); part(dim, 'poeira', p.location, { x: 1.2, z: 1.2, cor: TOM_TERRA[c.tema] }); }
    lentidao(p, 8, 1);
  },
  golpes: {
    usar(p, n, c) {
      const dim = p.dimension, tm = c?.tema ?? tema(dim, p.location), de = c?.q ?? mao(p, 1.8, .6), alvo = mira(p, 60).pos, d = norm(sub(alvo, de));
      anim(p, 'arremesso'); som(dim, 'explosao', de, .6, 1.6); part(dim, 'anel', de, { raio: 2.4, vida: .4, cor: TOM_TERRA[tm] }); tremer(dim, de, 12, .3, .3); empurrar(p, -d.x, -d.z, .4, .08);
      projetil(p, 'rocha', { de, dir: d, cor: tm, escala: .3 + n * .24, vel: 2.8, alc: Math.min(64, dist(de, alvo) + 4), raio: 1.3 + n * .3, noCaminho: q => part(dim, 'cascalho', q, { tam: .5, cor: TOM_TERRA[tm] }),
        fim: q => { estouro(p, q, { cor: 6, raio: 3.5 + n * 1.1, dano: [18, 32, 58, 98][n], forca: 1.8, cratera: 1.8 + n * 1.2, som: 'rocha', terra: tm, modelo: .7, pct: .07 }); part(dim, 'poeira', q, { x: 3, z: 3, cor: TOM_TERRA[tm] }); part(dim, 'fumaca', q, { tam: 1.4 + n * .3, cor: TOM_TERRA[tm] }); } });
    },
  },
};

// ================================================================ DOMÍNIO DOS BLOCOS
const CHEIO = 14;
function largarBlocos(p) { const s = est(p), b = s.blocos; if (!b) return; s.blocos = undefined; encerrar(b.e, 8); }
function gastar(p, k) { const b = est(p).blocos; if (!b) return 0; const q = Math.min(k, b.n); b.n -= q; ajustar(b.e, { var: b.n }); if (b.n <= 0) largarBlocos(p); return q; }
function atirarUm(p, b, d, de) {
  const dim = p.dimension;
  projetil(p, 'bloco', { de, dir: d, cor: b.tema, escala: .8, vel: 2.8, alc: 48, raio: 1.3, noCaminho: q => part(dim, 'rastro', q, { cor: 8 }),
    fim: q => { part(dim, 'cascalho', q, { tam: .8, cor: TOM_TERRA[b.tema] }); part(dim, 'impacto', q, { tam: .7, cor: 8 }); som(dim, 'rocha', q, .6, rnd(1.1, 1.5)); for (const e of emRaio(dim, q, 2, p, 5)) { somar(e, p, 13, .02); empurrar(e, d.x, d.z, .9, .25); } } });
}
export const dominion = {
  gesto: (p, seg, ag) => (est(p).blocos ? (ag ? 'rajada' : 'atirar') : 'juntar'),
  golpes: {
    juntar(p) {
      const dim = p.dimension, s = est(p), l = p.location, tm = tema(dim, l), q = add(l, frente(p.getRotation().y), 4); q.y = pisoEm(dim, q.x, l.y, q.z, 6);
      anim(p, 'tensao'); som(dim, 'rocha', l); tremer(dim, l, 12, .25, .5);
      cratera(dim, q, 1.9, { volta: 400 }); part(dim, 'cascalho', q, { tam: 1.4, cor: TOM_TERRA[tm] }); part(dim, 'poeira', q, { x: 1.6, z: 1.6, cor: TOM_TERRA[tm] });
      s.blocos = { n: CHEIO, tema: tm, e: vfx(dim, 'orbita', l, { cor: tm, var: CHEIO, dur: SEM_FIM, fixo: true }), ate: agora() + 1800, dim: dim.id };
      dizer(p, '§aUse para atirar §8|§a agachado e segure: rajada §8|§a pule 2x: asas', 60);
    },
    atirar(p) {
      const b = est(p).blocos; if (!b) return false;
      anim(p, 'gesto'); som(p.dimension, 'asas', p.location, .5, 1.6); atirarUm(p, b, p.getViewDirection(), mao(p, 1.4)); gastar(p, 1);
    },
    rajada(p) {
      const b = est(p).blocos; if (!b) return false;
      const n = b.n, m = mira(p, 40).pos; anim(p, 'arremesso'); som(p.dimension, 'rocha', p.location); largarBlocos(p);
      repetir(Math.ceil(n / 2), 2, () => { if (!p.isValid) return false; for (const s of [-1, 1]) { const f = frente(p.getRotation().y), de = add(add(p.location, { x: f.z, y: 0, z: -f.x }, s * rnd(1, 2.2)), { x: 0, y: rnd(1.4, 3.2), z: 0 }); atirarUm(p, b, norm(sub(add(m, { x: rnd(-1.4, 1.4), y: rnd(-.6, .8), z: rnd(-1.4, 1.4) }), de)), de); } });
    },
    asas(p) {
      const s = est(p), b = s.blocos; if (!b) return false;
      const dim = p.dimension; anim(p, 'voo'); som(dim, 'asas', p.location);
      s.asas = { e: vfx(dim, 'asas', p.location, { cor: b.tema, yaw: p.getRotation().y, dur: SEM_FIM, fixo: true }), t0: agora(), dim: dim.id };
      gastar(p, 6); empurrar(p, 0, 0, 0, .8); dizer(p, '§aAsas: olhe para onde quer ir §8|§a agache para descer', 50);
    },
    pilar(p) {
      const b = est(p).blocos, dim = p.dimension, l = chao(p.location); if (!b) return false;
      if (cfgMundo().terreno === 'protegido') { dizer(p, '§eO mundo está no modo Protegido'); return false; }
      const TIPO = ['minecraft:cobblestone', 'minecraft:sandstone', 'minecraft:netherrack', 'minecraft:end_stone', 'minecraft:packed_ice', 'minecraft:cobbled_deepslate'][b.tema];
      const perm = BlockPermutation.resolve(TIPO), ar = BlockPermutation.resolve('minecraft:air'), emp = emprestimo(dim, 300, true), livreAte = [];
      for (let y = 0; y < 11; y++) { let ok = true; for (const [x, z] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = dim.getBlock({ x: l.x + x, y: l.y + y, z: l.z + z }); if (!q?.isAir) { if (!x && !z) ok = false; } else if (y < 9) livreAte.push([y, { x: l.x + x, y: l.y + y, z: l.z + z }]); } if (!ok) { if (y < 4) { dizer(p, '§7Sem espaço para o pilar'); return false; } livreAte.splice(0, livreAte.length, ...livreAte.filter(k => k[0] < y - 2)); break; } }
      const H = livreAte.reduce((m, k) => Math.max(m, k[0]), 0) + 1;
      pararAsas(p); gastar(p, 5); est(p).semQueda = agora() + 160; som(dim, 'rocha', l); tremer(dim, l, 14, .35, .6); part(dim, 'poeira', l, { x: 1.6, z: 1.6, cor: TOM_TERRA[b.tema] });
      repetir(H, 1, y => {
        if (p.isValid) p.teleport({ x: l.x + .5, y: l.y + y + 1.05, z: l.z + .5 });
        for (const [k, q] of livreAte) if (k === y) { const bl = dim.getBlock(q); if (bl?.isAir) { bl.setPermutation(perm); emp.itens.push([q, ar, TIPO]); } }
        for (const e of emRaio(dim, { x: l.x + .5, y: l.y + y, z: l.z + .5 }, 3.2, p, 8)) if (y % 4 === 0) { const v = norm(sub(e.location, l)); somar(e, p, 10, .02); empurrar(e, v.x, v.z, 1, .7); }
      }, () => emp.gravar());
    },
  },
};
export function pararAsas(p, s = est(p)) { const a = s.asas; if (!a) return; s.asas = undefined; apagar(a.e); s.semQueda = agora() + 100; if (p.isValid) recarregar(p, 'dominion:asas', 6); }
export function soltarTudo(p, s) { if (s.blocos) { apagar(s.blocos.e); s.blocos = undefined; } if (s.asas) { apagar(s.asas.e); s.asas = undefined; } s.azul?.fim(); }

/** Blocos que orbitam e voo com asas, a cada tick. */
export function iniciarArsenal() {
  system.runInterval(() => {
    const t = agora();
    for (const p of world.getAllPlayers()) {
      try {
        const s = est(p), b = s.blocos, a = s.asas;
        if (b) {
          if (!p.isValid || p.dimension.id !== b.dim || t > b.ate) { largarBlocos(p); if (t > b.ate) dizer(p, '§7Os blocos se soltaram'); } else mover(b.e, p.location);
        }
        if (!a) continue;
        const v = p.getVelocity(), T = t - a.t0;
        if (p.dimension.id !== a.dim || T > 400 || (T > 14 && p.isOnGround) || p.isInWater) { pararAsas(p); continue; }
        s.semQueda = t + 60;
        const d = p.getViewDirection();
        mover(a.e, p.location); if (t % 2 === 0) ajustar(a.e, { yaw: p.getRotation().y });
        // planeio: vai para onde o jogador olha, sem travar o corpo no ar
        const vel = p.isSneaking ? .25 : .85, alvo = { x: d.x * vel, y: p.isSneaking ? -.45 : d.y * vel + .06, z: d.z * vel };
        p.applyImpulse({ x: (alvo.x - v.x) * .22, y: (alvo.y - v.y) * .3 + .06, z: (alvo.z - v.z) * .22 });
        if (T % 12 === 0) som(p.dimension, 'asas', p.location, .5, rnd(.9, 1.1));
        if (T % 4 === 0) part(p.dimension, 'rastro', p.location, { cor: 8 });
      } catch (e) { avisar(e); }
    }
  }, 1);
}
