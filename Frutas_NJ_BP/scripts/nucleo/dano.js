// Dano: um caminho só para todo golpe, mais o filtro que aplica Logia, defesas, passivas e Haki.
import { world, system, EntityDamageCause as C } from "@minecraft/server";
import { NS, J, roda, tenta, agora, vivo, ef, menos, plano, dist, r, cada, avisa } from "./base.js";
import { part, som } from "./fx.js";
export let poder = null;                                     // quem está golpeando agora, para o filtro reconhecer
const LOGIA = { mera: "fogo", hie: "gelo", goro: "raio", pika: "luz", magu: "magma", suna: "areia" };
const FOGO = [C.fire, C.fireTick, C.lava, C.magma, C.campfire, C.soulCampfire];
const IMUNE = { mera: FOGO, magu: FOGO, hie: [C.freezing, C.temperature], goro: [C.lightning], gomu: [C.lightning, C.fall], uo: [C.fireTick] };
const CORTE = /sword|axe|trident|frutasnj:(sabre|wado|enma|yoru|shusui)/;
export const familia = (e, f) => tenta(() => e.matches({ families: [f] }), false);
const IGNORA = new Set(["minecraft:item", "minecraft:xp_orb", "minecraft:armor_stand", "minecraft:arrow", "minecraft:snowball", "minecraft:thrown_trident", "minecraft:painting", "minecraft:fishing_hook", "minecraft:falling_block", "minecraft:lightning_bolt", "minecraft:leash_knot", NS + "navio", NS + "bandeira", NS + "bala"]);
/** sem poder agora? devolve o motivo ou "" */
export function semPoder(p) { const j = J(p), t = agora(); return j.algema > t ? "algema de Kairoseki" : j.kairo ? "Kairoseki por perto" : j.agua >= 1 ? "água" : j.nulo > t ? "sua fruta foi anulada" : ""; }
export const ativa = (p) => !!J(p).d.f && !semPoder(p);
export function hostil(p, e) {
  if (!e?.isValid || e.id === p.id || IGNORA.has(e.typeId) || e.typeId.startsWith(NS + "fx_") || e.typeId === NS + "xis" || !e.hasComponent("minecraft:health")) return false;
  if (e.typeId === "minecraft:player") return tenta(() => world.gameRules.pvp, true) && !tenta(() => { const m = String(e.getGameMode()); return m === "Creative" || m === "Spectator"; }, false) && vivo(e);
  if (tenta(() => e.getDynamicProperty(NS + "dono"), undefined) === p.id) return false; const d = e.getComponent("minecraft:tameable"); if (d?.tamedToPlayerId === p.id) return false;
  return tenta(() => p.getComponent("minecraft:riding")?.entityRidingOn?.id, undefined) !== e.id && vivo(e);
}
export const perto = (p, pos, raio, op = {}) => tenta(() => p.dimension.getEntities({ location: pos, maxDistance: raio + 1.2, ...op }), []).filter((e) => hostil(p, e));
/** op: { sem (ignora armadura), fogo (s), lento (s), emp (vetor), sobe, fraco (s), cego (s) } */
export function fere(p, e, dano, op = {}) {
  if (!hostil(p, e)) return false; let pegou = false;
  roda("fere", () => {
    const antes = poder; poder = { p, op }; try { pegou = e.applyDamage(Math.max(0.5, dano), { cause: op.sem ? C.magic : op.causa ?? C.entityAttack, damagingEntity: p }); } finally { poder = antes; }
    if (!e.isValid || !pegou) return;
    if (op.fogo && !resiste(e, FOGO[0])) tenta(() => e.setOnFire(op.fogo, true)); if (op.lento) ef(e, "slowness", op.lento * 20, op.lentoNv ?? 2); if (op.fraco) ef(e, "weakness", op.fraco * 20, 1); if (op.cego) ef(e, "blindness", op.cego * 20);
    if (op.emp || op.sobe) empurra(e, op.emp ?? { x: 0, y: 0, z: 0 }, op.sobe ?? 0.25);
  }); return pegou;
}
const resiste = (e, causa) => e.typeId === "minecraft:player" && ativa(e) && (IMUNE[J(e).d.f] ?? []).includes(causa);
export function empurra(e, d, y = 0.25) { if (!e?.isValid) return; if (e.typeId === "minecraft:player" && ativa(e) && J(e).d.f === "gura") return; const k = familia(e, "frutasnj_chefe") ? 0.35 : 1; tenta(() => e.applyKnockback({ x: d.x * k, z: d.z * k }, y * k)); }

// prender no lugar
const presos = new Map();
export function prende(e, seg, cor) { if (!e?.isValid) return; const k = familia(e, "frutasnj_chefe") ? 0.35 : e.typeId === "minecraft:player" ? 0.6 : 1, t = seg * 20 * k; presos.set(e.id, { e, ate: agora() + t, pos: { ...e.location }, cor }); ef(e, "slowness", t, 6); ef(e, "weakness", t, 3); ef(e, "mining_fatigue", t, 2); }
export const preso = (e) => presos.has(e.id);
cada(4, "presos", (t) => { for (const [id, v] of presos) { if (t >= v.ate || !v.e.isValid) { presos.delete(id); continue; } if (v.e.typeId !== "minecraft:player") tenta(() => { const l = v.e.location; if (Math.hypot(l.x - v.pos.x, l.z - v.pos.z) > 0.5) v.e.teleport({ x: v.pos.x, y: l.y, z: v.pos.z }, { keepVelocity: false }); else v.e.clearVelocity(); }); if (v.cor && t % 12 < 4) part(v.e.dimension, "faisca", { x: v.pos.x, y: v.e.location.y + 1, z: v.pos.z }, v.cor, 2, 0.5); } });
export const anula = (e, seg) => { if (e?.typeId === "minecraft:player") J(e).nulo = Math.max(J(e).nulo, agora() + seg * 20); };
/** dano contínuo: n pancadas a cada 12 ticks */
export function sangra(p, e, dano, n, op = {}) { let i = 0; const id = system.runInterval(() => { if (i++ >= n || !e.isValid || !p.isValid) return system.clearRun(id); fere(p, e, dano, op); op.cada?.(e); }, 12); }

