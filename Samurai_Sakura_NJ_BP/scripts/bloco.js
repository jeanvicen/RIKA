// Virar um bloco de verdade: ele anda como bloco, para e se encaixa sozinho na grade, é sólido, e quem quebrar leva ele na mão.
// Nunca usa o modo espectador: o corpo dele só fica escondido, e a sobrevivência continua normal.
import { world, system, ItemStack, InputButton } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, acima, chao, bloco, vazio, corpoLeve, voltarAoCorpo, cabe, aviso, inv, mao, dist, peito, visual, remover, levar, setCfg, cfg, liquido, largar as soltaKagune } from "./nucleo.js";
import { BLOCOS } from "./dados.js";
import { seguir, soltarCamera } from "./camera.js";
import { controle, apertando } from "./voo.js";
import { pararLaco } from "./passos.js";
import { empunharOrbe } from "./formas.js";
import { poder } from "./registro.js";
import { voltarAoNormal } from "./formas.js";
import { ehBau, corpoDoBau, ladoDoBau, guardarCoisas, devolverCoisas, largar, separar, esvaziar } from "./bau.js";

const NAO = /air$|command_block|barrier|structure_|jigsaw|portal|moving_block|piston_arm|bed$|_door$|bedrock_border|light_block|copper_chest$|shulker_box|furnace|barrel|hopper|dispenser|dropper|sign|banner|skull|head$|water|lava|double_|spawner|vault|beacon|lectern|campfire|jukebox|frame/;
/** o corpo que anda: um cubo com as mesmas texturas do bloco */
function vestirCubo(p) { const b = est(p).bloco; if (ehBau(b.tipo)) { remover(b.e); b.e = corpoDoBau(p, b.tipo); b.e2 = p.dimension.id; return; } const t = BLOCOS[b.tipo.replace("minecraft:", "")] ?? BLOCOS.cherry_leaves; remover(b.e); b.e = visual(p.dimension, "bloco_vivo", p.location, 0, { giro: 0 }); if (b.e) ["lado", "topo", "fundo"].forEach((k, i) => b.e.setProperty(N + k, t[i])); b.e2 = p.dimension.id; }
/** troca o corpo pelo bloco */
export function virarBloco(p, tipo, perm) {
  const s = est(p); if (NAO.test(tipo)) return aviso(p, "§cEsse bloco eu não copio"); if (s.forma) voltarAoNormal(p, false);
  if (s.fora && s.fora !== "bloco") return aviso(p, "§dVolte ao corpo primeiro"); if (s.gigante || s.avatar || s.furia > 0) return aviso(p, "§dVolte ao normal primeiro"); soltaKagune.kagune(p);
  if (s.bloco) { desocupar(p); s.bloco.tipo = tipo; s.bloco.perm = perm; s.bloco.parado = 0; if (!ehBau(tipo)) largar(p); vestirCubo(p); fx(p.dimension, "estouro", acima(p.location, 0.5)); return; }
  pararLaco(p); empunharOrbe(p); fx(p.dimension, "estouro", acima(p.location, 1)); fx(p.dimension, "junta", acima(p.location, 0.8)); som(p.dimension, "break.cherry_leaves", p.location, 1, 1); corpoLeve(p, "bloco"); s.bloco = { tipo, perm, em: undefined, parado: 0 }; vestirCubo(p);
  aviso(p, "§dVocê é um bloco. §7Ande à vontade e pare: ele encaixa sozinho. Agache 2 vezes para voltar");
}
function desocupar(p) { const b = est(p).bloco; if (!b?.em) return; const k = bloco(b.dim, b.em); if (k && k.typeId === b.posto) { if (ehBau(b.posto)) guardarCoisas(p, k); tentar(() => k.setPermutation(b.antes), "desocupar"); } b.em = undefined; setCfg(p, "bloco_em", undefined); }
const LADOS = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]];
/** o melhor lugar perto dele: um buraco que pede um bloco ganha de um canto aberto */
function encaixe(dim, v) {
  const c = chao(acima(v, 0.1)), ok = (q) => { const b = bloco(dim, q); return b && vazio(b) && !liquido(b); }; let m = 99, r;
  for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) {
    const q = { x: c.x + x, y: c.y + y, z: c.z + z }; if (!ok(q)) continue; const apoio = LADOS.filter(([a, b, d]) => { const k = bloco(dim, { x: q.x + a, y: q.y + b, z: q.z + d }); return k && !vazio(k); }).length; if (!apoio) continue;
    const k = Math.hypot(q.x + 0.5 - v.x, (q.y - v.y) * 1.3, q.z + 0.5 - v.z) - (apoio >= 4 ? apoio * 0.38 : apoio * 0.06); if (k < m) { m = k; r = q; }
  }
  return r;
}
/** encaixa e deixa o corpo escondido em cima do próprio bloco */
function encaixar(p, v) {
  const b = est(p).bloco, d = p.dimension, k = bloco(d, v); if (!k || d.getPlayers({ location: k.center(), maxDistance: 0.95 }).some((q) => q.id !== p.id)) return;
  const giro = ehBau(b.tipo) ? ladoDoBau(p, b.tipo, d, v) : undefined; if (ehBau(b.tipo) && !giro) return;
  b.antes = k.permutation; b.dim = d; if (!tentar(() => { if (giro) k.setPermutation(giro); else if (b.perm) k.setPermutation(b.perm); else k.setType(b.tipo); return true; }, "encaixar")) return; b.posto = k.typeId; b.em = v; setCfg(p, "bloco_em", JSON.stringify({ d: d.id, ...v, t: b.posto }));
  if (giro) devolverCoisas(p, k); remover(b.e); b.e = undefined; const a = bloco(d, acima(v, 1)), c = bloco(d, acima(v, 2)); b.poleiro = a && c && vazio(a) && vazio(c) ? { x: v.x + 0.5, y: v.y + 1, z: v.z + 0.5 } : cabe(d, acima(v, 1)); p.clearVelocity(); p.teleport(b.poleiro); som(d, "dig.stone", v, 1.4, 0.35);
}
function desencaixar(p) { const b = est(p).bloco, v = b.em; desocupar(p); p.teleport({ x: v.x + 0.5, y: v.y, z: v.z + 0.5 }); b.parado = 0; vestirCubo(p); }
/** acompanha quem o carrega, um pouco acima da cabeça, sem atrapalhar os golpes */
export function carona(p, q) { const a = bloco(q.dimension, acima(q.location, 2.4)), v = acima(q.location, a && vazio(a) ? 2.3 : 0.1); if (q.dimension.id !== p.dimension.id) return p.teleport(v, { dimension: q.dimension }); p.clearVelocity(); p.teleport(v); }
cada(1, () => { for (const p of jogadores()) { const s = est(p), b = s.bloco; if (!b || s.fora !== "bloco") continue; const t = system.currentTick;
  if (b.mao) { const q = world.getEntity(b.mao); if (!q?.isValid) { b.mao = undefined; vestirCubo(p); continue; } if (t % 2 === 0) { carona(p, q); seguir(p, 1.5, 4, q.location); } if (t % 40 === 0) aviso(p, "§dVocê está na mão de quem te quebrou"); continue; }
  const c = controle(p), quer = Math.hypot(c.x, c.z) > 0.2 || apertando(p, InputButton.Jump);
  if (b.em) {
    if (b.dim.id !== p.dimension.id) { desocupar(p); vestirCubo(p); continue; }
    const k = bloco(b.dim, b.em); if (k && k.typeId !== b.posto) { const v = b.em; b.em = undefined; setCfg(p, "bloco_em", undefined); sairDoBloco(p, v); continue; }
    if (quer && !b.quieto) { desencaixar(p); continue; } if (t % 5 === 0 && dist(p.location, b.poleiro) > 0.6) p.teleport(b.poleiro);
    if (t % 2 === 0) seguir(p, 0.6, 3.6, { x: b.em.x + 0.5, y: b.em.y, z: b.em.z + 0.5 }); continue;
  }
  if (!b.e?.isValid || b.e2 !== p.dimension.id) vestirCubo(p); levar(b.e, p.location, ehBau(b.tipo) ? p.getRotation().y : 0); if (t % 2 === 0) seguir(p, 0.6, 3.6);
  const v = p.getVelocity(); b.parado = !quer && Math.hypot(v.x, v.z) < 0.05 && p.isOnGround ? b.parado + 1 : 0; if (b.parado >= 7) { const q = encaixe(p.dimension, p.location); if (q) encaixar(p, q); b.parado = 0; }
} }, "bloco vivo");
export function sairDoBloco(p, onde) { const s = est(p); if (!s.bloco) return; const c = onde ?? s.bloco.em ?? p.location; desocupar(p); tirarMarcado(p.id); remover(s.bloco.e); s.bloco = undefined; soltarCamera(p); const v = cabe(p.dimension, c); voltarAoCorpo(p, v); largar(p); fx(p.dimension, "explosao", acima(v, 1)); som(p.dimension, "place.cherry_leaves", v, 1, 1); }
/** saiu do mundo encaixado: o bloco dele não fica para trás */
export function limparBloco(p) { const g = cfg(p, "bloco_em", undefined); if (!g) return; setCfg(p, "bloco_em", undefined); tentar(() => { const o = JSON.parse(String(g)), k = world.getDimension(o.d).getBlock(o); if (k?.typeId === o.t && !esvaziar(k)) k.setType("minecraft:air"); }, "limpar bloco"); }
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { const b = est(p).bloco; if (!b?.em) return; const { dim, em, posto, antes } = b; system.run(() => { const k = bloco(dim, em); if (k?.typeId === posto) k.setPermutation(antes); }); });
const marca = (id) => [...String(id)].map((c) => "§" + (/[0-9]/.test(c) ? c : "f")).join("");
function tirarMarcado(id) { const m = marca(id); for (const q of world.getAllPlayers()) tentar(() => { const c = inv(q); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.getLore().includes(m)) c.setItem(i); }, "tirar marcado"); }
const donoDo = (dim, v) => jogadores().find((p) => { const b = est(p).bloco; return b?.em && b.dim.id === dim.id && b.em.x === v.x && b.em.y === v.y && b.em.z === v.z; });
world.beforeEvents.playerBreakBlock.subscribe((ev) => { const p = donoDo(ev.block.dimension, ev.block.location); if (!p) return; ev.cancel = true; const q = ev.player, b = est(p).bloco; if (q.id === p.id) return;
  system.run(() => tentar(() => { if (!p.isValid || !b.em) return; const it = new ItemStack(b.posto, 1); it.setLore([marca(p.id)]); som(b.dim, "dig.stone", b.em, 1, 1); desocupar(p); const v = inv(q); if (!mao(q)) v.setItem(q.selectedSlotIndex, it); else if (v.addItem(it)) { q.dimension.spawnItem(it, q.location); } b.mao = q.id; remover(b.e); b.e = undefined; }, "quebraram ele")); });
