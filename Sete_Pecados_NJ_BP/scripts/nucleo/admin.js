// Comandos de operador:  /scriptevent nj7p:esquiva 50   |   nj7p:dar king   |   nj7p:tirar merlin
import { system, ScriptEventSource } from "@minecraft/server";
import { pecados, fala, jogadores, tentar } from "./base.js";
import { defineChance, chance } from "./esquiva.js";
import { desbloqueia, esquece } from "./itens.js";
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceEntity: p, sourceType }) => tentar(() => {
  if (sourceType === ScriptEventSource.NPCDialogue) return; const x = pecados.get(message.trim().toLowerCase());
  if (id === "nj7p:esquiva") { if (Number.isFinite(Number(message)) && message.trim()) defineChance(Number(message)); for (const q of p ? [p] : jogadores()) fala(q, `§6[7 Pecados NJ] §fEsquiva em §e${chance()}%`); }
  else if (id === "nj7p:dar" && x && p?.typeId === "minecraft:player") desbloqueia(p, x); else if (id === "nj7p:tirar" && x && p?.typeId === "minecraft:player") esquece(p, x);
}), { namespaces: ["nj7p"] });
