import { EquipmentSlot, ItemStack } from "@minecraft/server";
import { ROUPAS } from "./armas.js";
import { soma, part, som, barra } from "./util.js";

const nossa = (i) => !!i && ROUPAS.some((r) => r[0] === i.typeId);
export function vestindo(p) { const i = p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Chest); return nossa(i) ? ROUPAS.find((r) => r[0] === i.typeId)[1] : undefined; }
/** idx 0–9 veste; 10 tira. Se tiver peitoral normal no corpo, ele volta pro inventário. */
export function veste(p, idx) {
  const eq = p.getComponent("minecraft:equippable"), inv = p.getComponent("minecraft:inventory")?.container;
  if (!eq || !inv) return;
  const atual = eq.getEquipment(EquipmentSlot.Chest), r = ROUPAS[idx];
  if (!r && !nossa(atual)) { barra(p, "§7Você não está com nenhuma roupa lendária"); return; }
  if (atual && !nossa(atual)) {
    if (inv.emptySlotsCount < 1) { barra(p, "§cLibere um espaço no inventário pra guardar seu peitoral"); return; }
    inv.addItem(atual);
  }
  eq.setEquipment(EquipmentSlot.Chest, r ? new ItemStack(r[0], 1) : undefined);
  const l = soma(p.location, { x: 0, y: 1, z: 0 });
  som(p.dimension, "veste", l, 1); part(p.dimension, "runas", l, [1, 0.85, 0.4], 1.6); part(p.dimension, "anel", l, [1, 0.85, 0.4], 2);
  barra(p, r ? `§6§l${r[1]}` : "§7Roupa guardada");
}