world.afterEvents.playerPlaceBlock.subscribe(({ player: q, block }) => tentar(() => { for (const p of jogadores()) { const b = est(p).bloco; if (b?.mao !== q.id || block.typeId !== b.posto) continue; const m = marca(p.id), c = inv(q); let tem = false; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.getLore().includes(m)) tem = true; if (tem) continue; b.mao = undefined; b.dim = block.dimension; b.em = { ...block.location }; b.antes = block.dimension.getBlock(acima(block.location, 1))?.isAir ? block.dimension.getBlock(acima(block.location, 1)).permutation : block.permutation; b.quieto = true; if (ehBau(b.posto)) { separar(block, false); devolverCoisas(p, block); } setCfg(p, "bloco_em", JSON.stringify({ d: block.dimension.id, ...block.location, t: b.posto })); { const a = acima(block.location, 1), k = block.dimension.getBlock(a), w = block.dimension.getBlock(acima(a, 1)); b.poleiro = k && w && vazio(k) && vazio(w) ? { x: a.x + 0.5, y: a.y, z: a.z + 0.5 } : cabe(block.dimension, a); } p.teleport(b.poleiro); aviso(p, "§dColocaram você no lugar"); depois(60, () => { if (est(p).bloco) est(p).bloco.quieto = false; }); return; } }, "colocaram ele"));
// alguém encostou outro baú nele: os dois continuam separados
world.afterEvents.playerPlaceBlock.subscribe(({ block }) => tentar(() => { if (!ehBau(block.typeId)) return; for (const p of jogadores()) { const b = est(p).bloco; if (b?.em && b.posto === block.typeId && b.dim.id === block.dimension.id && Math.abs(b.em.x - block.x) + Math.abs(b.em.y - block.y) + Math.abs(b.em.z - block.z) === 1) separar(bloco(b.dim, b.em)); } }, "baú do lado"));
export const prender = (p) => { const b = est(p).bloco; if (b) { b.quieto = !b.quieto; aviso(p, b.quieto ? "§dParado no lugar" : "§dSolto: ele acompanha você"); } };
export const POPULARES = [["Baú", "chest"], ["Baú com Armadilha", "trapped_chest"], ["Baú do End", "ender_chest"], ["Terra", "dirt"], ["Grama", "grass_block"], ["Pedra", "stone"], ["Pedregulho", "cobblestone"], ["Tábuas", "oak_planks"], ["Tronco", "oak_log"], ["Tronco de Cerejeira", "cherry_log"], ["Folhas de Cerejeira", "cherry_leaves"], ["Areia", "sand"], ["Cascalho", "gravel"], ["Vidro", "glass"], ["Tijolos", "brick_block"], ["Tijolos de Pedra", "stone_bricks"], ["Estante", "bookshelf"], ["Bancada", "crafting_table"], ["Dinamite", "tnt"], ["Abóbora", "pumpkin"], ["Melancia", "melon_block"], ["Feno", "hay_block"], ["Obsidiana", "obsidian"], ["Ferro", "iron_block"], ["Ouro", "gold_block"], ["Diamante", "diamond_block"], ["Esmeralda", "emerald_block"], ["Netherita", "netherite_block"], ["Minério de Diamante", "diamond_ore"], ["Netherrack", "netherrack"], ["Pedra Luminosa", "glowstone"], ["Neve", "snow"], ["Gelo Compacto", "packed_ice"], ["Lã Branca", "white_wool"], ["Lã Rosa", "pink_wool"], ["Pedra do End", "end_stone"], ["Ardósia", "deepslate"], ["Rocha-matriz", "bedrock"], ["Musgo", "moss_block"]];
export const olhando = (p) => p.getBlockFromViewDirection({ maxDistance: 32 })?.block;
export function copiarBloco(p) { const b = olhando(p); if (!b) return aviso(p, "§7Olhe para um bloco"); virarBloco(p, b.typeId, b.permutation); }
poder("Virar", "bloco_mira", "Virar o Bloco que Olho", "Copia o bloco da mira e encaixa no lugar", "petala", copiarBloco, 10, { solto: true });
export { N, soma, peito };
