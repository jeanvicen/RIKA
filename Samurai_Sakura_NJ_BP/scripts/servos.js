// Servos de pétalas: as folhas giram, e de dentro sai um cavaleiro, um dragão, um bicho.
import { world, system, InputButton } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, sub, norm, dist, acima, frente, cabe, inimigos, naMira, ferir, aviso, curar, visual, DIMENSOES, repetir, empurrar, peito, golpeDoMod } from "./nucleo.js";
import { acao } from "./passos.js";
import { poder } from "./registro.js";
import { controle, apertando } from "./voo.js";
import { atirar } from "./projeteis.js";
const C = "Servos"; const TETO = 40;
/** @type {any[][]} */
export const SERVOS = [["golem", "Golem Cerejeira", "Uma muralha que bate", "m_mao_gigante", 1], ["lobo", "Lobo de Pétalas", "Rápido, dá para montar", "m_raposa", 1], ["lobo", "Matilha de 5 Lobos", "Cinco lobos caçando juntos", "m_raposa", 5], ["tigre", "Tigre de Pétalas", "Forte, dá para montar", "m_raposa", 1], ["cervo", "Cervo Sagrado", "Cura quem está perto; dá para montar", "m_servos", 1], ["cavalo", "Cavalo de Pétalas", "O mais rápido no chão", "m_servos", 1], ["fenix", "Fênix Sakura", "Voa e dá para montar", "m_dragao", 1], ["dragao", "Dragão de Pétalas", "Voa, cabe dois e sopra pétalas com o cristal", "m_dragao", 1]];
const VOA = /fenix|dragao/;
export function meus(p) { const l = []; for (const d of DIMENSOES) tentarLer(() => { for (const e of world.getDimension(d).getEntities({ families: ["njsakura_servo"] })) if (e.getDynamicProperty(N + "dono") === p.id) l.push(e); for (const e of world.getDimension(d).getEntities({ type: GENTE })) if (e.getDynamicProperty(N + "dono") === p.id && e.getDynamicProperty(N + "soldado")) l.push(e); }); return l; }
const GENTE = N + "aldeao";
/** gente e bicho obedecem à mesma ordem, cada um com o seu jeito */
const mandar = (e, qual) => { if (e.typeId !== GENTE) return e.triggerEvent(N + qual); e.setDynamicProperty(N + "ordem", qual === "seguir" ? "segue" : "fica"); e.triggerEvent(N + (qual === "seguir" ? "acompanhar" : "trabalhar")); };
const tentarLer = (f) => { try { f(); } catch (e) { /* dimensão fechada */ } };
export function invocar(p, tipo, n = 1) {
  const tem = meus(p).length; if (tem + n > TETO) return aviso(p, `§dVocê já tem ${tem} servos §7(máximo ${TETO})`); acao(p, "conjurar"); som(p.dimension, "beacon.power", p.location, 1.8, 0.6); const f = frente(p), d = p.dimension;
  for (let i = 0; i < n; i++) { const a = (i - (n - 1) / 2) * 1.8, v = cabe(d, { x: p.location.x + f.x * (tipo === "dragao" ? 6 : 3.4) - f.z * a, y: p.location.y, z: p.location.z + f.z * (tipo === "dragao" ? 6 : 3.4) + f.x * a }); visual(d, "selo", acima(v, 0.05), 34, { escala: tipo === "dragao" ? 5 : 2 }); repetir(p, 6, 3, () => { fx(d, "redemoinho", v); fx(d, "junta", acima(v, 1)); });
    depois(12 + i * 2, () => { const e = tentar(() => d.spawnEntity(/** @type {any} */ (N + tipo), v), "servo"); if (!e) return; e.setDynamicProperty(N + "dono", p.id); if (p.isValid) tentar(() => e.getComponent("minecraft:tameable")?.tame(p), "amansar"); tentar(() => e.triggerEvent(N + "seguir"), "seguir"); som(d, "place.cherry_leaves", v, 0.7, 1.2); depois(16, () => { fx(d, "estouro", acima(v, 1)); fx(d, "onda", v); }); }); }
}
for (const [t, nome, desc, ic, n] of SERVOS) poder(C, `servo_${t}${n > 1 ? "_" + n : ""}`, nome, desc, ic, (p) => invocar(p, t, n), 14);
export function ordem(p, qual) {
  const l = meus(p); if (!l.length) return aviso(p, "§7Você não tem servos"); let n = 0;
  if (qual === "atacar") { const a = naMira(p, 40); if (!a) return aviso(p, "§7Mire em alguém"); acao(p, "apontar"); for (const e of l) if (e.dimension.id === p.dimension.id) provocar(e, a); return aviso(p, `§d${l.length} servos avançam`); }
  for (const e of l) tentar(() => { n++; if (qual === "seguir" || qual === "ficar") mandar(e, qual); if (qual === "chamar") { const v = cabe(p.dimension, soma(p.location, { x: Math.random() * 6 - 3, y: 0, z: Math.random() * 6 - 3 })); if (e.dimension.id === p.dimension.id) { fx(p.dimension, "junta", acima(v, 1)); e.teleport(v); mandar(e, "seguir"); } else n--; } if (qual === "curar") { curar(e, 500); fx(e.dimension, "flor", acima(e.location, 1.5)); } if (qual === "sumir") { fx(e.dimension, "explosao", acima(e.location, 1)); e.remove(); } }, "ordem");
  aviso(p, `§d${n} servos: ${{ seguir: "seguindo", ficar: "parados", chamar: "aqui", curar: "curados", sumir: "viraram pétalas" }[qual]}`);
}
/** faz o servo querer brigar com alguém: um toque sem dano em nome do alvo acorda o instinto dele */
export function provocar(e, a) { golpeDoMod.on = true; try { e.applyDamage(0.1, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: a }); } catch (x) { /* sumiu */ } finally { golpeDoMod.on = false; } }
// montado: anda de verdade mesmo se o controle do jogo falhar, e o cervo cura
cada(1, () => { for (const p of jogadores()) { const s = est(p), m = p.getComponent("minecraft:riding")?.entityRidingOn; if (!m?.isValid || !m.matches({ families: ["njsakura_servo"] })) { s.monta = undefined; continue; } const q = (s.monta ??= { id: m.id, em: { ...m.location }, parado: 0, desde: system.currentTick }); if (q.id !== m.id) { s.monta = undefined; continue; }
  const c = controle(p), sobe = apertando(p, InputButton.Jump), voa = VOA.test(m.typeId), quer = Math.hypot(c.x, c.z) > 0.1 || (voa && sobe), l = m.location, k = dist(l, q.em); if (quer && k < 0.03 && system.currentTick - q.desde > 20) q.parado++; else if (k > 0.03 && !q.leva) q.parado = 0; if (q.parado > 12) q.leva = true; q.em = { ...l };
  if (q.leva) { const v = m.getVelocity(), f = voa ? 0.62 : 0.38; tentar(() => { m.applyImpulse({ x: c.x * f - v.x, y: voa ? (sobe ? 0.4 : p.getRotation().x > 40 && quer ? -0.35 : 0) - v.y : sobe && m.isOnGround ? 0.55 : 0, z: c.z * f - v.z }); if (quer) m.setRotation({ x: 0, y: p.getRotation().y }); }, "conduzir"); } if (system.currentTick % 8 === 0 && k > 0.2) fx(p.dimension, "petalas", acima(l, 1)); } }, "montaria");
