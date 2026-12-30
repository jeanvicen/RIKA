// Lâmina Viva: ele vira a espada. Quem segurar ganha a ajuda e os poderes dele.
import { world, system } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, acima, item, inv, dist, sairDoCorpo, voltarAoCorpo, cabe, aviso, curar, ef, inimigos, ferir, area, visual, levar, repetir, naMira, frente, remover, achaChao, mao, paraLonge } from "./nucleo.js";
import { seguir, soltarCamera } from "./camera.js";
import { atirar, emVolta } from "./projeteis.js";
import { poder } from "./registro.js";
import { tornado } from "./ataque.js";
import { cupula } from "./protecao.js";
import { risco } from "./espada.js";
import { acao } from "./passos.js";
const ID = N + "espada_viva", dele = (it, p) => it?.typeId === ID && it.getDynamicProperty(N + "alma") === p.id;
/** finca a lâmina no chão: ela sobe girando, desce como um raio e floresce em volta */
function fincar(p, em, dim, espera) {
  const s = est(p), v = { x: em.x, y: achaChao(dim, em) ?? em.y, z: em.z }; remover(s.viva?.e);
  s.viva = { em: v, dim, e: visual(dim, "lamina_cravada", v, 0, { giro: p.getRotation().y }), pega: system.currentTick + espera, desde: system.currentTick };
  depois(19, () => { if (!p.isValid || !s.viva?.e?.isValid) return; fx(dim, "onda", v); fx(dim, "explosao", acima(v, 0.4)); fx(dim, "clarao_rosa", acima(v, 1)); fx(dim, "sopro_rosa", v); som(dim, "random.anvil_land", v, 1.5, 0.6); som(dim, "break.cherry_leaves", v, 0.8, 1.4); for (const e of inimigos(p, v, 3.5, dim)) { ferir(p, e, 12); paraLonge(e, v, 1, 0.35); } });
}
export function virarEspada(p) {
  const s = est(p); if (s.fora || s.forma || s.gigante) return aviso(p, "§dVolte ao normal primeiro"); if (s.virando) return; s.virando = true; const d = p.dimension; s.intocavel = system.currentTick + 30;
  acao(p, "virar_lamina"); fx(d, "sopro_rosa", p.location); som(d, "item.trident.riptide_1", p.location, 1.3, 1);
  repetir(p, 17, 1, (i) => { const l = p.location; if (i % 3 === 0) fx(d, "esteira", acima(l, 0.3 + i * 0.1)); if (i % 5 === 0) fx(d, "junta", acima(l, 1)); if (i > 9) fx(d, "fagulha_rosa", acima(l, 1.6)); }, () => {
    s.virando = undefined; if (s.fora || s.forma || s.gigante) return; const l = { ...p.location }; fx(d, "clarao_rosa", acima(l, 1.3)); fx(d, "estouro", acima(l, 1)); som(d, "item.trident.return", l, 1.2, 1); sairDoCorpo(p, "espada"); fincar(p, l, d, 26); aviso(p, "§dVocê é uma espada. §7Espere alguém encostar e pegar; agache 2 vezes para o menu"); });
}
/** entrega a lâmina na mão de quem chegou */
function entregar(p, q) {
  const c = inv(q), i = !c.getItem(q.selectedSlotIndex) ? q.selectedSlotIndex : [...Array(c.size).keys()].find((k) => !c.getItem(k)); if (i === undefined) { aviso(q, "§7Abra um espaço para pegar a Lâmina Viva"); return false; }
  const s = est(p), it = item("espada_viva"); it.setDynamicProperty(N + "alma", p.id); it.nameTag = `§d${p.name}, a Lâmina Viva`; it.keepOnDeath = false; c.setItem(i, it); if (i < 9) q.selectedSlotIndex = i; remover(s.viva.e); s.viva.e = undefined; const d = q.dimension, l = q.location;
  acao(q, "respira"); fx(d, "sopro_rosa", l); fx(d, "clarao_rosa", acima(l, 1.4)); fx(d, "junta", acima(l, 1)); visual(d, "selo", acima(l, 0.05), 34, { escala: 2 }); som(d, "item.trident.return", l, 0.9, 1); som(d, "beacon.power", l, 1.6, 0.6); return true;
}
export function portador(p) { for (const q of world.getAllPlayers()) { if (q.id === p.id) continue; const c = tentar(() => inv(q), "inventário"); if (!c) continue; for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) return { q, i, segura: i === q.selectedSlotIndex }; } }
function recolher(p) { for (const q of world.getAllPlayers()) tentar(() => { const c = inv(q); for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) c.setItem(i); }, "recolher"); for (const e of tentar(() => p.dimension.getEntities({ type: "minecraft:item" }), "itens") ?? []) if (dele(e.getComponent("minecraft:item")?.itemStack, p)) e.remove(); }
export function sairDaEspada(p) { const s = est(p); if (!s.viva) return; const v = cabe(p.dimension, s.viva.em ?? p.location); recolher(p); remover(s.viva.e); s.viva = undefined; soltarCamera(p); voltarAoCorpo(p, v); fx(p.dimension, "explosao", acima(v, 1)); som(p.dimension, "place.cherry_leaves", v, 1, 1); }
cada(4, () => { for (const p of jogadores()) { const s = est(p); if (s.fora !== "espada" || !s.viva) continue; const h = portador(p);
  if (h) { s.viva.falta = 0; s.viva.em = { ...h.q.location }; if (s.viva.com !== h.q.id) { s.viva.com = h.q.id; aviso(p, `§f${h.q.name}§d está com você`); aviso(h.q, "§dA lâmina está viva §7e luta ao seu lado"); } if (p.dimension.id !== h.q.dimension.id || dist(p.location, h.q.location) > 5) p.teleport(acima(h.q.location, 1.6), { dimension: h.q.dimension }); seguir(p, 1.5, 4.5, h.q.location); if (h.segura && system.currentTick % 40 === 0) { ef(h.q, "strength", 4, 1); ef(h.q, "speed", 4); ef(h.q, "resistance", 4); fx(h.q.dimension, "petalas", acima(h.q.location, 1)); } continue; }
  const caiu = s.viva.com, dim = s.viva.dim ?? p.dimension, t = system.currentTick; s.viva.com = undefined;
  if (s.viva.e?.isValid) { const c = s.viva.em; s.viva.falta = 0; const k = Math.min(1, (t - s.viva.desde) / 26); seguir(p, 1.6 - k * 0.3, 5.2 - k * 0.8, c); if (dist(p.location, c) > 6 || p.dimension.id !== dim.id) p.teleport(acima(c, 1), { dimension: dim }); if (t % 24 === 0) fx(dim, "brilho", acima(c, 1)); if (t >= s.viva.pega) { const q = dim.getPlayers({ location: c, maxDistance: 1.9 }).find((x) => x.id !== p.id && String(x.getGameMode()) !== "Spectator" && !est(x).fora); if (q && !entregar(p, q)) s.viva.pega = t + 30; } continue; }
  // quem segurava largou ou caiu: a lâmina solta se finca de novo onde parou
  const solta = p.dimension.getEntities({ type: "minecraft:item", location: s.viva.em, maxDistance: 40 }).find((x) => dele(x.getComponent("minecraft:item")?.itemStack, p));
  if (solta) { s.viva.em = { ...solta.location }; s.viva.falta = 0; if (solta.isOnGround || (s.viva.solta = (s.viva.solta ?? 0) + 1) > 8) { const em = { ...solta.location }; solta.remove(); fincar(p, em, p.dimension, 44); } }
  else if ((s.viva.falta = (s.viva.falta ?? 0) + 1) > (caiu ? 5 : 60)) { if (s.viva.falta > 60) { aviso(p, "§7A espada se perdeu; você voltou"); sairDaEspada(p); } } } }, "lâmina viva");
