// Virar um bloco de verdade: anda, encaixa sozinho na grade, é sólido, e quem quebrar leva ele na mão.
import { world, system, ItemStack } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, acima, chao, bloco, vazio, sairDoCorpo, voltarAoCorpo, cabe, aviso, inv, mao, dist, peito } from "./nucleo.js";
import { seguir, soltarCamera } from "./camera.js";
import { poder } from "./registro.js";
import { voltarAoNormal } from "./formas.js";

const NAO = /air$|command_block|barrier|structure_|jigsaw|portal|moving_block|piston_arm|bed$|_door$|bedrock_border|light_block|chest$|shulker_box|furnace|barrel|hopper|dispenser|dropper|sign|banner|skull|head$|water|lava|double_|spawner|vault|beacon|lectern|campfire|jukebox|frame/;
/** troca o corpo pelo bloco */
export function virarBloco(p, tipo, perm) {
  const s = est(p); if (NAO.test(tipo)) return aviso(p, "§cEsse bloco eu não copio"); if (s.forma) voltarAoNormal(p, false);
  if (s.fora && s.fora !== "bloco") return aviso(p, "§dVolte ao corpo primeiro");
  if (s.bloco) { desocupar(p); s.bloco.tipo = tipo; s.bloco.perm = perm; return; }
  fx(p.dimension, "estouro", acima(p.location, 1)); fx(p.dimension, "junta", acima(p.location, 0.8)); som(p.dimension, "break.cherry_leaves", p.location, 1, 1); sairDoCorpo(p, "bloco"); s.bloco = { tipo, perm, em: undefined };
  aviso(p, "§dVocê é um bloco. §7Ande: ele encaixa sozinho. Agache 2 vezes para o menu");
}
function desocupar(p) { const b = est(p).bloco; if (!b?.em) return; const k = bloco(b.dim, b.em); if (k && k.typeId === b.posto) tentar(() => k.setPermutation(b.antes), "desocupar"); b.em = undefined; }
/** o melhor lugar perto dele: vazio, apoiado em alguma coisa, de preferência no chão */
function encaixe(dim, v) {
  const c = chao(v), ok = (q) => { const b = bloco(dim, q); return b && vazio(b) && !b.isLiquid; }; let q = c;
  if (!ok(q)) { let m = 99, r; for (let x = -2; x <= 2; x++) for (let y = -2; y <= 2; y++) for (let z = -2; z <= 2; z++) { const t = { x: c.x + x, y: c.y + y, z: c.z + z }, k = Math.abs(x) + Math.abs(y) * 0.9 + Math.abs(z); if (k < m && ok(t)) { m = k; r = t; } } if (!r) return; q = r; }
  const lados = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]], apoio = (t) => lados.some(([x, y, z]) => !vazio(bloco(dim, { x: t.x + x, y: t.y + y, z: t.z + z })));
  for (let i = 0; i < 14 && !apoio(q) && ok({ ...q, y: q.y - 1 }); i++) q = { ...q, y: q.y - 1 }; return q;
}
cada(2, () => { for (const p of jogadores()) { const s = est(p), b = s.bloco; if (!b || s.fora !== "bloco") continue;
  if (b.mao) { const dono = world.getEntity(b.mao); if (!dono?.isValid) { b.mao = undefined; continue; } if (dono.dimension.id !== p.dimension.id || dist(dono.location, p.location) > 6) p.teleport(acima(dono.location, 1.5), { dimension: dono.dimension }); seguir(p, 1.5, 4, dono.location); if (system.currentTick % 40 === 0) aviso(p, `§dVocê está na mão de §f${dono.typeId === "minecraft:player" ? "quem te quebrou" : "alguém"}`); continue; }
  if (b.em && b.dim.id === p.dimension.id) { const k = bloco(b.dim, b.em); if (k && k.typeId !== b.posto) { const c = b.em; b.em = undefined; sairDoBloco(p, c); continue; } }
  const v = b.quieto ? b.em : encaixe(p.dimension, p.location); if (v && (!b.em || v.x !== b.em.x || v.y !== b.em.y || v.z !== b.em.z || b.dim.id !== p.dimension.id)) { desocupar(p); const k = bloco(p.dimension, v); if (k) { b.antes = k.permutation; b.dim = p.dimension; tentar(() => { if (b.perm) k.setPermutation(b.perm); else k.setType(b.tipo); b.posto = k.typeId; b.em = v; }, "encaixar"); som(p.dimension, "dig.stone", v, 1.4, 0.25); } }
  if (b.em) seguir(p, 0.6, 3.4, { x: b.em.x + 0.5, y: b.em.y, z: b.em.z + 0.5 });
} }, "bloco vivo");
export function sairDoBloco(p, onde) { const s = est(p); if (!s.bloco) return; const c = onde ?? s.bloco.em ?? p.location; desocupar(p); tirarMarcado(p.id); s.bloco = undefined; soltarCamera(p); const v = cabe(p.dimension, c); voltarAoCorpo(p, v); fx(p.dimension, "explosao", acima(v, 1)); som(p.dimension, "place.cherry_leaves", v, 1, 1); }
const marca = (id) => [...String(id)].map((c) => "§" + (/[0-9]/.test(c) ? c : "f")).join("");
function tirarMarcado(id) { const m = marca(id); for (const q of world.getAllPlayers()) tentar(() => { const c = inv(q); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.getLore().includes(m)) c.setItem(i); }, "tirar marcado"); }
const donoDo = (dim, v) => jogadores().find((p) => { const b = est(p).bloco; return b?.em && b.dim.id === dim.id && b.em.x === v.x && b.em.y === v.y && b.em.z === v.z; });
world.beforeEvents.playerBreakBlock.subscribe((ev) => { const p = donoDo(ev.block.dimension, ev.block.location); if (!p) return; ev.cancel = true; const q = ev.player, b = est(p).bloco; if (q.id === p.id) return;
  system.run(() => tentar(() => { if (!p.isValid || !b.em) return; const it = new ItemStack(b.posto, 1); it.setLore([marca(p.id)]); som(b.dim, "dig.stone", b.em, 1, 1); desocupar(p); const v = inv(q); if (!mao(q)) v.setItem(q.selectedSlotIndex, it); else if (v.addItem(it)) { q.dimension.spawnItem(it, q.location); } b.mao = q.id; }, "quebraram ele")); });