/** defesa em andamento: { ate, corta (0..1), para (projétil some), devolve, queima, joga, gela, seca } */
export const defende = (p, seg, o) => { J(p).def = { ...o, ate: agora() + seg * 20 }; };
const depoisDoDano = (f) => system.run(() => roda("reação", f));
export const ouvintes = { melee: [], sofreu: [] };
/** pode acertar Logia? Haki do Armamento, outra fruta, Kairoseki na mão ou chefe pirata */
const furaLogia = (a, item) => !a ? false : a.typeId === "minecraft:player" ? !!poder || (J(a).d.ha && J(a).gas > 0) || /kairoseki|algema/.test(item ?? "") : familia(a, "frutasnj_chefe") || a.typeId === "minecraft:warden" || a.typeId === "minecraft:ender_dragon" || a.typeId === "minecraft:wither";
world.beforeEvents.entityHurt.subscribe((ev) => {
  const e = ev.hurtEntity, { cause, damagingEntity: a, damagingProjectile: proj } = ev.damageSource, pw = poder;
  try {
    const item = a?.typeId === "minecraft:player" ? tenta(() => a.getComponent("minecraft:equippable").getEquipment("Mainhand")?.typeId) : undefined, corpo = cause === C.entityAttack && !pw;
    if (a?.typeId === "minecraft:player" && corpo && a.id !== e.id) for (const f of ouvintes.melee) ev.damage = f(a, e, ev.damage, item) ?? ev.damage;
    if (e.typeId === "minecraft:player") sofre(ev, e, cause, a, proj, pw, item);
    else if (pw) { const k = pw.op.contra?.(e); if (k) ev.damage *= k; }
  } catch (x) { avisa("filtro de dano", x); }
});
function sofre(ev, e, cause, a, proj, pw, item) {
  const j = J(e), t = agora(), liga = ativa(e), f = j.d.f;
  if (j.seguro > t || j.voo && (cause === C.fall || cause === C.flyIntoWall) || j.semQueda > t && cause === C.fall) { ev.cancel = true; return; }
  if (liga && (IMUNE[f] ?? []).includes(cause)) { ev.cancel = true; if (f === "goro" && cause === C.lightning) depoisDoDano(() => ef(e, "regeneration", 60, 2)); return; }
  if (!liga && f && cause === C.drowning) ev.damage *= 1.5;
  const proprio = a && a.id !== e.id, golpe = cause === C.entityAttack || cause === C.projectile || cause === C.magic && pw || cause === C.maceSmash || cause === C.ramAttack || cause === C.entityExplosion || cause === C.sonicBoom;
  if (!golpe) return; for (const g of ouvintes.sofreu) if (g(ev, e, a, proj, pw)) { ev.cancel = true; return; }
  // borracha não sente raio; magma vence fogo
  const fa = pw?.p ? J(pw.p).d.f : null; if (fa === "goro" && liga && f === "gomu") { ev.cancel = true; return; } if (fa === "magu" && liga && f === "mera") ev.damage *= 1.5;
  const d = j.def && j.def.ate > t && liga ? j.def : null;
  if (d) {
    if (d.para && (proj || cause === C.projectile)) { ev.cancel = true; depoisDoDano(() => { som(e.dimension, "nega", e.location, 0.7, 1.3); if (d.devolve && proprio && a.isValid) fere(e, a, 7); }); return; }
    ev.damage *= 1 - d.corta; if (proprio && dist(a.location, e.location) < 6) depoisDoDano(() => { if (!a.isValid) return; const dir = plano(menos(a.location, e.location)); if (d.joga) empurra(a, { x: dir.x * d.joga, z: dir.z * d.joga }, 0.4); if (d.queima) tenta(() => a.setOnFire(d.queima, true)); if (d.gela) prende(a, d.gela, "gelo"); if (d.seca) ef(a, "weakness", d.seca * 20, 1); });
    if (d.corta >= 1) { ev.cancel = true; return; }
  }
  // Logia: golpe comum atravessa
  if (liga && LOGIA[f] && !(f === "suna" && j.chuva) && !pw && !furaLogia(a, item)) { ev.cancel = true; const pos = { ...e.location }; depoisDoDano(() => { if (t - (j.somAtr ?? 0) < 8) return; j.somAtr = t; part(e.dimension, f === "hie" ? "floco" : f === "goro" ? "raiozinho" : f === "mera" || f === "magu" ? "chama" : "faisca", { x: pos.x, y: pos.y + 1.1, z: pos.z }, LOGIA[f], 7, 0.45); som(e.dimension, "atravessa", pos, 0.6, r(0.9, 1.15)); }); return; }
  if (!liga) return; if (f === "uo") ev.damage *= 0.75; if (f === "yami") ev.damage *= 1.25; if (f === "gomu" && !pw && !CORTE.test(item ?? "")) ev.damage *= 0.5;
  const fo = j.forma?.def; if (fo) ev.damage *= 1 - fo;
}
