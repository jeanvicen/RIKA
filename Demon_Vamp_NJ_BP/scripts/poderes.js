// Os poderes do botão. Cada um recebe o jogador e a força (dano da espada agora). Nenhum quebra bloco.
import { world, system, EntityDamageCause } from "@minecraft/server";
import { tentar } from "./espada.js";

const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const part = (d, n, l) => tentar(() => d.spawnParticle(n.includes(":") ? n : "demonvamp:" + n, l));
const som = (d, n, l, volume = 1, pitch = 1) => tentar(() => d.playSound(n, l, { volume, pitch }));
const meio = (e) => soma(e.location, { x: 0, y: 1, z: 0 });
const FORA = ["minecraft:item", "minecraft:xp_orb", "minecraft:armor_stand", "minecraft:painting", "minecraft:leash_knot"];

/** quem pode apanhar: tem vida, não é você, não é bicho domado, e jogador só com o PvP ligado */
function alvos(p, d, location, maxDistance) {
  return tentar(() => d.getEntities({ location, maxDistance, excludeTypes: FORA }).filter((e) => {
    if (e.id === p.id || !e.getComponent("minecraft:health")) return false;
    if (e.typeId === "minecraft:player") return world.gameRules.pvp;
    return !e.getComponent("minecraft:is_tamed");
  }), []);
}
const bate = (p, e, dano, cause = EntityDamageCause.entityAttack) => tentar(() => e.applyDamage(dano, { cause, damagingEntity: p }), false);
const empurra = (e, de, h, v) => tentar(() => { const x = e.location.x - de.x, z = e.location.z - de.z, n = Math.hypot(x, z) || 1; e.applyKnockback({ x: (x / n) * h, z: (z / n) * h }, v); });
function depois(vezes, cada, f) { let n = 0; const id = system.runInterval(() => { if (tentar(() => f(n), true) === true || ++n >= vezes) system.clearRun(id); }, cada); }

/** bola que voa reto até bater em alguém, em bloco ou acabar o alcance */
function voa(p, { dir, vel = 1.6, alcance = 32, raio = 1.1, rastro, atravessa = false, aoBater, fim }) {
  const d = p.dimension; let l = soma(p.getHeadLocation(), dir, 0.8); const ja = new Set();
  depois(Math.ceil(alcance / vel), 1, () => {
    const bloco = d.getBlockFromRay(l, dir, { maxDistance: vel, includePassableBlocks: false }); const passo = bloco ? 0.4 : vel;
    for (let k = 0; k < passo; k += 0.5) part(d, rastro, soma(l, dir, k));
    l = soma(l, dir, passo);
    for (const e of alvos(p, d, soma(l, { x: 0, y: -0.8, z: 0 }), raio + 0.8)) { if (ja.has(e.id)) continue; ja.add(e.id); aoBater?.(e, l); if (!atravessa) { fim?.(l); return true; } }
    if (bloco) { fim?.(l); return true; }
  });
}
const abre = (dir, graus) => { const a = (graus * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a); return { x: dir.x * c - dir.z * s, y: dir.y, z: dir.x * s + dir.z * c }; };
function estoura(p, l, raio, dano, cada) { for (const e of alvos(p, p.dimension, l, raio)) { bate(p, e, dano); empurra(e, l, 1.2, 0.45); cada?.(e); } }
const noChao = (p) => { const v = p.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; return { x: v.x / n, y: 0, z: v.z / n }; };
const mirado = (p, alcance) => { const r = p.getEntitiesFromViewDirection({ maxDistance: alcance }).map((x) => x.entity); const pode = new Set(alvos(p, p.dimension, p.location, alcance).map((e) => e.id)); return r.find((e) => pode.has(e.id)); };

