// Lâmina Viva: ele vira a espada. Quem segura anda, olha e pula com o próprio corpo; a alma manda só nos golpes e nas respirações,
// e eles saem para onde quem segura estiver olhando.
import { world, system, InputPermissionCategory } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, acima, item, inv, dist, corpoLeve, voltarAoCorpo, cabe, aviso, curar, ef, inimigos, ferir, area, visual, levar, repetir, naMira, frente, remover, achaChao, mao, paraLonge, setCfg, cfg, rio, esfera, subida, peito, bloco, vazio, dar, veste } from "./nucleo.js";
import { seguir, soltarCamera } from "./camera.js";
import { atirar, emVolta } from "./projeteis.js";
import { carona } from "./bloco.js";
import { poder, PODERES } from "./registro.js";
import { tornado } from "./ataque.js";
import { cupula } from "./protecao.js";
import { risco, emendar } from "./espada.js";
import { acao, pararLaco } from "./passos.js";
import { empunharOrbe } from "./formas.js";
import { tecnicasDe, ESTILO, usarLamina } from "./laminas.js";
import { tela } from "./tela.js";
const ID = N + "espada_viva", dele = (it, p) => it?.typeId === ID && it.getDynamicProperty(N + "alma") === p.id;
/** finca a lâmina no chão: ela sobe girando, desce como um raio e floresce em volta */
function fincar(p, em, dim, espera) {
  const s = est(p), v = { x: em.x, y: achaChao(dim, em) ?? em.y, z: em.z }; remover(s.viva?.e);
  s.viva = { em: v, dim, e: visual(dim, "lamina_cravada", v, 0, { giro: p.getRotation().y }), pega: system.currentTick + espera, desde: system.currentTick };
  depois(19, () => { if (!p.isValid || !s.viva?.e?.isValid) return; fx(dim, "onda", v); fx(dim, "explosao", acima(v, 0.4)); fx(dim, "clarao_rosa", acima(v, 1)); fx(dim, "sopro_rosa", v); som(dim, "random.anvil_land", v, 1.5, 0.6); som(dim, "break.cherry_leaves", v, 0.8, 1.4); for (const e of inimigos(p, v, 3.5, dim)) { ferir(p, e, 12); paraLonge(e, v, 1, 0.35); } });
}
export function virarEspada(p) {
  const s = est(p); if (s.fora || s.forma || s.gigante || s.avatar || s.furia > 0) return aviso(p, "§dVolte ao normal primeiro"); if (s.virando) return; s.virando = true; const d = p.dimension; s.intocavel = system.currentTick + 30;
  acao(p, "virar_lamina"); fx(d, "sopro_rosa", p.location); som(d, "item.trident.riptide_1", p.location, 1.3, 1);
  repetir(p, 17, 1, (i) => { const l = p.location; if (i % 3 === 0) fx(d, "esteira", acima(l, 0.3 + i * 0.1)); if (i % 5 === 0) fx(d, "junta", acima(l, 1)); if (i > 9) fx(d, "fagulha_rosa", acima(l, 1.6)); }, () => {
    s.virando = undefined; if (s.fora || s.forma || s.gigante) return; const l = { ...p.location }; fx(d, "clarao_rosa", acima(l, 1.3)); fx(d, "estouro", acima(l, 1)); som(d, "item.trident.return", l, 1.2, 1); pararLaco(p); empunharOrbe(p); corpoLeve(p, "espada"); fincar(p, l, d, 26); aviso(p, "§dVocê é uma espada. §7Espere alguém encostar e pegar; agache 2 vezes para o menu"); });
}
/** entrega a lâmina na mão de quem chegou e sela o pacto */
function entregar(p, q) {
  const c = inv(q), i = !c.getItem(q.selectedSlotIndex) ? q.selectedSlotIndex : [...Array(c.size).keys()].find((k) => !c.getItem(k)); if (i === undefined) { aviso(q, "§7Abra um espaço para pegar a Lâmina Viva"); return false; }
  const s = est(p), it = item("espada_viva"); it.setDynamicProperty(N + "alma", p.id); it.nameTag = `§d${p.name}, a Lâmina Viva`; it.keepOnDeath = false; c.setItem(i, it); if (i < 9) q.selectedSlotIndex = i; remover(s.viva.e); s.viva.e = undefined; const d = q.dimension, l = q.location;
  acao(q, "respira"); fx(d, "sopro_rosa", l); fx(d, "clarao_rosa", acima(l, 1.4)); visual(d, "selo", acima(l, 0.05), 50, { escala: 3 }); som(d, "item.trident.return", l, 0.9, 1); som(d, "beacon.power", l, 1.6, 0.6); esfera(d, acima(l, 1), 4.5, 0.4, { qtd: 90, tempo: 1.1, giro: 520 }); subida(d, l, 2.2, { qtd: 40, alto: 3.4, luz: true });
  return true;
}
// ---------- o pacto ----------
/** solta quem segurava. em mundos da versão antiga, que travava o corpo dele, os controles voltam aqui */
export function libertar(q) { if (!q?.isValid) return; est(q).alma = undefined; if (!cfg(q, "pacto", false)) return; setCfg(q, "pacto", undefined); for (const k of [InputPermissionCategory.LateralMovement, InputPermissionCategory.Jump]) tentar(() => q.inputPermissions.setPermissionCategory(k, true), "libertar"); soltarCamera(q); }
export function pactuar(p, q) {
  const s = est(p); if (!s.viva || s.viva.pacto === q.id) return; s.viva.pacto = q.id; est(q).alma = p.id;
  const d = q.dimension; rio(d, acima(q.location, 3), acima(q.location, 1), { qtd: 60, tempo: 0.8, abre: 1.4 }); fx(d, "estouro", acima(q.location, 1)); som(d, "beacon.activate", q.location, 1.7, 0.8);
  p.onScreenDisplay.setTitle("§dPacto Selado", { subtitle: `§fVocê é a lâmina de ${q.name}`, fadeInDuration: 6, stayDuration: 44, fadeOutDuration: 12 }); aviso(p, "§7Bata para golpear, use o cristal para a técnica. §dAgache 2 vezes §7para o painel");
  q.onScreenDisplay.setTitle("§dPacto Selado", { subtitle: "§fAnde e mire: a lâmina luta por você", fadeInDuration: 6, stayDuration: 44, fadeOutDuration: 12 });
}
export function romper(p) { const s = est(p); if (!s.viva?.pacto) return; const q = world.getEntity(s.viva.pacto); s.viva.pacto = undefined; libertar(/** @type {any} */ (q)); }
/** golpe da alma: o corpo de quem segura faz a sequência inteira */
export function golpear(p) { const h = portador(p); if (!h) return; if (!h.segura) return naoSegura(p, h.q); emendar(h.q); }
const naoSegura = (p, q) => aviso(p, `§7${q.name} não está com a lâmina na mão agora`);
export const pactuado = (p) => { const q = est(p).viva?.pacto && world.getEntity(est(p).viva.pacto); return q?.isValid ? /** @type {any} */ (q) : undefined; };
/** o painel da lâmina: só golpes, respirações e ajudas. o corpo é de quem segura */
export function pacto(p) {
  const s = est(p), h = portador(p), i = s.viva?.arma ?? -1, qual = String(cfg(p, "respira2", "todas"));
  if (!h) return tela(p, "Lâmina Viva", "Esperando alguém pegar você.", [["Voltar ao normal", () => sairDaEspada(p)]]);
  tela(p, "Lâmina Viva", `Nas mãos de ${h.q.name}. Bater golpeia para onde essa pessoa olha.\nUsar o cristal solta: ${i < 0 ? "a próxima técnica" : AJUDAS[i][0]}.`, [["Voltar ao normal\nSair da espada", () => sairDaEspada(p)], ["Suprema\nA técnica mais forte da respiração", () => tecnicaDaAlma(p, true)],
    [`${qual === "todas" ? "» " : ""}Todas as respirações\nOs combos vêm misturados, sem trocar`, () => { setCfg(p, "respira2", "todas"); aviso(p, "§d✿ Todas as respirações"); }],
    ...Object.entries(ESTILO).map(([k, n]) => [`${qual === k ? "» " : ""}${n}\nCombos e técnicas pela mão de quem segura`, () => tela(p, n, "Toque para soltar.", [["Lutar só com esta", () => { setCfg(p, "respira2", k); aviso(p, "§d✿ " + n); }], ...tecnicasDe(k).map((id) => PODERES.get(id)).map((x) => [`${x.nome}\n${x.desc}`, () => peloCorpo(p, x), x.icone])], () => pacto(p))]),
    [`${i < 0 ? "» " : ""}O cristal solta a próxima técnica`, () => { s.viva.arma = -1; }], ...AJUDAS.map(([n], k) => [`${k === i ? "» " : ""}${n}`, () => { s.viva.arma = k; ajudar(p, k); }])]);
}
/** usar o cristal: a próxima técnica, ou a ajuda escolhida, pela mão de quem segura */
export function armada(p) { if (!portador(p)) return pacto(p); const i = est(p).viva.arma ?? -1; if (i < 0) tecnicaDaAlma(p, false); else ajudar(p, i); }
function tecnicaDaAlma(p, suprema) { const h = portador(p); if (!h) return; if (!h.segura) return naoSegura(p, h.q); usarLamina(h.q, suprema, p); }
function peloCorpo(p, x) { const h = portador(p); if (!h) return; if (!h.segura) return naoSegura(p, h.q); const cd = est(p).cd, t = system.currentTick; if ((cd[x.id] ?? 0) > t) return aviso(p, `§7${x.nome} volta em §f${((cd[x.id] - t) / 20).toFixed(1)}s`); cd[x.id] = t + x.cd; depois(2, () => h.q.isValid && x.f(h.q), "técnica da alma"); }

