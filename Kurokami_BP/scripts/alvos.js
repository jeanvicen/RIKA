import { world, Player } from '@minecraft/server';
import { cfg, cfgMundo, NS } from './config.js';
import { part, som, golpe } from './efeitos.js';
import { avisar, depois, tente } from './util.js';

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

/** Desintegra inimigo comum; chefe leva dano pesado. */
export function desintegrar(e, dono, pctChefe = .2) {
  if (!e.isValid) return;
  if (ehChefe(e)) { golpe(e.dimension, corpo(e), 3); return ferir(e, dono, 60, pctChefe); }
  const dim = e.dimension, c = corpo(e);
  part(dim, 'desintegrar', { x: c.x, y: c.y - 1, z: c.z }, { larg: .45, alt: .9 }); part(dim, 'flash', c, { tam: 1.4 });
  if (Math.random() < .5) som(dim, 'corte', c, .7, 1.3);
  ferir(e, dono, 100000);
  // armadura encantada, totem ou invulnerabilidade de tick: insiste uma vez, sem perder o drop
  depois(11, () => { const h = e.isValid ? vida(e) : undefined; if (h && h.currentValue > 0) { ferir(e, dono, 100000); depois(1, () => { if (e.isValid && vida(e)?.currentValue > 0) e.kill(); }); } });
}
export function empurrar(e, dx, dz, h, v) { try { e.applyKnockback({ x: dx * h, z: dz * h }, v); } catch (x) { avisar(x); } }
/** Puxa para um ponto; quanto mais longe, mais força. */
export function puxar(e, pos, forca = 1) {
  tente(() => {
    if (!e.isValid || e.typeId === 'minecraft:ender_dragon') return;
    const l = e.location, dx = pos.x - l.x, dy = pos.y - l.y, dz = pos.z - l.z, h = Math.hypot(dx, dz) || 1;
    empurrar(e, dx / h, dz / h, Math.min(1.1, .18 + h * .07) * forca, Math.max(-.2, Math.min(.5, dy * .12)));
  });
}
export function iniciarAlvos() {
  world.afterEvents.playerLeave.subscribe(() => { if (bravos.size > 300) bravos.clear(); });
}
