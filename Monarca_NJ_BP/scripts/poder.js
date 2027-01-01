// Como os atributos do dono mexem no dano que ele causa e recebe.
import { system } from "@minecraft/server";
import { agora } from "./base.js";
import { dados } from "./arsenal.js";
import { coroado } from "./coroados.js";
export const furtivos = new Map(), leve = new Map();   // id -> até quando
export const aoRevelar = { f: undefined };
export function forca(ev, alvo, a, f) {
  if (alvo.typeId === "minecraft:player") {
    if (f.cause === "fall" && (leve.get(alvo.id) ?? 0) > agora()) { ev.cancel = true; return; }
    if (coroado(alvo)) ev.damage *= Math.max(0.4, 1 - dados(alvo).at.vit * 0.03);
  }
  if (a?.typeId === "minecraft:player" && coroado(a)) {
    let k = 1 + dados(a).at.for * 0.06; if ((furtivos.get(a.id) ?? 0) > agora()) { k *= 2.5; furtivos.delete(a.id); system.run(() => aoRevelar.f?.(a, alvo)); } ev.damage *= k;
  }
}