// lâmina guardada num baú depois que ele voltou ao corpo: não sobra cópia na mão de ninguém
cada(20, () => { for (const q of jogadores()) { const it = mao(q), a = it?.typeId === ID && it.getDynamicProperty(N + "alma"); if (!a) continue; const p = world.getAllPlayers().find((x) => x.id === a); if (!p || est(p).fora !== "espada") { inv(q).setItem(q.selectedSlotIndex); fx(q.dimension, "estouro", acima(q.location, 1)); } } }, "lâmina sem alma");
// a alma luta junto: cada golpe de quem segura solta duas pétalas, e o quinto é o corte dos dois
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: q, hitEntity: e }) => tentar(() => {
  if (q?.typeId !== "minecraft:player" || !e?.isValid) return; const a = mao(/** @type {any} */ (q))?.typeId === ID && mao(/** @type {any} */ (q)).getDynamicProperty(N + "alma"); if (!a) return; const s = est(q), t = system.currentTick; if ((s.ecoAte ?? 0) > t) return; s.ecoAte = t + 7; s.eco = (s.eco ?? 0) + 1; const f = frente(q);
  for (const l of [-1, 1]) atirar(q, { de: { x: q.location.x - f.z * l, y: q.location.y + 1.9, z: q.location.z + f.x * l }, dir: { x: f.x - f.z * l * 0.8, y: 0.3, z: f.z + f.x * l * 0.8 }, alvo: e, vel: 0.9, curva: 0.5, dano: 5, vida: 30 });
  if (s.eco % 5 === 0) { const v = { ...e.location }; som(q.dimension, "item.trident.thunder", v, 1.8, 0.4); for (const k of [-1, 1]) risco(q, acima(v, 1), f, 2.1, { inc: 45 * k, vira: k > 0 }); fx(q.dimension, "sopro_rosa", v); area(q, v, 3.4, 12, { joga: 0.6, cima: 0.35 }); }
}, "eco da alma"));
/** poderes que ele solta de dentro da espada, em nome de quem segura */
/** @type {any[][]} */
export const AJUDAS = [["Curar", (q) => { acao(q, "conjurar"); curar(q, 10); fx(q.dimension, "junta", acima(q.location, 1)); }], ["Escudo de flores", (q) => { acao(q, "selo"); cupula(q, 100); ef(q, "resistance", 5, 4); }], ["Lâminas voando", (q) => { acao(q, "apontar"); for (let i = 0; i < 9; i++) atirar(q, { de: emVolta(q.location, i, 9, 1.4, 1.6), alvo: inimigos(q, q.location, 24)[i % 3], dir: q.getViewDirection(), dano: 12, vel: 1.5, curva: 0.4 }); }], ["Corte gigante", (q) => { const v = q.getViewDirection(); atirar(q, { de: soma(acima(q.location, 1.1), v, 1.4), dir: v, modelo: "corte", escala: 3, vel: 1.5, vida: 30, dano: 26, raio: 3, fura: true, trilha: "petalas" }); }],
  ["Tornado", (q) => { acao(q, "danca"); tornado(q, soma(q.location, frente(q), 6), 2.6, 120, 7); }], ["Força da primavera", (q) => { acao(q, "respira"); fx(q.dimension, "sopro_rosa", q.location); fx(q.dimension, "junta", acima(q.location, 1)); ef(q, "strength", 30, 3); ef(q, "speed", 30, 2); ef(q, "jump_boost", 30, 1); }], ["Arrancada", (q) => { acao(q, "estocada"); const v = q.getViewDirection(); q.applyKnockback({ x: v.x * 3.6, z: v.z * 3.6 }, 0.25 + v.y * 0.6); repetir(q, 8, 1, () => { fx(q.dimension, "rastro", acima(q.location, 1)); area(q, q.location, 2.4, 6); }); }], ["Marcar inimigo", (q) => { const a = naMira(q, 30); if (a) { ferir(q, a, 16); ef(a, "slowness", 5, 4); risco(q, acima(a.location, 1), { x: 0.5, y: 0.6, z: 0.6 }, 2); } }],
  ["Mil cortes", (q) => { acao(q, "danca"); som(q.dimension, "item.trident.riptide_2", q.location, 1.5, 1); repetir(q, 12, 2, (i) => { const w = { x: Math.cos(i * 1.1), y: Math.sin(i * 2) * 0.3, z: Math.sin(i * 1.1) }; risco(q, soma(acima(q.location, 1.1), w, 1.4), w, 1.8); area(q, q.location, 5.5, 6, { joga: 0.1 }); }, () => { fx(q.dimension, "explosao", acima(q.location, 1)); area(q, q.location, 6.5, 22, { joga: 1.2, cima: 0.4 }); }); }],
  ["Voar juntos", (q) => { acao(q, "conjurar"); q.applyKnockback({ x: 0, z: 0 }, 1.25); fx(q.dimension, "redemoinho_grande", q.location); depois(16, () => { if (!q.isValid) return; ef(q, "slow_falling", 12); const v = q.getViewDirection(); q.applyKnockback({ x: v.x * 2.4, z: v.z * 2.4 }, 0.3); }); }]];
export function ajudar(p, i) { const h = portador(p); if (!h?.segura) return aviso(p, "§7Ninguém está segurando você"); const s = est(p); if ((s.cd.ajuda ?? 0) > system.currentTick) return; s.cd.ajuda = system.currentTick + 12; tentar(() => AJUDAS[i][1](h.q), "ajuda"); aviso(h.q, "§d✿ " + AJUDAS[i][0]); }
poder("Virar", "espada_viva", "Virar Espada", "Você sobe girando, vira a lâmina e finca no chão; quem pegar luta com você", "espada_viva", virarEspada, 20);
export { depois, visual, levar };
