// O caminho de volta: qualquer corpo, qualquer trava, sempre dá para voltar ao normal.
import { system, CommandPermissionLevel, CustomCommandStatus } from "@minecraft/server";
import { N, JARDIM, est, tentar, registrar, depois, cfg, setCfg, veste, vestir, devolverPeca, voltarAoCorpo, cabe, inv, item, resgatar, aviso, fx, acima } from "./nucleo.js";
import { limparCorpo, desfazerEnxame, reaparecer, avatar } from "./petalas.js";
import { voltarAoNormal } from "./formas.js";
import { sairDoBloco, limparBloco } from "./bloco.js";
import { sairDaEspada, libertar } from "./viva.js";
import { voltarDoDeus } from "./deuses.js";
import { acalmar } from "./furia.js";
import { levantar, naCama } from "./chapeu.js";
import { paraCasa } from "./dominio.js";
import { soltarCamera } from "./camera.js";

export const diferente = (p) => { const s = est(p); return !!(s.fora || s.forma || s.gigante || s.avatar || s.furia > 0); };
/** arruma quem entrou, renasceu, pediu para voltar ou caiu no meio de uma transformação */
export function arrumar(p, morreu) {
  const s = est(p); for (const f of [() => naCama(p) && levantar(p), () => s.bloco && sairDoBloco(p), () => s.viva && sairDaEspada(p), () => s.fora === "enxame" && desfazerEnxame(p), () => s.fora === "sumir" && reaparecer(p), () => s.gigante && voltarDoDeus(p), () => s.forma && voltarAoNormal(p, false), () => s.avatar && avatar(p, false), () => s.furia > 0 && acalmar(p), () => limparCorpo(p), () => limparBloco(p), () => libertar(p)]) tentar(f, "arrumar");
  s.furia = 0; s.guardando = undefined; s.voo = undefined; s.pose = undefined; s.trocando = false; s.virando = undefined;
  if (cfg(p, "fora", undefined)) voltarAoCorpo(p, cabe(p.dimension, p.location)); resgatar(p);
  for (const k of ["Head", "Chest", "Legs", "Feet"]) if (cfg(p, "peca_" + k, undefined) || /^njsakura:(forma_|deus_|furia_|avatar$|asas$)/.test(veste(p, k)?.typeId ?? "")) devolverPeca(p, k);
  if (p.nameTag === "") p.nameTag = p.name; tentar(() => p.getComponent("minecraft:movement")?.resetToDefaultValue(), "velocidade"); s.cam = true; soltarCamera(p);
  tentar(() => { p.runCommand("fog @s remove njs_veu"); p.runCommand("fog @s remove njs_jardim"); }, "névoa"); const c = inv(p); for (let i = 0; i < c.size; i++) if (/^njsakura:(forma_|deus_|furia_|avatar$|espada_viva$)/.test(c.getItem(i)?.typeId ?? "")) c.setItem(i);
  if (cfg(p, "chapeu", "") === "cama") { const a = String(cfg(p, "chapeu_antes", "cabeca")); setCfg(p, "chapeu", a); if (!veste(p, "Head") && a !== "sumido" && a !== "guardiao") vestir(p, "Head", item(a === "costas" ? "chapeu_costas" : "chapeu")); }
  if (morreu && p.dimension.id !== JARDIM) { setCfg(p, "no_jardim", undefined); p.setDynamicProperty(N + "volta", undefined); p.setDynamicProperty(N + "jardim_de", undefined); } else if (p.dimension.id === JARDIM) depois(20, () => p.isValid && p.dimension.id === JARDIM && paraCasa(p));
}
/** o botão de socorro: desfaz tudo, tira do espectador e solta câmera e controles */
export function tudoNormal(p) {
  const jardim = p.dimension.id === JARDIM; if (jardim) { const s = est(p); tentar(() => s.fora && voltarAoCorpo(p), "voltar"); } arrumar(p, false); const preso = resgatar(p, true); for (const k of ["invisibility", "slowness", "blindness", "night_vision"]) p.removeEffect(k);
  if (preso) p.teleport(cabe(p.dimension, p.location)); fx(p.dimension, "estouro", acima(p.location, 1)); aviso(p, "§dVocê voltou ao normal");
}
system.beforeEvents.startup.subscribe((ev) => { try {
  ev.customCommandRegistry.registerCommand({ name: "njsakura:voltar", description: "Samurai Sakura: desfaz qualquer transformação e volta ao normal", permissionLevel: CommandPermissionLevel.Any, cheatsRequired: false }, (o) => { const p = /** @type {any} */ (o.sourceEntity ?? o.initiator); if (p?.typeId !== "minecraft:player") return { status: CustomCommandStatus.Failure, message: "Só jogadores" }; system.run(() => p.isValid && tentar(() => tudoNormal(p), "voltar ao normal")); return { status: CustomCommandStatus.Success }; });
} catch (e) { registrar("comando voltar", e); } });