/* devolver false = não deu pra usar, e a recarga não conta */
export const USAR = {
  bolafogo(p, f) {
    const dir = p.getViewDirection(); som(p.dimension, "mob.blaze.shoot", p.location);
    for (const g of [-7, 0, 7]) voa(p, { dir: abre(dir, g), rastro: "minecraft:basic_flame_particle", aoBater: (e) => { bate(p, e, 4 + f * 0.5, EntityDamageCause.fire); tentar(() => e.setOnFire(5)); } });
  },
  meteoro(p, f) {
    som(p.dimension, "mob.ghast.fireball", p.location);
    voa(p, { dir: p.getViewDirection(), vel: 1.2, alcance: 44, raio: 1.5, rastro: "minecraft:basic_flame_particle", fim: (l) => { part(p.dimension, "minecraft:huge_explosion_emitter", l); som(p.dimension, "random.explode", l); estoura(p, l, 5, 6 + f, (e) => tentar(() => e.setOnFire(4))); } });
  },
  explosao(p, f) {
    const d = p.dimension; som(d, "random.fuse", p.location);
    system.runTimeout(() => tentar(() => { const l = meio(p); part(d, "minecraft:huge_explosion_emitter", l); som(d, "random.explode", l); estoura(p, l, 6, 8 + f * 1.2); }), 12);
  },
  teleporte(p) {
    const d = p.dimension, dir = p.getViewDirection(), olho = p.getHeadLocation(), b = d.getBlockFromRay(olho, dir, { maxDistance: 32, includePassableBlocks: false });
    let k = b ? dist(olho, soma(b.block.location, b.faceLocation)) - 0.5 : 24; const de = p.location;
    for (; k > 1; k -= 0.5) { const l = soma(olho, dir, k); for (const y of [0, -1, 1]) { const q = { x: l.x, y: Math.floor(l.y) + y, z: l.z }; if (tentar(() => d.getBlock(q).isAir && d.getBlock({ ...q, y: q.y + 1 }).isAir, false) && p.tryTeleport(q, { checkForBlocks: true })) { for (const m of [de, q]) { for (let i = 0; i < 6; i++) part(d, "minecraft:portal_directional", soma(m, { x: 0, y: i * 0.3, z: 0 })); som(d, "mob.endermen.portal", m); } return; } } }
    return false;
  },
  flechas(p, f) {
    depois(5, 3, (n) => { som(p.dimension, "random.bow", p.location); voa(p, { dir: abre(p.getViewDirection(), (n - 2) * 1.5), vel: 2.2, alcance: 40, rastro: "minecraft:basic_crit_particle", aoBater: (e, l) => { bate(p, e, 3 + f * 0.35); som(p.dimension, "random.bowhit", l); } }); });
  },
  presas(p, f) {
    const d = p.dimension, dir = noChao(p), de = p.location, ja = new Set();
    depois(12, 1, (n) => { const l = soma(de, dir, 1.5 + n * 1.2); part(d, "presa", l); som(d, "mob.evocation_fangs.attack", l, 0.7); for (const e of alvos(p, d, l, 1.8)) if (!ja.has(e.id)) { ja.add(e.id); bate(p, e, 6 + f * 0.7); tentar(() => e.applyKnockback({ x: 0, z: 0 }, 0.5)); } });
  },
  sonico(p, f) {
    som(p.dimension, "mob.warden.sonic_boom", p.location, 2);
    voa(p, { dir: p.getViewDirection(), vel: 3, alcance: 24, raio: 1.6, atravessa: true, rastro: "minecraft:sonic_explosion", aoBater: (e) => { bate(p, e, 12 + f, EntityDamageCause.sonicBoom); empurra(e, p.location, 2, 0.5); } });
  },
  cranio(p, f) {
    depois(3, 5, () => { som(p.dimension, "mob.wither.shoot", p.location); voa(p, { dir: p.getViewDirection(), vel: 1.4, rastro: "minecraft:basic_smoke_particle", fim: (l) => { part(p.dimension, "minecraft:large_explosion", l); som(p.dimension, "random.explode", l, 0.7, 1.2); estoura(p, l, 3, 5 + f * 0.6, (e) => e.addEffect("wither", 100, { amplifier: 1 })); } }); });
  },
  sopro(p, f) {
    const d = p.dimension; som(d, "mob.enderdragon.growl", p.location, 0.8, 1.2);
    voa(p, { dir: p.getViewDirection(), vel: 1, alcance: 18, rastro: "minecraft:dragon_breath_trail", fim: (l) => depois(10, 10, () => { for (let i = 0; i < 24; i++) { const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * 4; part(d, "minecraft:dragon_breath_lingering", soma(l, { x: Math.cos(a) * r, y: 0.2, z: Math.sin(a) * r })); } for (const e of alvos(p, d, l, 4.2)) bate(p, e, 3 + f * 0.3, EntityDamageCause.magic); }) });
  },
  vento(p) {
    const d = p.dimension, l = p.location, v = p.getViewDirection(); part(d, "minecraft:wind_explosion_emitter", l); som(d, "wind_charge.burst", l);
    for (const e of alvos(p, d, l, 4)) empurra(e, l, 2, 0.6);
    p.applyKnockback({ x: v.x * 2, z: v.z * 2 }, 1.1); p.addEffect("slow_falling", 50, { showParticles: false });
  },
  levitar(p, f) {
    const e = mirado(p, 24); if (!e) return false; const d = p.dimension; som(d, "mob.shulker.shoot", p.location);
    for (const x of [e, ...alvos(p, d, e.location, 3).filter((y) => y.id !== e.id)]) { bate(p, x, 3 + f * 0.4); tentar(() => x.addEffect("levitation", 70, { amplifier: 1 })); part(d, "minecraft:shulker_bullet", meio(x)); }
  },
  raio(p, f) {
    const e = mirado(p, 28); if (!e) return false; const d = p.dimension; som(d, "mob.guardian.attack_loop", p.location);
    depois(5, 6, (n) => { if (!e.isValid) return true; const a = p.getHeadLocation(), b = meio(e), L = dist(a, b); if (L > 32) return true; for (let k = 1; k < L; k += 0.5) part(d, "raio", soma(a, { x: (b.x - a.x) / L, y: (b.y - a.y) / L, z: (b.z - a.z) / L }, k)); if (n % 2 === 0) bate(p, e, 4 + f * 0.5, EntityDamageCause.magic); });
  },
  pocao(p, f) {
    const d = p.dimension; p.addEffect("regeneration", 120, { amplifier: 1 }); p.addEffect("absorption", 400, { amplifier: 0 }); som(d, "random.glass", p.location);
    for (let i = 0; i < 20; i++) part(d, "veneno", soma(p.location, { x: Math.cos(i) * (1 + i * 0.2), y: 0.6, z: Math.sin(i) * (1 + i * 0.2) }));
    for (const e of alvos(p, d, p.location, 5.5)) { bate(p, e, 3 + f * 0.3, EntityDamageCause.magic); tentar(() => { e.addEffect("poison", 140, { amplifier: 1 }); e.addEffect("weakness", 140); }); }
  },
  investida(p, f) {
    const d = p.dimension, dir = noChao(p), ja = new Set(); som(d, "mob.ravager.roar", p.location, 0.7, 1.2); p.applyKnockback({ x: dir.x * 4, z: dir.z * 4 }, 0.25);
    depois(10, 1, () => { part(d, "sangue", meio(p)); for (const e of alvos(p, d, p.location, 2.4)) if (!ja.has(e.id)) { ja.add(e.id); bate(p, e, 5 + f * 0.8); empurra(e, p.location, 2, 0.6); } });
  }
};
