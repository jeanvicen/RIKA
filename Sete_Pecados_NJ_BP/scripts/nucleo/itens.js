// Itens que não se perdem: a peça da cabeça desbloqueia o Pecado e o item de controle sempre volta para o inventário.
import { world, system, ItemStack, ItemLockMode, EquipmentSlot } from "@minecraft/server";
import { N, tentar, cada, jogadores, pecados, tem, ativo, cabeca, fala, est, agora } from "./base.js";
import { part, som, peca, gesto, CIRCULO } from "./efeitos.js";

const bolsa = (p) => p.getComponent("minecraft:inventory").container;
export function cria(id, { nome, lore = [], trava = ItemLockMode.inventory } = {}) { const i = new ItemStack(id, 1); i.keepOnDeath = true; i.lockMode = trava; if (nome) i.nameTag = nome; i.setLore(lore); return i; }
function acha(p, ids) { const c = bolsa(p), r = []; for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it && ids.includes(it.typeId)) r.push({ i, it }); } return r; }
const cursor = (p) => tentar(() => p.getComponent("minecraft:cursor_inventory")?.item);
export function guarda(p, item) { const resto = bolsa(p).addItem(item); if (resto) p.dimension.spawnItem(resto, p.location); }

/** põe na cabeça a peça do Pecado; "qual" = índice em vestes (0 normal, 1+ transformações). O que estava lá vai para o inventário */
export function veste(p, x, qual = 0) {
  const eq = p.getComponent("minecraft:equippable"), at = eq.getEquipment(EquipmentSlot.Head), id = x.vestes[qual];
  if (at?.typeId === id) return;
  const era = ativo(p);
  for (const { i } of acha(p, x.vestes)) if (bolsa(p).getItem(i)?.lockMode !== ItemLockMode.none) bolsa(p).setItem(i, undefined);
  eq.setEquipment(EquipmentSlot.Head, cria(id, { nome: x.vesteNome, lore: x.vesteLore, trava: qual ? ItemLockMode.slot : ItemLockMode.inventory }));
  if (at && !x.vestes.includes(at.typeId)) { const o = [...pecados.values()].find((y) => y.vestes.includes(at.typeId)); guarda(p, o ? cria(o.vestes[0], { nome: o.vesteNome, lore: o.vesteLore }) : at); }
  if (era?.id !== x.id) { tentar(() => era?.aoTirar?.(p)); tentar(() => x.aoVestir?.(p)); est(p).usava = x.id; }
}
export function garante(p, c) { const v = acha(p, [c.id]); if (!v.length && cursor(p)?.typeId !== c.id) { bolsa(p).addItem(cria(c.id, c)); return true; } for (const { i } of v.slice(1)) bolsa(p).setItem(i, undefined); return false; }

export function desbloqueia(p, x) {
  p.setDynamicProperty(N + "tem_" + x.id, true);
  const v = acha(p, x.vestes);
  if (v.length) bolsa(p).setItem(v[0].i, undefined);
  if (x.vestes.includes(cabeca(p)?.typeId)) p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Head, undefined);   // vestiu à mão: troca pela permanente
  veste(p, x); garante(p, x.controle);
  const d = p.dimension, l = p.location; peca(d, "circulo", l, { escala: 0.9, vida: 2.6, cor: CIRCULO[x.circulo ?? "roxo"] }); part(d, "sobe", l, x.cor, 40, 1.4); part(d, "explode", { ...l, y: l.y + 1 }, x.cor, 30, 1.6); part(d, "clarao", { ...l, y: l.y + 1 }, x.cor, 1, 2);
  gesto(p, "desperta"); som(d, "beacon.activate", l, 1, 1.3); som(d, "random.levelup", l, 0.8, 1.2);
  tentar(() => p.onScreenDisplay.setTitle(x.titulo, { subtitle: x.subtitulo, fadeInDuration: 8, stayDuration: 50, fadeOutDuration: 14 }));
  for (const t of x.ensina ?? []) fala(p, t); tentar(() => x.aoDesbloquear?.(p));
}
export function esquece(p, x) { p.setDynamicProperty(N + "tem_" + x.id, undefined); tentar(() => x.aoTirar?.(p)); for (const { i } of acha(p, [...x.vestes, x.controle.id])) bolsa(p).setItem(i, undefined); if (x.vestes.includes(cabeca(p)?.typeId)) p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Head, undefined); }

function cuida(p) {
  const s = est(p), at = ativo(p), sumiu = (s.sumiu ??= {}), meus = [...pecados.values()].filter((x) => tem(p, x)).length;
  for (const x of pecados.values()) {
    const naCabeca = at?.id === x.id, v = acha(p, x.vestes);
    if (!tem(p, x)) { if (naCabeca || v.length || tentar(() => x.herdou?.(p), false)) desbloqueia(p, x); continue; }
    const presas = v.filter(({ it }) => it.lockMode !== ItemLockMode.none);
    // transformação fora da cabeça vira a peça normal; cópia repetida some; cópia solta (feita para um amigo) fica livre
    presas.forEach(({ i, it }, n) => { if (naCabeca || n > 0) bolsa(p).setItem(i, undefined); else if (it.typeId !== x.vestes[0]) bolsa(p).setItem(i, cria(x.vestes[0], { nome: x.vesteNome, lore: x.vesteLore })); });
    if (naCabeca) { const c = cabeca(p); if (c.lockMode === ItemLockMode.none || !c.keepOnDeath) p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Head, cria(c.typeId, { nome: x.vesteNome, lore: x.vesteLore, trava: c.typeId === x.vestes[0] ? ItemLockMode.inventory : ItemLockMode.slot })); }
    if (naCabeca || presas.length || x.vestes.includes(cursor(p)?.typeId)) sumiu[x.id] = 0;
    else if (++sumiu[x.id] >= 3 || !(sumiu[x.id] >= 0)) { sumiu[x.id] = 0; if (v.length) bolsa(p).setItem(v[0].i, undefined); bolsa(p).addItem(cria(x.vestes[0], { nome: x.vesteNome, lore: x.vesteLore })); }
    if (naCabeca || meus <= 2) garante(p, x.controle);   // com muitos Pecados, só a arma do que está em uso fica garantida
  }
  const era = s.usava, novo = ativo(p)?.id; if (era !== novo) { s.usava = novo; tentar(() => pecados.get(era)?.aoTirar?.(p)); tentar(() => pecados.get(novo)?.aoVestir?.(p)); }
}
const emPe = (p) => tentar(() => p.getComponent("minecraft:health").currentValue > 0, false);
cada(10, () => { for (const p of jogadores()) if (emPe(p) && agora() - (est(p).entrou ?? 0) > 20) tentar(() => cuida(p)); });
world.afterEvents.playerSpawn.subscribe(({ player: p }) => { est(p).entrou = agora(); });
world.afterEvents.playerInventoryItemChange.subscribe(({ player: p, itemStack: i }) => { if (!i) return; for (const x of pecados.values()) if (i.typeId === x.vestes[0] && !tem(p, x)) system.run(() => tentar(() => { if (emPe(p)) cuida(p); })); });
// tocar no item de controle já veste a peça do Pecado dele (ninguém precisa abrir o inventário no meio da briga)
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => { for (const x of pecados.values()) if (i?.typeId === x.controle.id && tem(p, x) && ativo(p)?.id !== x.id) tentar(() => veste(p, x)); });
