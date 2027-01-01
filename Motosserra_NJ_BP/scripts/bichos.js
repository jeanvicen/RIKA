// Ronco (companheiro), pragas e chefes.
import { world, system, EntityDamageCause } from "@minecraft/server";
import { id, N, st, agora, tenta, vivo, P, som, tremeTodos, frente, acima, soma, dist, seiva, salva, respinga, lanca } from "./base.js";
import { avisa, FORMAS } from "./forma.js";
// ---------------------------------------------------------------- Ronco
const RON = new Map(), dono = (e) => e.getDynamicProperty(id("dono"));
export function ronco(p) {
  const s = st(p); let e = RON.get(p.id); if (e && (!e.isValid || e.dimension.id !== p.dimension.id)) { tenta(() => e.isValid && e.remove()); RON.delete(p.id); e = undefined; }
  const quer = s.d.ronco && s.temMotor; if (!quer) { if (e) { e.remove(); RON.delete(p.id); } return; }
  if (!e) { for (const x of p.dimension.getEntities({ type: id("ronco") })) if (dono(x) === p.id) { if (e) x.remove(); else e = x; } if (!e) { e = p.dimension.spawnEntity(id("ronco"), soma(p.location, frente(p.getRotation().y + 120), 1.4)); e.setDynamicProperty(id("dono"), p.id); e.nameTag = "Ronco"; e.getComponent("minecraft:tameable")?.tame(p); som(p.dimension, "ronco_fala", e.location); P(p.dimension, "fumo", e.location, "fumo", 5, .2); } RON.set(p.id, e); }
  const d = dist(e.location, p.location); if (d > 14 && p.isOnGround) e.teleport(soma(p.location, frente(p.getRotation().y + 150), 1.6));
  if (Math.random() < .05) som(p.dimension, "ronco_fala", e.location, .6, .9 + Math.random() * .3);
}
world.afterEvents.playerInteractWithEntity.subscribe(({ player: p, target: e }) => { if (e.typeId === id("ronco")) tenta(() => { som(e.dimension, "ronco_fala", e.location, 1, 1.2); P(e.dimension, "brilho", acima(e.location, .7), "ouro", 6, .3); e.applyKnockback({ x: 0, z: 0 }, .35); }); });
world.afterEvents.entityLoad.subscribe(({ entity: e }) => tenta(() => { if (e.typeId !== id("ronco")) return; const r = RON.get(dono(e)); if (r?.isValid && r.id !== e.id) e.remove(); }));
world.beforeEvents.playerLeave.subscribe(({ player }) => { const e = RON.get(player.id); RON.delete(player.id); if (e) system.run(() => tenta(() => e.isValid && e.remove())); });
// ---------------------------------------------------------------- recompensas e formas novas
world.afterEvents.entityDie.subscribe(({ deadEntity: m, damageSource }) => tenta(() => {
  const p = damageSource.damagingEntity, chefe = m.isValid && m.matches({ families: [`${N}_chefe`] });
  if (chefe) { CHEFES.delete(m.id); for (const q of m.dimension.getPlayers({ location: m.location, maxDistance: 48 })) { const s = st(q); if (!s.temMotor) continue; if (!s.d.chefe) { s.d.chefe = true; novidade(q, 4); } seiva(q, 60); salva(q); } }
  if (p?.typeId !== "minecraft:player" || m.typeId === "minecraft:player") return; const s = st(p); if (!s.forma) return;
  seiva(p, 14); som(p.dimension, "seiva", p.location, .7); respinga(m.dimension, acima(m.location, .8), 12); P(p.dimension, "brilho", acima(p.location, 1.2), "seiva", 6, .4);
  if (!m.matches({ families: ["monster"] })) return; s.d.mortes++; for (const f of [2, 3]) if (s.d.mortes === FORMAS[f].pede) novidade(p, f); if (s.d.mortes % 5 === 0) salva(p);
}));
function novidade(p, f) { som(p.dimension, "pega", p.location); p.onScreenDisplay.setTitle(`§6${FORMAS[f].nome}`, { fadeInDuration: 5, stayDuration: 50, fadeOutDuration: 15, subtitle: "§fForma nova liberada no painel" }); p.sendMessage(`§6[Besouro-Serra] §fForma nova: §6${FORMAS[f].nome}§f. ${FORMAS[f].dica}.`); }
// ---------------------------------------------------------------- chefes
const CHEFES = new Map(), ATO = id("ato");
export const CHEFE = { tesoura: { nome: "Dona Tesoura", dica: "Rápida. Fica parada depois do corte duplo: é a sua hora" }, estaca: { nome: "Bate-Estaca", dica: "Lento. Pule a onda que corre pelo chão" } };
export function chama(p, k) {
  const perto = p.dimension.getEntities({ location: p.location, maxDistance: 64, families: [`${N}_chefe`] }); if (perto.length) return avisa(p, "§eJá tem um chefe por perto", 40); if (world.getDifficulty() === "Peaceful") return avisa(p, "§eNo modo Pacífico o chefe some. Mude a dificuldade", 60);
  const l = soma(p.location, frente(p.getRotation().y), 9), b = p.dimension.getTopmostBlock({ x: l.x, z: l.z }), y = b && Math.abs(b.location.y + 1 - p.location.y) < 8 ? b.location.y + 1 : p.location.y, q = { x: l.x, y, z: l.z }, D = p.dimension;
  P(D, "onda", q, "rubi", 1, 6); som(D, `${k}_voz`, q); p.onScreenDisplay.setTitle(`§c${CHEFE[k].nome}`, { fadeInDuration: 5, stayDuration: 40, fadeOutDuration: 10, subtitle: `§7${CHEFE[k].dica}` });
  system.runTimeout(() => tenta(() => { const e = D.spawnEntity(id(k), q, { initialRotation: p.getRotation().y + 180 }); P(D, "lasca", q, "poeira", 18, 1.4); tremeTodos(D, q, 20, .7, .6); som(D, "impacto", q); pega(e); mira(e, p); }), 20);
}
const pega = (e) => CHEFES.set(e.id, { e, livre: agora() + 30, n: 0 });
/** o herói fica invisível para esconder a skin; um toque sem dano lembra o chefe de quem ele está caçando */
const mira = (e, p) => { if (!tenta(() => e.target)) tenta(() => e.applyDamage(.1, { cause: EntityDamageCause.entityAttack, damagingEntity: p })); };
world.afterEvents.entitySpawn.subscribe(({ entity: e }) => tenta(() => { if (e.isValid && (e.typeId === id("tesoura") || e.typeId === id("estaca"))) pega(e); }));
world.afterEvents.entityLoad.subscribe(({ entity: e }) => tenta(() => { if (e.typeId === id("tesoura") || e.typeId === id("estaca")) pega(e); }));
const depois = (e, t, fn) => system.runTimeout(() => { if (vivo(e)) tenta(fn); }, t);
const presa = (e, r) => e.dimension.getPlayers({ location: e.location, maxDistance: r, excludeGameModes: ["Creative", "Spectator"] }).filter(vivo).sort((a, b) => dist(a.location, e.location) - dist(b.location, e.location));
const bate = (e, c, r, d, forca, sobe) => { for (const q of presa(e, r + 24)) { if (dist(q.location, c) > r) continue; if (q.applyDamage(d, { cause: EntityDamageCause.entityAttack, damagingEntity: e })) lanca(q, q.location.x - e.location.x, q.location.z - e.location.z, forca, sobe); } };
const vira = (e, q) => e.setRotation({ x: 0, y: Math.atan2(e.location.x - q.location.x, q.location.z - e.location.z) * 180 / Math.PI });
function ato(e, x, n, dura, folga) { e.setProperty(ATO, n); e.addEffect("slowness", dura + folga, { amplifier: 6, showParticles: false }); x.livre = agora() + dura + folga; depois(e, dura, () => e.setProperty(ATO, 0)); }
const IA = {
  tesoura(e, x, q, d) {
    const D = e.dimension, bravo = e.getComponent("minecraft:health").currentValue < 110;
    if (d < 5.5 && x.n++ % 3 !== 2) { ato(e, x, 1, 30, bravo ? 14 : 28); vira(e, q); som(D, "tesoura_corta", e.location); for (const t of [11, 22]) depois(e, t, () => { const c = soma(e.location, frente(e.getRotation().y), 2.4); som(D, "tesoura_corta", c, 1, 1.15); visual2(D, c, e.getRotation().y); bate(e, c, 3.2, 9, .8, .25); }); return; }
    if (d < 20) { ato(e, x, 2, 28, bravo ? 10 : 22); vira(e, q); som(D, "tesoura_voz", e.location); depois(e, 8, () => { vira(e, q); const f = frente(e.getRotation().y); e.applyImpulse({ x: f.x * Math.min(2.2, .5 + d * .13), y: .42, z: f.z * Math.min(2.2, .5 + d * .13) }); P(D, "fumo", e.location, "poeira", 8, .8); }); depois(e, 16, () => { const c = soma(e.location, frente(e.getRotation().y), 1.8); som(D, "tesoura_corta", c, 1, .8); P(D, "onda", acima(c, .1), "rubi", 1, 4); P(D, "fagulha", c, "brasa", 12, .6); tremeTodos(D, c, 10, .4, .3); bate(e, c, 3.8, 11, 1.1, .4); }); }
  },
  estaca(e, x, q, d) {
    const D = e.dimension, bravo = e.getComponent("minecraft:health").currentValue < 160;
    if (d < 5 && x.n++ % 2) { ato(e, x, 2, 30, 26); vira(e, q); som(D, "estaca_voz", e.location, .7, 1.3); depois(e, 13, () => { const c = soma(e.location, frente(e.getRotation().y), 3); som(D, "impacto", c, .9, 1.2); P(D, "clarao", acima(c, 1.5), "brasa", 1, 2); bate(e, c, 3.4, 13, 2, .45); }); return; }
    if (d < 22) { ato(e, x, 1, 34, bravo ? 20 : 36); vira(e, q); som(D, "estaca_voz", e.location); depois(e, 15, () => { const c = soma(e.location, frente(e.getRotation().y), 2.6); som(D, "impacto", c); P(D, "lasca", c, "poeira", 18, 1.2); tremeTodos(D, c, 24, 1, .6); bate(e, c, 3.2, 14, 1, .6);
      const ja = new Set(); for (let t = 0; t < (bravo ? 2 : 1); t++) for (let i = 1; i <= 12; i++) depois(e, t * 14 + i * 2, () => { const r = 2 + i * 1.2; if (i % 2) P(D, "onda", acima(c, .12), "poeira", 1, r + 1); for (const w of presa(e, r + 6)) { const k = dist({ ...w.location, y: 0 }, { ...c, y: 0 }); if (ja.has(w.id + t) || Math.abs(k - r) > 1.1 || w.location.y - c.y > .55) continue; ja.add(w.id + t); if (w.applyDamage(8, { cause: EntityDamageCause.entityAttack, damagingEntity: e })) lanca(w, w.location.x - c.x, w.location.z - c.z, .8, .5); } }); }); }
  },
};
const visual2 = (D, c, y) => tenta(() => { const v = D.spawnEntity(id("corte"), acima(c, 1.2), { initialRotation: y }); v.setProperty(id("tam"), 1.5); system.runTimeout(() => tenta(() => v.isValid && v.remove()), 7); });
system.runInterval(() => {
  for (const [k, x] of CHEFES) { const e = x.e; if (!vivo(e)) { CHEFES.delete(k); continue; } if (x.livre > agora()) continue; tenta(() => { const q = presa(e, 32)[0]; if (!q) return; mira(e, q); const d = dist(q.location, e.location); if (Math.abs(q.location.y - e.location.y) < 7) IA[e.typeId.slice(N.length + 1)](e, x, q, d); }); }
}, 4);
// pragas fazem barulho; invisibilidade do herói também é lembrada aqui
system.runInterval(() => { for (const p of world.getAllPlayers()) tenta(() => { ronco(p); const praga = p.dimension.getEntities({ location: p.location, maxDistance: 18, families: [`${N}_praga`], closest: 4 }); for (const e of praga) { if (st(p).forma && p.getGameMode() === "Survival") mira(e, p); if (Math.random() < .12) som(e.dimension, e.typeId === id("vespa") ? "vespa_voz" : "cupim_voz", e.location, .6, .9 + Math.random() * .2); } }); }, 20);
