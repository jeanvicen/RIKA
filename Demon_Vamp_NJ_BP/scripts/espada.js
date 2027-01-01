// A espada guarda tudo nela mesma (almas, poderes, prêmio). Largou, guardou no baú ou deu pra um amigo: a força vai junto.
import { ItemStack, EquipmentSlot } from "@minecraft/server";
import { PODERES, nivelDe, danoDe, rouboDe, almasPara, NIVEL_MAX } from "./dados.js";

export const N = "demonvamp:";
export const ehEspada = (id) => id === N + "espada" || !!id?.startsWith(N + "espada_");
const idDoDano = (d) => (d <= 1 ? N + "espada" : N + "espada_" + d);   // um item por dano: o número certo aparece no jogo
export const tentar = (f, senao) => { try { return f(); } catch (e) { if (!/unloaded|invalid|Invalid/.test(String(e))) console.warn("[Demon Vamp] " + e + "\n" + (e?.stack ?? "")); return senao; } };
export const bolsa = (p) => p.getComponent("minecraft:inventory").container;
export const naMao = (p) => { const i = p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand); return ehEspada(i?.typeId) ? i : undefined; };

/** onde está a espada: a da mão primeiro, depois a primeira do inventário */
export function acha(p) {
  const c = bolsa(p), s = p.selectedSlotIndex;
  for (const i of [s, ...Array(c.size).keys()]) { const item = c.getItem(i); if (ehEspada(item?.typeId)) return { c, i, item }; }
}

export function ler(item) {
  const almas = item.getDynamicProperty("almas") ?? 0, nivel = nivelDe(almas);
  return { almas, nivel, dano: danoDe(nivel), roubo: rouboDe(nivel), mortes: item.getDynamicProperty("mortes") ?? 0, ativo: item.getDynamicProperty("ativo"), premio: !!item.getDynamicProperty("premio"), poderes: String(item.getDynamicProperty("poderes") ?? "").split(",").filter((x) => PODERES[x]) };
}

const TITULOS = [[100, "§4Demon Vamp §cDesperta"], [67, "§4Demon Vamp"], [34, "§cDemon Vamp"], [1, "§7Demon Vamp"]];
export function descricao(d) {
  const nomes = (q) => d.poderes.filter((x) => PODERES[x].quando === q).length;
  return [`§cNível ${d.nivel}§7 de ${NIVEL_MAX}`, `§7Almas: §f${d.almas}${d.nivel < NIVEL_MAX ? "§7 de " + almasPara(d.nivel + 1) : ""}`, `§7Dano: §f${d.dano}`, `§7Suga §f${Math.round(d.roubo * 100)}%§7 do dano como vida`, `§7Poderes: §f${d.poderes.length}§7 de ${Object.keys(PODERES).length}`, ...(d.ativo ? [`§7No botão: §f${PODERES[d.ativo].nome}`] : nomes("usar") ? [] : ["§8Mate mobs pra roubar os poderes deles"])];
}

/** grava no lugar; quando o dano muda, troca o item levando encantamento, nome e tudo que ela sabe */
export function grava({ c, i, item }, d) {
  d.nivel = nivelDe(d.almas); d.dano = danoDe(d.nivel); d.roubo = rouboDe(d.nivel);
  let novo = item; const id = idDoDano(d.dano);
  if (item.typeId !== id) {
    novo = new ItemStack(id, 1); novo.keepOnDeath = item.keepOnDeath; novo.lockMode = item.lockMode; if (item.nameTag) novo.nameTag = item.nameTag;
    const e = item.getComponent("minecraft:enchantable")?.getEnchantments() ?? []; if (e.length) novo.getComponent("minecraft:enchantable")?.addEnchantments(e);
  }
  novo.setDynamicProperty("almas", d.almas); novo.setDynamicProperty("mortes", d.mortes); novo.setDynamicProperty("poderes", d.poderes.join(",")); novo.setDynamicProperty("ativo", d.ativo); novo.setDynamicProperty("premio", d.premio);
  novo.setLore(descricao(d)); c.setItem(i, novo);
}
export const titulo = (nivel) => TITULOS.find(([n]) => nivel >= n)[1];
