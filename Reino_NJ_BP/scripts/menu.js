import { world, system, CommandPermissionLevel, PlayerPermissionLevel, CustomCommandStatus, CustomCommandParamType } from "@minecraft/server";
import { ActionFormData, ModalFormData, FormCancelationReason } from "@minecraft/server-ui";
import { NS, OLHO, DIFICULDADES, ERAS, cfg, salva, dia, era } from "./config.js";
import { jogadores, tentar } from "./util.js";
import { vivos } from "./corpo.js";
import { limpa, comecaHorda, hordaResta, frota, esquadroes } from "./cerebro.js";
import { comecaTeste, medindo, relatorio, cancela } from "./medidor.js";

/* quem manda: operador, ou quem está sozinho no próprio mundo */
const admin = (p) => p.playerPermissionLevel === PlayerPermissionLevel.Operator || p.commandPermissionLevel >= CommandPermissionLevel.GameDirectors || world.getAllPlayers().length === 1;

/* o chat ainda pode estar aberto quando o comando roda: tenta de novo até a tela liberar */
async function mostra(p, f, vezes = 20) { const r = await f.show(p); if (r.cancelationReason === FormCancelationReason.UserBusy && vezes > 0 && p.isValid) { await system.waitTicks(5); return mostra(p, f, vezes - 1); } return r; }
const abre = (fn, p) => fn(p).catch((e) => { if (p.isValid) console.warn("[Reino] menu " + e); });

function resultado(p, res, limite) { const t = relatorio(res, limite, p); p.sendMessage("§6[Reino da Noite] Resultado do teste\n" + t); abre((q) => mostra(q, new ActionFormData().title("Resultado do teste").body(t + "\n\n§eTire um print desta tela e me mande.").button("Fechar")), p); }

async function principal(p) {
  const n = dia(), f = new ActionFormData().title("Reino da Noite").body([`§7Dia §f${n}§7, era §f${ERAS[Math.max(0, era())].nome}`, `§7Mobs: §f${vivos.size} de ${cfg.limite}§7, esquadrões: §f${esquadroes.size}§7, longe em dados: §f${frota.length}`, hordaResta() ? `§cHorda: faltam ${hordaResta()}` : "", "§8Protótipo 0.1, por 0neajx"].filter(Boolean).join("\n"));
  if (!admin(p)) { await mostra(p, f.button("Fechar")); return; }
  f.button(medindo() ? "Cancelar o teste" : "Medir travamento\n§8cerca de 2 minutos").button("Horda de teste").button("Ajustes").button("Avançar dias").button("Limpar mobs").button("Como jogar");
  const r = await mostra(p, f); if (r.canceled) return;
  const voltar = (t) => p.sendMessage("§6[Reino da Noite] §f" + t);
  if (r.selection === 0) { if (medindo()) { cancela(); voltar("Teste cancelado."); } else { comecaTeste(p, resultado); voltar("Teste começou. Fique no Sobrevivência, num lugar aberto, e olhe em volta. Você não perde vida durante o teste."); } }
  if (r.selection === 1) await horda(p);
  if (r.selection === 2) await ajustes(p);
  if (r.selection === 3) await dias(p);
  if (r.selection === 4) voltar(`${limpa()} mobs do Reino removidos.`);
  if (r.selection === 5) await mostra(p, new ActionFormData().title("Como jogar").body("Correr, quebrar bloco, abrir baú e lutar fazem barulho. Agachado, quase não te ouvem. Parede abafa o som.\n\nEles só caçam quem viram ou ouviram. Saia da vista deles: eles vão até o último lugar e seguem suas pegadas.\n\nCorredor: rápido e frágil. Bruto: lento e forte. Gritador: chama os outros. Engenheiro: quebra parede, faz ponte, pilar e escada.\n\nQuem está quase morrendo foge, se cura e volta.").button("Fechar"));
}
async function horda(p) { const r = await mostra(p, new ModalFormData().title("Horda de teste").slider("Quantos mobs no total", 5, 60, { valueStep: 5, defaultValue: 15 })); if (r.canceled) return; const j = jogadores().find((x) => x.id === p.id); if (j) comecaHorda(j, Number(r.formValues[0])); }
async function dias(p) { const r = await mostra(p, new ModalFormData().title("Avançar dias").slider("Quantos dias", 1, 50, { valueStep: 1, defaultValue: 10 })); if (r.canceled) return; avanca(Number(r.formValues[0])); p.sendMessage(`§6[Reino da Noite] §fAgora é o dia ${dia()}. Os próximos mobs já nascem na era ${ERAS[Math.max(0, era())].nome}.`); }
function avanca(n) { cfg.diaExtra += n; salva(); }
async function ajustes(p) {
  const r = await mostra(p, new ModalFormData().title("Ajustes").dropdown("Dificuldade", DIFICULDADES.map((d) => d.nome), { defaultValueIndex: cfg.dificuldade }).slider("Limite de mobs ativos", 8, 48, { valueStep: 4, defaultValue: Math.round(cfg.limite / 4) * 4 }).toggle("Eles quebram e constroem", { defaultValue: cfg.destruicao }).toggle("Aparecem sozinhos à noite", { defaultValue: cfg.natural }).toggle("Barra de barulho na tela", { defaultValue: cfg.hud }));
  if (r.canceled || medindo()) return; const v = r.formValues; Object.assign(cfg, { dificuldade: Number(v[0]), limite: Number(v[1]), destruicao: !!v[2], natural: !!v[3], hud: !!v[4] }); salva();
}

world.afterEvents.itemUse.subscribe((e) => { if (e.itemStack.typeId === OLHO) abre(principal, e.source); });

system.beforeEvents.startup.subscribe(({ customCommandRegistry: c }) => {
  const reg = (name, description, fn, mandatoryParameters = []) => c.registerCommand({ name: NS + name, description, permissionLevel: CommandPermissionLevel.Any, cheatsRequired: false, mandatoryParameters }, (o, ...a) => {
    const p = o.sourceEntity; if (p?.typeId !== "minecraft:player") return { status: CustomCommandStatus.Failure, message: "Só jogador usa." };
    system.run(() => { if (admin(/** @type {any} */ (p))) tentar(() => fn(p, ...a), undefined, "comando"); else /** @type {any} */ (p).sendMessage("§cSó o dono do mundo ou operador."); }); return { status: CustomCommandStatus.Success };
  });
  reg("menu", "Abre o painel do Reino da Noite", (p) => abre(principal, p));
  reg("medir", "Mede o travamento neste aparelho", (p) => comecaTeste(p, resultado));
  reg("limpar", "Remove todos os mobs do Reino", (p) => p.sendMessage(`§6[Reino da Noite] §f${limpa()} removidos.`));
  reg("dia", "Avança os dias do Reino", (p, n) => { avanca(Math.max(1, Math.min(1000, n))); p.sendMessage(`§6[Reino da Noite] §fDia ${dia()}.`); }, [{ name: "dias", type: CustomCommandParamType.Integer }]);
});
