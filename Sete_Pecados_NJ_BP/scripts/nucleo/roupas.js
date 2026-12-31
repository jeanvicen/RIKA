// Roupas dos Pecados: vão no peito, cobrem o corpo todo e não se perdem. O que estava vestido antes volta para o inventário.
import { EquipmentSlot, ItemLockMode } from "@minecraft/server";
import { N, tentar, cada, jogadores, aviso, equipado, ativo, peito } from "./base.js";
import { part, som, gesto } from "./efeitos.js";
import { cria, guarda } from "./itens.js";

/** id do item -> { pecado, nome } */
export const ROUPAS = new Map();
export const registraRoupas = (pecado, lista) => { for (const [k, nome] of lista) ROUPAS.set(N + "roupa_" + k, { pecado, nome }); };
export const vestida = (p) => { const i = equipado(p, EquipmentSlot.Chest)?.typeId; return ROUPAS.has(i) ? i : undefined; };
const faz = (id) => cria(id, { nome: "§f" + ROUPAS.get(id).nome, lore: ["§7Roupa permanente do 7 Pecados NJ"], trava: ItemLockMode.slot });

export function vesteRoupa(p, id, quieto) {
  const eq = p.getComponent("minecraft:equippable"), at = eq.getEquipment(EquipmentSlot.Chest); if (at?.typeId === id) return;
  if (at && !ROUPAS.has(at.typeId)) guarda(p, at);
  eq.setEquipment(EquipmentSlot.Chest, id ? faz(id) : undefined); p.setDynamicProperty(N + "roupa", id);
  if (quieto) return; gesto(p, id ? "danca" : "conjura"); part(p.dimension, "explode", peito(p), ativo(p)?.cor ?? "luz", 26, 1); part(p.dimension, "sobe", p.location, ativo(p)?.cor ?? "luz", 20, 0.7); som(p.dimension, "armor.equip_leather", p.location, 1, 1); if (id) aviso(p, "§f" + ROUPAS.get(id).nome);
}
/** tira a roupa do Pecado sem esquecer qual era (rasgou); revesteRoupa devolve */
export function despe(p) { const id = vestida(p); if (!id) return; p.setDynamicProperty(N + "roupa_antes", id); vesteRoupa(p, undefined, true); }
export function revesteRoupa(p) { const id = p.getDynamicProperty(N + "roupa_antes"); if (!id) return; p.setDynamicProperty(N + "roupa_antes", undefined); if (ROUPAS.has(id) && !vestida(p)) { if (!equipado(p, EquipmentSlot.Chest)) vesteRoupa(p, id, true); } }
/** botões de roupa para o painel de um Pecado */
export const botoes = (p, pecado) => [...ROUPAS].filter(([, r]) => r.pecado === pecado).map(([id, r]) => ({ t: `§lRoupa: ${r.nome}${vestida(p) === id ? " §2(vestida)" : ""}§r\n§8Toque para ${vestida(p) === id ? "tirar" : "vestir"}`, i: "textures/nj7p/itens/" + id.slice(5), f: () => vesteRoupa(p, vestida(p) === id ? undefined : id) }));
/** primeira vez: veste sozinha, se o peito estiver livre */
export const estreia = (p, pecado) => { const r = [...ROUPAS].find(([, x]) => x.pecado === pecado)?.[0]; if (r && (!equipado(p, EquipmentSlot.Chest) || vestida(p))) vesteRoupa(p, r, true); };

// a roupa mora no peito; cópia perdida no inventário some, e a do peito volta se sumir
cada(20, () => {
  for (const p of jogadores()) tentar(() => {
    const quer = p.getDynamicProperty(N + "roupa"), c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) if (ROUPAS.has(c.getItem(i)?.typeId)) c.setItem(i, undefined);
    const at = equipado(p, EquipmentSlot.Chest); if (quer && ROUPAS.has(quer)) { if (!at) p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Chest, faz(quer)); else if (!ROUPAS.has(at.typeId)) p.setDynamicProperty(N + "roupa", undefined); } else if (at && ROUPAS.has(at.typeId)) p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Chest, undefined);
  });
});
