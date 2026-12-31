// Comandos de operador:  /scriptevent nj7p:esquiva 50   |   nj7p:dar king   |   nj7p:tirar merlin   |   nj7p:destruir on/off
import { system, ScriptEventSource } from "@minecraft/server";
import { pecados, fala, jogadores, tentar } from "./base.js";
import { defineChance, chance } from "./esquiva.js";
import { desbloqueia, esquece } from "./itens.js";
import { defineEstrago, ligado } from "./estrago.js";
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceEntity: p, sourceType }) => tentar(() => {
  if (sourceType === ScriptEventSource.NPCDialogue) return; const x = pecados.get(message.trim().toLowerCase());
  if (id === "nj7p:esquiva") { if (Number.isFinite(Number(message)) && message.trim()) defineChance(Number(message)); for (const q of p ? [p] : jogadores()) fala(q, `§6[7 Pecados NJ] §fEsquiva em §e${chance()}%`); }
  else if (id === "nj7p:destruir") { if (/^(on|off)$/i.test(message.trim())) defineEstrago(/^on$/i.test(message.trim())); for (const q of p ? [p] : jogadores()) fala(q, `§6[7 Pecados NJ] §fPoderes quebram o cenário: §e${ligado() ? "sim" : "não"}`); }
  else if (id === "nj7p:dar" && x && p?.typeId === "minecraft:player") desbloqueia(p, x); else if (id === "nj7p:tirar" && x && p?.typeId === "minecraft:player") esquece(p, x);
}), { namespaces: ["nj7p"] });
