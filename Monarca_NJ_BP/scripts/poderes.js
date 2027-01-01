// Os poderes do Orbe.
import { world, system, EntityDamageCause } from "@minecraft/server";
import { N, tentar, agora, jogadores, soma, menos, norma, alto, dist, frente, sorte, vivo, chao, part, som, somDe, treme, peca, gesto, espera, aviso } from "./base.js";
import { dados } from "./arsenal.js";
import { campo, doDono, ehSombra, ativas, ataca } from "./sombras.js";
import { furtivos, leve, aoRevelar } from "./poder.js";
import { credito } from "./levante.js";
import { coroado } from "./coroados.js";
const volta = new Map();
/** recarga em segundos; a Agilidade encurta */
export function pronto(p, k, s) {
  const c = p.id + k, t = agora(), f = volta.get(c) ?? 0; if (f > t) { aviso(p, `§7Volta em §d${((f - t) / 20).toFixed(1)}s`); return false; } volta.set(c, t + s * 20 * Math.max(0.4, 1 - dados(p).at.agi * 0.03)); return true;
}
const zera = (p, k) => volta.delete(p.id + k), mente = (p) => 1 + dados(p).at.int * 0.05;
const fere = (p, e, n) => tentar(() => e.applyDamage(n, { cause: EntityDamageCause.entityAttack, damagingEntity: p }));
/** inimigo = qualquer criatura que não seja do dono; jogador só com pvp ligado */
export const inimigo = (p, e) => vivo(e) && e.id !== p.id && !ehSombra(e) && (e.typeId !== "minecraft:player" || world.gameRules.pvp) && e.getComponent("minecraft:tameable")?.tamedToPlayerId !== p.id && !e.getComponent("minecraft:type_family")?.hasTypeFamily("inanimate") && e.typeId !== "minecraft:armor_stand" && e.typeId !== "minecraft:npc";
const perto = (p, l, r) => tentar(() => p.dimension.getEntities({ location: l, maxDistance: r }), []).filter((e) => inimigo(p, e));
export const mira = (p, d = 40) => tentar(() => p.getEntitiesFromViewDirection({ maxDistance: d }), []).map((h) => h.entity).find((e) => inimigo(p, e)) ?? cone(p, d, 0.93)[0];
function cone(p, d, c) { const o = p.getHeadLocation(), v = p.getViewDirection(), k = (e) => { const u = norma(menos(alto(e.location, 0.8), o)); return u.x * v.x + u.y * v.y + u.z * v.z; }; return perto(p, p.location, d).map((e) => [e, k(e)]).filter((x) => x[1] > c).sort((a, b) => b[1] - a[1]).map((x) => x[0]); }
export function marca(p) {
  const a = mira(p); if (!a) { aviso(p, "§7Mire em alguém primeiro"); return; } gesto(p, "aponta"); somDe(p, "sede", 0.7, 1.3); part(p.dimension, "vortice", alto(a.location, 1), { raio: 1.8 }); part(p.dimension, "anel_dentro", a.location, { raio: 3 }); const n = ataca(p, a); aviso(p, n ? `§5◆ §f${n} §dsombras avançam` : "§7Nenhuma sombra em campo");
}
export function troca(p, s) {
  if (!s?.e.isValid || s.fase !== 1 || s.montada || s.e.dimension.id !== p.dimension.id) { aviso(p, "§7Essa sombra não está ao alcance"); return; } if (!pronto(p, "troca", 4)) return;
  const a = { ...p.location }, b = { ...s.e.location }, d = p.dimension; tentar(() => p.camera.fade({ fadeColor: { red: 0.12, green: 0, blue: 0.22 }, fadeTime: { fadeInTime: 0.08, holdTime: 0.05, fadeOutTime: 0.3 } }));
  for (const l of [a, b]) { part(d, "fumaca", l, { n: 14, raio: 0.9 }); part(d, "anel", l, { raio: 2.6 }); part(d, "estilhaco", alto(l, 1), { n: 12, raio: 1 }); som(d, "troca", l, 0.9); } peca(d, "fx_circulo", b, { escala: 1.3, vida: 1.2 });
  espera(2, () => { if (!p.isValid) return; p.teleport(b, { keepVelocity: false }); leve.set(p.id, agora() + 60); if (s.e.isValid) { tentar(() => s.e.teleport(a)); s.posto = a; } });
}
/** ergue quem está na frente, segura no ar e arremessa para onde o dono olhar */
export function mao(p) {
  const l = cone(p, 16 * mente(p), 0.72).filter((e) => !["minecraft:ender_dragon", "minecraft:wither"].includes(e.typeId)).slice(0, 5 + Math.floor(dados(p).at.int / 3)); if (!l.length) { aviso(p, "§7Ninguém na sua frente"); return; } if (!pronto(p, "mao", 8)) return;
  gesto(p, "puxa"); somDe(p, "agarra"); treme(p, 0.12, 1.4); const d = p.dimension, g = l.map((e) => ({ e, o: { ...e.location } }));
  for (const { e, o } of g) { const t = tentar(() => e.getAABB().extent.x * 2, 0.6); peca(d, "fx_maos", o, { escala: Math.max(1, t * 1.4), vida: 1.7 }); peca(d, "fx_circulo", o, { escala: Math.max(1, t), vida: 1.7 }); part(d, "nuvem", o, { n: 5, raio: 1 }); tentar(() => e.addEffect("weakness", 50, { amplifier: 3, showParticles: false })); }
  let t = 0; const id = system.runInterval(() => {
    t++; if (!p.isValid || p.dimension.id !== d.id) { system.clearRun(id); return; }
    if (t < 30) { for (const q of g) if (vivo(q.e)) { const a = 1 - (1 - t / 30) ** 3, v = { x: q.o.x, y: q.o.y + 3.4 * a + Math.sin(t * 0.5 + q.o.x) * 0.12, z: q.o.z }; if (tentar(() => d.getBlock(alto(v, 1.2))?.isSolid)) continue; q.e.typeId === "minecraft:player" ? tentar(() => q.e.applyKnockback({ x: 0, z: 0 }, 0.12)) : tentar(() => q.e.tryTeleport(v, { keepVelocity: false })); if (t % 5 === 0) part(d, "rastro", q.e.location, { n: 3, raio: 0.8 }); } return; }
    system.clearRun(id); const v = p.getViewDirection(); gesto(p, "aponta"); som(d, "arremessa", p.location, 1); treme(p, 0.5, 0.35);
    for (const { e } of g) if (vivo(e)) {
      credito.set(e.id, { id: p.id, ate: agora() + 160 }); part(d, "clarao", alto(e.location, 1), { raio: 2 }); part(d, "anel", e.location, { raio: 2.5 }); fere(p, e, 7 * mente(p)); tentar(() => { e.clearVelocity(); e.applyKnockback({ x: v.x * 3.4, z: v.z * 3.4 }, Math.max(0.1, v.y * 1.4 + 0.25)); });
      let k = 0; const j = system.runInterval(() => { k++; if (!vivo(e)) { system.clearRun(j); return; } part(d, "rastro", alto(e.location, 0.8), { n: 4, raio: 0.9 }); const u = tentar(() => e.getVelocity(), { x: 0, y: 0, z: 0 }); if (k > 30 || (k > 4 && (e.isOnGround || Math.hypot(u.x, u.z) < 0.08))) { system.clearRun(j); const c = e.location; part(d, "estilhaco", alto(c, 0.5), { n: 18, raio: 1.3 }); part(d, "fumaca", c, { n: 8, raio: 1 }); part(d, "anel", c, { raio: 3.5 }); som(d, "golpe", c, 1, 0.8); for (const x of perto(p, c, 2.6)) fere(p, x, 6 * mente(p)); } }, 1);
    }
  }, 1);
}
export function furtividade(p) {
  if ((furtivos.get(p.id) ?? 0) > agora()) { furtivos.delete(p.id); revela(p); return; } if (!pronto(p, "furtivo", 18)) return; const t = Math.round(200 * mente(p)); furtivos.set(p.id, agora() + t); somDe(p, "furtivo"); part(p.dimension, "fumaca", p.location, { n: 18, raio: 0.9 }); part(p.dimension, "anel_dentro", p.location, { raio: 2.4 });
  p.addEffect("invisibility", t, { showParticles: false }); p.addEffect("speed", t, { amplifier: 1, showParticles: false }); aviso(p, "§8Nas sombras §7• o primeiro golpe dói 2,5x");
}
function revela(p, alvo) { if (!p?.isValid) return; volta.set(p.id + "furtivo", agora() + 360); tentar(() => { p.removeEffect("invisibility"); p.removeEffect("speed"); }); part(p.dimension, "fumaca", p.location, { n: 10, raio: 0.8 }); som(p.dimension, "furtivo", p.location, 0.6, 1.4); if (alvo?.isValid) { part(p.dimension, "clarao", alto(alvo.location, 1), { raio: 2.6 }); part(p.dimension, "estilhaco", alto(alvo.location, 1), { n: 16, raio: 1 }); } }
aoRevelar.f = revela;
export function arrancada(p) {
  if (!pronto(p, "arrancada", 2.5)) return; const v = p.getViewDirection(), h = Math.hypot(v.x, v.z) || 1, f = 2.5 + dados(p).at.agi * 0.06; leve.set(p.id, agora() + 70); som(p.dimension, "arrancada", p.location, 0.9); part(p.dimension, "anel", p.location, { raio: 2.2 }); p.applyKnockback({ x: (v.x / h) * f, z: (v.z / h) * f }, Math.min(0.55, Math.max(0.12, v.y * 0.7)));
  let t = 0; const id = system.runInterval(() => { if (++t > 9 || !p.isValid) { system.clearRun(id); return; } part(p.dimension, "rastro", alto(p.location, 0.9), { n: 7, raio: 1 }); part(p.dimension, "brasa", p.location, { n: 3, raio: 0.4 }); }, 1);
}
/** três lâminas em leque que perseguem o alvo */
export function adagas(p) {
  if (!pronto(p, "adagas", 1.1)) return; gesto(p, Math.random() < 0.5 ? "lanca" : "lanca2"); const d = p.dimension, o = alto(p.getHeadLocation(), -0.25), v = p.getViewDirection(), a = cone(p, 26, 0.86);
  for (let i = -1; i <= 1; i++) espera(1 + (i + 1) * 2, () => {
    if (!p.isValid) return; const g = i * 0.2; let u = norma({ x: v.x * Math.cos(g) - v.z * Math.sin(g), y: v.y, z: v.x * Math.sin(g) + v.z * Math.cos(g) }), l = soma(o, u, 0.9), t = 0; const e = peca(d, "fx_adaga", l, { escala: 1.1, vida: 1.7 }), alvo = a[(i + 1) % (a.length || 1)], ja = new Set(); if (!e) return; som(d, "adaga", l, 0.7, sorte(0.9, 1.15));
    const id = system.runInterval(() => {
      if (++t > 28 || !e.isValid || !p.isValid) { system.clearRun(id); if (e.isValid) e.remove(); return; } if (vivo(alvo) && !ja.size) { const q = norma(menos(alto(alvo.location, 0.9), l)), k = Math.min(0.6, 0.12 + t * 0.05); u = norma({ x: u.x + (q.x - u.x) * k, y: u.y + (q.y - u.y) * k, z: u.z + (q.z - u.z) * k }); }
      l = soma(l, u, 1.05); if (tentar(() => d.getBlock(l)?.isSolid, true)) { part(d, "estilhaco", l, { n: 8, raio: 0.7 }); som(d, "adaga_fim", l, 0.6); t = 99; return; } tentar(() => { e.teleport(l, { rotation: { x: (-Math.asin(u.y) * 180) / Math.PI, y: (Math.atan2(-u.x, u.z) * 180) / Math.PI } }); }); if (t % 2) part(d, "rastro", l, { n: 2, raio: 0.35 });
      for (const x of perto(p, alto(l, -0.8), 1.5)) if (!ja.has(x.id)) { ja.add(x.id); fere(p, x, 6 * mente(p)); part(d, "estilhaco", alto(x.location, 1), { n: 10, raio: 0.9 }); som(d, "adaga_fim", l, 0.8); if (ja.size > 1) t = 99; }
    }, 1);
  });
}
export function sede(p) {
  if (!pronto(p, "sede", 16)) return; const r = 11 * mente(p), d = p.dimension; gesto(p, "grito"); som(d, "sede", p.location, 1); treme(p, 0.45, 0.8); part(d, "sede", alto(p.location, 1), { n: 46, raio: r * 0.8 }); part(d, "anel", p.location, { raio: r }); part(d, "nuvem", p.location, { n: 12, raio: r * 0.5 }); espera(6, () => p.isValid && part(d, "anel", p.location, { raio: r * 0.7 }));
  const l = perto(p, p.location, r); for (const e of l) { tentar(() => { e.addEffect("weakness", 200, { amplifier: 1 }); e.addEffect("slowness", 200, { amplifier: 1 }); }); part(d, "vortice", alto(e.location, 1), { raio: 1.2 }); if (e.typeId === "minecraft:player") treme(e, 0.3, 1); } aviso(p, l.length ? `§c${l.length} §7enfraquecidos` : "§7Ninguém por perto para sentir");
}
const dominios = new Map();
export function dominio(p) {
  if (dominios.has(p.id) || !pronto(p, "dominio", 60)) return; const d = p.dimension, c = { ...p.location }, r = Math.min(20, 12 * mente(p)), fim = agora() + 400; gesto(p, "exercito"); som(d, "dominio", c, 1); treme(p, 0.6, 1.2);
  for (const n of ["fx_cupula", "fx_circulo"]) peca(d, n, c, { escala: n === "fx_cupula" ? r : r * 0.96, vida: 20 }); part(d, "nuvem", c, { n: 40, raio: r * 0.9 }); part(d, "anel", c, { raio: r }); dominios.set(p.id, { d, c, r, fim });
}
system.runInterval(() => {
  for (const [id, z] of dominios) {
    const p = world.getEntity(id), fim = agora() > z.fim || !p?.isValid || !coroado(p); for (const s of campo.values()) if (s.dono === id && s.e.isValid) { const f = !fim && s.e.dimension.id === z.d.id && dist(s.e.location, z.c) < z.r; if (f !== !!s.forte) { s.forte = f; s.e.setProperty(N + "forte", f); } if (f) tentar(() => { s.e.addEffect("regeneration", 40, { amplifier: 1, showParticles: false }); s.e.addEffect("speed", 40, { showParticles: false }); }); }
    if (fim) { dominios.delete(id); for (const n of ["fx_cupula", "fx_circulo"]) tentar(() => z.d.getEntities({ type: N + n, location: z.c, maxDistance: 1 }).forEach((e) => e.remove())); part(z.d, "anel", z.c, { raio: z.r }); continue; }
    for (const e of tentar(() => z.d.getEntities({ location: z.c, maxDistance: z.r }), [])) if (inimigo(p, e)) tentar(() => { e.addEffect("slowness", 30, { showParticles: false }); e.addEffect("weakness", 30, { showParticles: false }); }); const a = sorte(0, 6.28), q = sorte(2, z.r); part(z.d, "alma", { x: z.c.x + Math.cos(a) * q, y: z.c.y, z: z.c.z + Math.sin(a) * q }, { n: 4, raio: 2 }); part(z.d, "runa", z.c, { n: 5, raio: z.r * 0.9 });
  }
  for (const p of jogadores()) if ((furtivos.get(p.id) ?? 0) > agora()) { if (Math.random() < 0.5) part(p.dimension, "rastro", p.location, { n: 2, raio: 0.6 }); } else furtivos.delete(p.id);
}, 10);
export const limpa = (p) => { if ((furtivos.get(p.id) ?? 0) > agora()) revela(p); furtivos.delete(p.id); };