cada(40, () => { for (const p of jogadores()) for (const e of p.dimension.getEntities({ type: N + "cervo", location: p.location, maxDistance: 12 })) { curar(p, 1); fx(p.dimension, "petala", acima(e.location, 2)); } }, "cervo");
/** montado no dragão ou na fênix, o cristal vira sopro */
export function sopro(p) { const m = p.getComponent("minecraft:riding")?.entityRidingOn; if (!m || !VOA.test(m.typeId)) return false; const s = est(p); if ((s.cd.sopro ?? 0) > system.currentTick) return true; s.cd.sopro = system.currentTick + 26; som(p.dimension, "mob.enderdragon.growl", m.location, 1.4, 1); const grande = /dragao/.test(m.typeId); repetir(p, 14, 1, (i) => { if (!m.isValid) return false; const v = p.getViewDirection(), o = soma(acima(m.location, 1.6), v, 3.5); for (let k = 1; k < (grande ? 20 : 13); k += 3) { const c = soma(o, v, k); fx(p.dimension, k % 2 ? "estouro" : "petalas", c); if (i % 5 === 0) for (const e of inimigos(p, c, 2.8)) { ferir(p, e, grande ? 12 : 8); empurrar(e, v, 0.8, 0.2); } } }); if (grande) atirar(p, { de: soma(acima(m.location, 2), p.getViewDirection(), 5), dir: p.getViewDirection(), modelo: "meteoro", escala: 1, vel: 2, dano: 20, raio: 2.6, vida: 40, trilha: "estouro" }); return true; }
export { norm, sub, peito, system };
