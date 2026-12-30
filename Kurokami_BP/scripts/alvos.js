import { world, system, Player } from '@minecraft/server';
import { cfg, cfgMundo, NS } from './config.js';
import { part, som, vfx } from './efeitos.js';
import { avisar, tente } from './util.js';

const CHEFES = new Set(['minecraft:ender_dragon', 'minecraft:wither', 'minecraft:warden', 'minecraft:elder_guardian']);
const NUNCA = new Set(['minecraft:item', 'minecraft:xp_orb', 'minecraft:armor_stand', 'minecraft:painting', 'minecraft:npc', 'minecraft:leash_knot', 'minecraft:ender_crystal', 'minecraft:villager_v2', 'minecraft:villager', 'minecraft:wandering_trader', 'minecraft:iron_golem', 'minecraft:snow_golem', 'minecraft:copper_golem', 'minecraft:allay']);
/** quem bateu no jogador vira alvo por 30 s mesmo não sendo monstro: Map<idAlvo, tick> */
export const bravos = new Map();

export function vida(e) { try { return /** @type {any} */ (e.getComponent('minecraft:health')); } catch { return undefined; } }
export function ehChefe(e) {
  if (CHEFES.has(e.typeId)) return true;
  if (e instanceof Player) return false;
  const h = vida(e); return !!h && h.effectiveMax >= 200;
}
export function ehAlvo(e, dono) {
  try {
    if (!e.isValid || e.id === dono.id || e.typeId.startsWith(NS + ':')) return false;
    if (e instanceof Player) return cfgMundo().pvp && !['Creative', 'Spectator'].includes(String(e.getGameMode()));
    if (NUNCA.has(e.typeId)) return false;
    const h = vida(e);
    if (!h || h.currentValue <= 0) return false;
    if (CHEFES.has(e.typeId)) return true;
    if (e.nameTag || e.hasComponent('minecraft:is_tamed')) return false;
    if (cfg(dono).alvos === 'todos') return true;
    return bravos.has(e.id) || e.matches({ families: ['monster'] });
  } catch (x) { avisar(x); return false; }
}
export function emRaio(dim, pos, r, dono, max = 40) {
  const out = [];
  try {
    for (const e of dim.getEntities({ location: pos, maxDistance: r, closest: 90, excludeFamilies: ['kurokami_vfx', 'inanimate'] })) {
      if (ehAlvo(e, dono)) out.push(e);
      if (out.length >= max) break;
    }
  } catch (x) { avisar(x); }
  return out;
}
/** Dano normal de poder. Em chefes, garante ao menos `pct` da vida máxima. */
export function ferir(e, dono, dano, pct = .02) {
  try {
    if (!e.isValid) return false;
    if (ehChefe(e)) dano = Math.max(dano, Math.min(vida(e).effectiveMax * pct, 400));
    return e.applyDamage(dano, { cause: /** @type {any} */ ('entityAttack'), ...(dono?.isValid ? { damagingEntity: dono } : {}) });
  } catch (x) { avisar(x); return false; }
}
export function corpo(e) { return { x: e.location.x, y: e.location.y + 1, z: e.location.z }; }

export function empurrar(e, dx, dz, h, v) { try { e.applyKnockback({ x: dx * h, z: dz * h }, v); } catch (x) { avisar(x); } }
/** Puxa para um ponto; quanto mais longe, mais força. */
export function puxar(e, pos, forca = 1) {
  tente(() => {
    if (!e.isValid || e.typeId === 'minecraft:ender_dragon') return;
    const l = e.location, dx = pos.x - l.x, dy = pos.y - l.y, dz = pos.z - l.z, h = Math.hypot(dx, dz) || 1;
    empurrar(e, dx / h, dz / h, Math.min(1.1, .18 + h * .07) * forca, Math.max(-.2, Math.min(.5, dy * .12)));
  });
}
export function levitar(e, ticks, forca = 1) { tente(() => { if (e.isValid && !ehChefe(e)) e.addEffect('levitation', ticks, { amplifier: forca, showParticles: false }); }); }
export function queimar(e, seg) { tente(() => { if (e.isValid) e.setOnFire(seg, true); }); }

// ---------------------------------------------------------------- congelamento
/** @type {Map<string, {e:any, ate:number, l:any, r:any, gelo:boolean, preso:boolean}>} */
const gelados = new Map();
/** Trava o alvo no lugar. Só efeitos com prazo: se algo falhar, ninguém fica preso para sempre. gelo = com bloco de gelo em volta. */
export function congelar(e, ticks, gelo = true) {
  if (!e?.isValid) return;
  const t = system.currentTick, g = gelados.get(e.id), chefe = ehChefe(e);
  tente(() => { e.addEffect('slowness', Math.min(ticks, 60) + 10, { amplifier: chefe ? 2 : 250, showParticles: false }); if (!chefe) e.addEffect('weakness', Math.min(ticks, 60) + 10, { amplifier: 250, showParticles: false }); });
  if (g) { g.ate = Math.max(g.ate, t + ticks); return; }
  if (gelados.size > 60) return;
  gelados.set(e.id, { e, ate: t + ticks, l: { ...e.location }, r: { ...e.getRotation() }, gelo, preso: !chefe && !(e instanceof Player) });
  if (gelo) { vfx(e.dimension, 'prisao', e.location, { cor: 3, escala: chefe ? 1.6 : .85, dur: Math.min(ticks / 20, 6) }); part(e.dimension, 'flocos', corpo(e), { tam: .8, cor: 3 }); }
}
export function iniciarAlvos() {
  world.afterEvents.playerLeave.subscribe(() => { if (bravos.size > 300) bravos.clear(); });
  system.runInterval(() => {
    const t = system.currentTick;
    for (const [id, g] of gelados) {
      try {
        if (!g.e.isValid) { gelados.delete(id); continue; }
        if (g.ate <= t) {
          gelados.delete(id);
          if (g.gelo) { part(g.e.dimension, 'estilhaco', corpo(g.e), { cor: 3 }); som(g.e.dimension, 'quebra', g.e.location, .5, 1.1); }
          continue;
        }
        if (g.preso) g.e.teleport(g.l, { rotation: g.r });
      } catch (x) { gelados.delete(id); avisar(x); }
    }
  }, 2);
}
