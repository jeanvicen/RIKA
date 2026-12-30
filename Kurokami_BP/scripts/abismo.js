import { world, system } from '@minecraft/server';
import { ABISMO, NS } from './config.js';
import { depois, tente, avisar, rnd, dist } from './util.js';
import { neblina, semNeblina, part, som, clarao, golpe, vfx, SEM_FIM } from './efeitos.js';
import { desintegrar, corpo } from './alvos.js';
import { dizer } from './estado.js';

const Y = 80, R = 22;
let registrada = false, pronta = false;
export function registrarAbismo() {
  system.beforeEvents.startup.subscribe(ev => {
    try { ev.dimensionRegistry.registerCustomDimension(ABISMO); registrada = true; } catch (e) { avisar(e); }
  });
}
function dimensao() { if (!registrada) return undefined; try { return world.getDimension(ABISMO); } catch (e) { avisar(e); return undefined; } }

/** Garante área carregada e a arena montada (só na primeira vez). */
let preparo;
export function prepararAbismo() {
  const d = dimensao();
  if (!d) return Promise.resolve(undefined);
  return preparo ??= (async () => {
    try {
      const T = world.tickingAreaManager, id = 'kurokami_abismo';
      if (!T.hasTickingArea(id)) await T.createTickingArea(id, { dimension: d, from: { x: -R - 4, y: Y - 8, z: -R - 4 }, to: { x: R + 4, y: Y + 8, z: R + 4 } });
      if (!world.getDynamicProperty(NS + ':abismo1')) await montar(d);
      pronta = true; return d;
    } catch (e) { avisar(e); preparo = undefined; return undefined; }
  })();
}
function montar(d) {
  return new Promise(ok => system.runJob((function* () {
    const P = ['minecraft:obsidian', 'minecraft:obsidian', 'minecraft:crying_obsidian', 'minecraft:polished_blackstone', 'minecraft:blackstone'];
    const por = (x, y, z, t) => { try { d.setBlockType({ x, y, z }, t); } catch (e) { avisar(e); } };
    for (let x = -R; x <= R; x++) { for (let z = -R; z <= R; z++) {
      const r = Math.hypot(x, z); if (r > R) continue;
      const fundo = 1 + Math.floor((1 - r / R) * 5 + Math.random() * 1.6);
      for (let k = 0; k < fundo; k++) por(x, Y - 1 - k, z, k ? 'minecraft:blackstone' : (Math.abs(r - 9) < .6 || Math.abs(r - 18) < .6 ? 'minecraft:amethyst_block' : P[Math.floor(Math.random() * P.length)]));
    } yield; }
    for (let i = 0; i < 8; i++) { // pilares quebrados com luz
      const a = i / 8 * Math.PI * 2, x = Math.round(Math.cos(a) * 18), z = Math.round(Math.sin(a) * 18), h = 6 + (i * 5) % 7;
      for (let y = 0; y < h; y++) for (const [dx, dz] of [[0, 0], [1, 0], [0, 1], [1, 1]]) por(x + dx, Y + y, z + dz, y % 4 === 3 ? 'minecraft:crying_obsidian' : 'minecraft:polished_blackstone_bricks');
      por(x, Y + h, z, 'minecraft:pearlescent_froglight'); yield;
    }
    world.setDynamicProperty(NS + ':abismo1', true); ok(undefined);
  })()));
}

/** Leva um inimigo comum para o abismo, onde ele é consumido; o que ele derrubar volta para o dono. */
export function paraAbismo(e, dono) {
  const d = pronta ? dimensao() : undefined;
  if (!d) { prepararAbismo(); return desintegrar(e, dono); }
  const a = rnd(0, 6.283), r = rnd(2, 12);
  try { e.teleport({ x: Math.cos(a) * r, y: Y + 1, z: Math.sin(a) * r }, { dimension: d }); } catch (x) { avisar(x); return desintegrar(e, dono); }
  tente(() => e.addEffect('slowness', 200, { amplifier: 4, showParticles: false }));
  const id = e.id;
  depois(70, () => {
    const alvo = world.getEntity(id);
    if (!alvo?.isValid || alvo.dimension.id !== ABISMO) return;
    const l = { ...alvo.location }; golpe(d, corpo(alvo), 3); desintegrar(alvo, dono);
    depois(34, () => { if (!dono.isValid) return; for (const it of d.getEntities({ location: l, maxDistance: 6, type: 'minecraft:item' })) it.teleport(dono.location, { dimension: dono.dimension }); for (const it of d.getEntities({ location: l, maxDistance: 8, type: 'minecraft:xp_orb' })) it.teleport(dono.location, { dimension: dono.dimension }); });
  });
}

const VOLTA = NS + ':volta';
export async function irAbismo(p) {
  if (p.dimension.id === ABISMO) return voltar(p);
  dizer(p, '§5Abrindo passagem para o Abismo...');
  const d = await prepararAbismo();
  if (!p.isValid) return;
  if (!d) return dizer(p, '§cEste mundo não liberou a dimensão do Abismo');
  const l = p.location; p.setDynamicProperty(VOLTA, JSON.stringify({ x: l.x, y: l.y, z: l.z, d: p.dimension.id }));
  som(p.dimension, 'portal', l); clarao(p, [.05, 0, .1], .3, .5, .7);
  depois(8, () => { p.teleport({ x: .5, y: Y + .1, z: 10.5 }, { dimension: d, facingLocation: { x: 0, y: Y + 2, z: 0 } }); });
}
export function voltar(p) {
  let v; try { v = JSON.parse(String(p.getDynamicProperty(VOLTA))); } catch { /* sem registro */ }
  clarao(p, [.05, 0, .1], .3, .3, .6); som(p.dimension, 'passo', p.location);
  depois(8, () => {
    if (v) return p.teleport(v, { dimension: world.getDimension(v.d) });
    const s = world.getDefaultSpawnLocation(); const o = world.getDimension('overworld');
    p.teleport({ x: s.x + .5, y: Math.min(320, s.y > 300 ? 90 : s.y), z: s.z + .5 }, { dimension: o });
  });
}
export function iniciarAbismo() {
  let portal;
  system.runInterval(() => tente(() => {
    const d = dimensao(); if (!d) return;
    const ps = d.getPlayers(); if (!ps.length) { portal = undefined; return; }
    for (const p of ps) {
      if (p.location.y < Y - 24) p.teleport({ x: .5, y: Y + 1, z: 10.5 }, { dimension: d });
      part(d, 'brasas', { x: p.location.x, y: Y, z: p.location.z }, { raio: 12 });
      if (dist(p.location, { x: 0, y: Y, z: 0 }) < 2.2) { dizer(p, '§dVoltando...'); voltar(p); }
    }
    if (!portal?.isValid) portal = vfx(d, 'portal', { x: .5, y: Y + 3.4, z: .5 }, { escala: 1, dur: SEM_FIM, fixo: true });
  }), 20);
  world.afterEvents.playerDimensionChange.subscribe(ev => {
    if (ev.toDimension.id === ABISMO) depois(5, () => neblina(ev.player, 'abismo')); else if (ev.fromDimension.id === ABISMO) semNeblina(ev.player, 'abismo');
  });
}