export function portador(p) { for (const q of world.getAllPlayers()) { if (q.id === p.id) continue; const c = tentar(() => inv(q), "inventário"); if (!c) continue; for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) return { q, i, segura: i === q.selectedSlotIndex }; } }
function recolher(p) { for (const q of world.getAllPlayers()) tentar(() => { const c = inv(q); for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) c.setItem(i); }, "recolher"); for (const e of tentar(() => p.dimension.getEntities({ type: "minecraft:item" }), "itens") ?? []) if (dele(e.getComponent("minecraft:item")?.itemStack, p)) e.remove(); }
export function sairDaEspada(p) { const s = est(p); if (!s.viva) return; romper(p); const v = cabe(p.dimension, s.viva.em ?? p.location); recolher(p); remover(s.viva.e); s.viva = undefined; soltarCamera(p); voltarAoCorpo(p, v); fx(p.dimension, "explosao", acima(v, 1)); som(p.dimension, "place.cherry_leaves", v, 1, 1); }
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (s.fora !== "espada" || !s.viva) continue; const h = portador(p), t = system.currentTick;
  if (h) {
    s.viva.falta = 0; s.viva.em = { ...h.q.location }; if (s.viva.com !== h.q.id) { romper(p); s.viva.com = h.q.id; s.viva.selaEm = undefined; aviso(p, `§f${h.q.name}§d está com você`); aviso(h.q, "§dA lâmina está viva §7e luta ao seu lado"); }
    if (s.viva.pacto && s.viva.pacto !== h.q.id) romper(p); if (!s.viva.pacto && t > (s.viva.selaEm ??= t + 20)) pactuar(p, h.q); carona(p, h.q); seguir(p, 1.7, 4.8, h.q.location, h.q);
    if (t % 40 === 0) { ef(h.q, "strength", 4, 1); ef(h.q, "speed", 4); ef(h.q, "resistance", 4, 1); if (s.viva.pacto) curar(h.q, 2); subida(h.q.dimension, h.q.location, 0.9, { qtd: 8, alto: 2.4 }); } continue; }
  const caiu = s.viva.com, dim = s.viva.dim ?? p.dimension; if (caiu) romper(p); s.viva.com = undefined; s.viva.selaEm = undefined;
  if (s.viva.e?.isValid) { const c = s.viva.em; s.viva.falta = 0; const k = Math.min(1, (t - s.viva.desde) / 26); seguir(p, 1.6 - k * 0.3, 5.2 - k * 0.8, c); if (p.dimension.id !== dim.id || dist(p.location, c) > 0.5) p.teleport(c, { dimension: dim }); if (t % 24 === 0) fx(dim, "brilho", acima(c, 1)); if (t >= s.viva.pega) { const q = dim.getPlayers({ location: c, maxDistance: 1.9 }).find((x) => x.id !== p.id && String(x.getGameMode()) !== "Spectator" && !est(x).fora); if (q && !entregar(p, q)) s.viva.pega = t + 30; } continue; }
  // quem segurava largou ou caiu: a lâmina solta se finca de novo onde parou
  const solta = p.dimension.getEntities({ type: "minecraft:item", location: s.viva.em, maxDistance: 40 }).find((x) => dele(x.getComponent("minecraft:item")?.itemStack, p));
  if (solta) { s.viva.em = { ...solta.location }; s.viva.falta = 0; if (solta.isOnGround || (s.viva.solta = (s.viva.solta ?? 0) + 1) > 16) { const em = { ...solta.location }; solta.remove(); fincar(p, em, p.dimension, 44); } }
  else if ((s.viva.falta = (s.viva.falta ?? 0) + 1) > (caiu ? 10 : 100)) { if (s.viva.falta > 100) { aviso(p, "§7A espada se perdeu; você voltou"); sairDaEspada(p); } } } }, "lâmina viva");
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { const id = p.id, com = est(p).viva?.pacto; if (com) system.run(() => libertar(/** @type {any} */ (world.getEntity(com)))); void id; });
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
  ["Tornado", (q) => { acao(q, "danca"); tornado(q, soma(q.location, frente(q), 6), 2.6, 120, 7); }], ["Força da primavera", (q) => { acao(q, "respira"); fx(q.dimension, "sopro_rosa", q.location); fx(q.dimension, "junta", acima(q.location, 1)); ef(q, "strength", 30, 3); ef(q, "speed", 30, 2); ef(q, "jump_boost", 30, 1); }], ["Marcar inimigo", (q) => { const a = naMira(q, 30); if (a) { ferir(q, a, 16); ef(a, "slowness", 5, 4); risco(q, acima(a.location, 1), { x: 0.5, y: 0.6, z: 0.6 }, 2); } }],
  ["Mil cortes", (q) => { acao(q, "danca"); som(q.dimension, "item.trident.riptide_2", q.location, 1.5, 1); repetir(q, 12, 2, (i) => { const w = { x: Math.cos(i * 1.1), y: Math.sin(i * 2) * 0.3, z: Math.sin(i * 1.1) }; risco(q, soma(acima(q.location, 1.1), w, 1.4), w, 1.8); area(q, q.location, 5.5, 6, { joga: 0.1 }); }, () => { fx(q.dimension, "explosao", acima(q.location, 1)); area(q, q.location, 6.5, 22, { joga: 1.2, cima: 0.4 }); }); }]];
export function ajudar(p, i) { const h = portador(p); if (!h) return aviso(p, "§7Ninguém está segurando você"); const s = est(p); if (!h.segura) return naoSegura(p, h.q); if ((s.cd.ajuda ?? 0) > system.currentTick) return; s.cd.ajuda = system.currentTick + 12; tentar(() => AJUDAS[i][1](h.q), "ajuda"); aviso(h.q, "§d✿ " + AJUDAS[i][0]); }
poder("Virar", "espada_viva", "Virar Espada", "Você sobe girando, vira a lâmina e finca no chão; quem pegar luta com você", "espada_viva", virarEspada, 20);
export { depois, visual, levar, bloco, vazio, peito };
