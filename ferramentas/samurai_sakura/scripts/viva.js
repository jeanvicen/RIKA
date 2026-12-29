// Lâmina Viva: ele vira a espada. Quem segurar ganha a ajuda e os poderes dele.
import { world, system } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, acima, item, inv, dist, sairDoCorpo, voltarAoCorpo, cabe, aviso, curar, ef, inimigos, ferir, area, visual, levar, repetir, naMira, frente } from "./nucleo.js";
import { seguir, soltarCamera } from "./camera.js";
import { atirar, emVolta } from "./projeteis.js";
import { poder } from "./registro.js";
import { tornado } from "./ataque.js";
import { cupula } from "./protecao.js";
import { risco } from "./espada.js";
const ID = N + "espada_viva", dele = (it, p) => it?.typeId === ID && it.getDynamicProperty(N + "alma") === p.id;
export function virarEspada(p) {
  const s = est(p); if (s.fora || s.forma || s.gigante) return aviso(p, "§dVolte ao normal primeiro"); const d = p.dimension, l = { ...p.location };
  fx(d, "redemoinho_grande", l); fx(d, "junta", acima(l, 1)); som(d, "item.trident.return", l, 1.2, 1); const it = item("espada_viva"); it.setDynamicProperty(N + "alma", p.id); it.nameTag = `§d${p.name}, a Lâmina Viva`; it.keepOnDeath = false; sairDoCorpo(p, "espada"); s.viva = { em: { ...l }, dim: d }; const e = d.spawnItem(it, acima(l, 0.8)); e.clearVelocity(); fx(d, "explosao", acima(l, 1)); aviso(p, "§dVocê é uma espada. §7Espere alguém pegar; agache 2 vezes para o menu");
}
export function portador(p) { for (const q of world.getAllPlayers()) { if (q.id === p.id) continue; const c = tentar(() => inv(q), "inventário"); if (!c) continue; for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) return { q, i, segura: i === q.selectedSlotIndex }; } }
function recolher(p) { for (const q of world.getAllPlayers()) tentar(() => { const c = inv(q); for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) c.setItem(i); }, "recolher"); for (const e of tentar(() => p.dimension.getEntities({ type: "minecraft:item" }), "itens") ?? []) if (dele(e.getComponent("minecraft:item")?.itemStack, p)) e.remove(); }
export function sairDaEspada(p) { const s = est(p); if (!s.viva) return; const v = cabe(p.dimension, s.viva.em ?? p.location); recolher(p); s.viva = undefined; soltarCamera(p); voltarAoCorpo(p, v); fx(p.dimension, "explosao", acima(v, 1)); som(p.dimension, "place.cherry_leaves", v, 1, 1); }
cada(4, () => { for (const p of jogadores()) { const s = est(p); if (s.fora !== "espada" || !s.viva) continue; const h = portador(p);
  if (h) { s.viva.falta = 0; s.viva.em = { ...h.q.location }; if (s.viva.com !== h.q.id) { s.viva.com = h.q.id; aviso(p, `§f${h.q.name}§d está com você`); aviso(h.q, "§dA lâmina está viva §7e luta ao seu lado"); } if (p.dimension.id !== h.q.dimension.id || dist(p.location, h.q.location) > 5) p.teleport(acima(h.q.location, 1.6), { dimension: h.q.dimension }); seguir(p, 1.5, 4.5, h.q.location); if (h.segura && system.currentTick % 40 === 0) { ef(h.q, "strength", 4, 1); ef(h.q, "speed", 4); ef(h.q, "resistance", 4); fx(h.q.dimension, "petalas", acima(h.q.location, 1)); } continue; }
  s.viva.com = undefined; const e = p.dimension.getEntities({ type: "minecraft:item", location: s.viva.em, maxDistance: 40 }).find((x) => dele(x.getComponent("minecraft:item")?.itemStack, p));
  if (e) { s.viva.falta = 0; s.viva.em = { ...e.location }; seguir(p, 0.6, 3.6, e.location); if (dist(p.location, e.location) > 6) p.teleport(acima(e.location, 1)); if (system.currentTick % 12 === 0) { fx(p.dimension, "petalas", e.location); fx(p.dimension, "brilho", acima(e.location, 0.4)); } }
  else if ((s.viva.falta = (s.viva.falta ?? 0) + 1) > 100) { aviso(p, "§7A espada se perdeu; você voltou"); sairDaEspada(p); } } }, "lâmina viva");
/** poderes que ele solta de dentro da espada, em nome de quem segura */
/** @type {any[][]} */
export const AJUDAS = [["Curar", (q) => { curar(q, 10); fx(q.dimension, "junta", acima(q.location, 1)); }], ["Escudo de flores", (q) => { cupula(q, 100); ef(q, "resistance", 5, 4); }], ["Lâminas voando", (q) => { for (let i = 0; i < 9; i++) atirar(q, { de: emVolta(q.location, i, 9, 1.4, 1.6), alvo: inimigos(q, q.location, 24)[i % 3], dir: q.getViewDirection(), dano: 12, vel: 1.5, curva: 0.4 }); }], ["Corte gigante", (q) => { const v = q.getViewDirection(); atirar(q, { de: soma(acima(q.location, 1.1), v, 1.4), dir: v, modelo: "corte", escala: 3, vel: 1.5, vida: 30, dano: 26, raio: 3, fura: true, trilha: "petalas" }); }],
  ["Tornado", (q) => tornado(q, soma(q.location, frente(q), 6), 2.6, 120, 7)], ["Força da primavera", (q) => { ef(q, "strength", 30, 3); ef(q, "speed", 30, 2); ef(q, "jump_boost", 30, 1); }], ["Arrancada", (q) => { const v = q.getViewDirection(); q.applyKnockback({ x: v.x * 3.6, z: v.z * 3.6 }, 0.25 + v.y * 0.6); repetir(q, 8, 1, () => { fx(q.dimension, "rastro", acima(q.location, 1)); area(q, q.location, 2.4, 6); }); }], ["Marcar inimigo", (q) => { const a = naMira(q, 30); if (a) { ferir(q, a, 16); ef(a, "slowness", 5, 4); risco(q, acima(a.location, 1), { x: 0.5, y: 0.6, z: 0.6 }, 2); } }]];
export function ajudar(p, i) { const h = portador(p); if (!h?.segura) return aviso(p, "§7Ninguém está segurando você"); const s = est(p); if ((s.cd.ajuda ?? 0) > system.currentTick) return; s.cd.ajuda = system.currentTick + 12; tentar(() => AJUDAS[i][1](h.q), "ajuda"); aviso(h.q, "§d✿ " + AJUDAS[i][0]); }
poder("Virar", "espada_viva", "Virar Espada", "Você cai no chão como uma lâmina de pétalas; quem pegar ganha seus poderes", "espada_viva", virarEspada, 20);
export { depois, visual, levar };