world.afterEvents.playerPlaceBlock.subscribe(({ player: q, block }) => tentar(() => { for (const p of jogadores()) { const b = est(p).bloco; if (b?.mao !== q.id || block.typeId !== b.posto) continue; const m = marca(p.id), c = inv(q); let tem = false; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.getLore().includes(m)) tem = true; if (tem) continue; b.mao = undefined; b.dim = block.dimension; b.em = { ...block.location }; b.antes = block.dimension.getBlock(acima(block.location, 1))?.isAir ? block.dimension.getBlock(acima(block.location, 1)).permutation : block.permutation; b.quieto = true; p.teleport(peito(q)); aviso(p, "§dColocaram você no lugar"); depois(60, () => { if (est(p).bloco) est(p).bloco.quieto = false; }); return; } }, "colocaram ele"));
export const prender = (p) => { const b = est(p).bloco; if (b) { b.quieto = !b.quieto; aviso(p, b.quieto ? "§dParado no lugar" : "§dSolto: ele acompanha você"); } };
export const POPULARES = [["Terra", "dirt"], ["Grama", "grass_block"], ["Pedra", "stone"], ["Pedregulho", "cobblestone"], ["Tábuas", "oak_planks"], ["Tronco", "oak_log"], ["Tronco de Cerejeira", "cherry_log"], ["Folhas de Cerejeira", "cherry_leaves"], ["Areia", "sand"], ["Cascalho", "gravel"], ["Vidro", "glass"], ["Tijolos", "brick_block"], ["Tijolos de Pedra", "stone_bricks"], ["Estante", "bookshelf"], ["Bancada", "crafting_table"], ["Dinamite", "tnt"], ["Abóbora", "pumpkin"], ["Melancia", "melon_block"], ["Feno", "hay_block"], ["Obsidiana", "obsidian"], ["Ferro", "iron_block"], ["Ouro", "gold_block"], ["Diamante", "diamond_block"], ["Esmeralda", "emerald_block"], ["Netherita", "netherite_block"], ["Minério de Diamante", "diamond_ore"], ["Netherrack", "netherrack"], ["Pedra Luminosa", "glowstone"], ["Neve", "snow"], ["Gelo Compacto", "packed_ice"], ["Lã Branca", "white_wool"], ["Lã Rosa", "pink_wool"], ["Pedra do End", "end_stone"], ["Ardósia", "deepslate"], ["Rocha-matriz", "bedrock"], ["Musgo", "moss_block"]];
export const olhando = (p) => p.getBlockFromViewDirection({ maxDistance: 32 })?.block;
export function copiarBloco(p) { const b = olhando(p); if (!b) return aviso(p, "§7Olhe para um bloco"); virarBloco(p, b.typeId, b.permutation); }
poder("Virar", "bloco_mira", "Virar o Bloco que Olho", "Copia o bloco da mira e encaixa no lugar", "petala", copiarBloco, 10, { solto: true });
export { N, soma };
