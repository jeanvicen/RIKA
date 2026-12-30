import { system } from "@minecraft/server";
import { ActionFormData, ModalFormData, FormCancelationReason } from "@minecraft/server-ui";
import { ARMAS, ROUPAS } from "./armas.js";
import { cfg, salvaConfig } from "./config.js";
import { NS, somPara, podeUsar, operador, barra } from "./util.js";
import { ativos, invoca, dispensa } from "./formacao.js";
import { chuva } from "./chuva.js";
import { abre, fecha, sessaoDe, noDominio } from "./dominio.js";
import { veste, vestindo } from "./roupas.js";
import { dono, dica } from "./dono.js";

// O JSON UI do pacote de recursos reconhece estas marcas no título e desenha a roda.
const RODA = "§n§j§r", ROUPEIRO = "§n§j§w", IC = `textures/ui/${NS}/`;
const abertos = new Set();
async function mostra(p, form) {
  for (let i = 0; i < 20 && p.isValid; i++) {
    const r = await form.show(p);
    if (r.cancelationReason !== FormCancelationReason.UserBusy) return r;
    await system.waitTicks(5);
  }
  return { canceled: true };
}
/** Devolve true se a pessoa escolheu algo que mexe com o corpo dela (não deve remontar na katana). */
export async function menu(p) {
  if (abertos.has(p.id)) return false;
  const ses = sessaoDe(p);
  if (!ses && !dono(p)) { dica(p); return false; }        // os poderes só existem pra quem é dono da katana
  if (!podeUsar(p)) return false;
  if (ses && ses.fase !== "aberto") return false;
  abertos.add(p.id);
  try {
    somPara(p, "menu_abre", 0.8);
    const s = ativos.get(p.id), f = new ActionFormData().title(`${RODA}Arsenal Infinito`).body(ses ? "Domínio aberto: toque em Domínio para encerrar" : s ? `Ativa: ${ARMAS[s.idx].nome}` : "Escolha seu poder");
    ARMAS.forEach((a, i) => f.button(a.nome, `${IC}a${String(i).padStart(2, "0")}`));
    f.button("Chuva de Mísseis", `${IC}chuva`).button(ses ? "Encerrar Domínio" : "Expansão de Domínio", `${IC}dominio`).button("Roupas Lendárias", `${IC}roupas`).button("Dispensar armas", `${IC}dispensar`).button("Ajustes", `${IC}ajustes`);
    const r = await mostra(p, f);
    if (r.canceled || r.selection === undefined || !p.isValid) return false;
    if (!sessaoDe(p) && !dono(p)) return false;            // ficou sem a katana com a roda aberta
    const i = r.selection;
    if (i < 50) {
      if (ses || noDominio(p)) barra(p, "§6Dentro do domínio as 1.000 armas já são suas"); else invoca(p, i);
    } else if (i === 50) chuva(p);
    else if (i === 51) { if (ses) fecha(p); else abre(p); return true; }
    else if (i === 52) await guardaRoupa(p);
    else if (i === 53) { if (ses) { fecha(p); return true; } if (!dispensa(p)) barra(p, "§7Nenhuma arma invocada"); }
    else if (i === 54) await ajustes(p);
    return false;
  } finally { abertos.delete(p.id); }
}
async function guardaRoupa(p) {
  const f = new ActionFormData().title(`${ROUPEIRO}Roupas Lendárias`).body(vestindo(p) ? `Vestindo: ${vestindo(p)}` : "Escolha seu traje");
  for (const [id, nome] of ROUPAS) f.button(nome, `${IC}r_${id.split("roupa_")[1]}`);
  f.button("Tirar roupa", `${IC}tirar`);
  const r = await mostra(p, f);
  if (!r.canceled && r.selection !== undefined && p.isValid) veste(p, r.selection);
}
async function ajustes(p) {
  if (!operador(p)) { barra(p, "§cSó operadores mudam os ajustes"); return; }
  const f = new ModalFormData().title("Ajustes do Arsenal")
    .dropdown("Katana que já estava com o jogador ao ir pra Sobrevivência", ["Permitir: continua funcionando", "Bloquear: fica, mas não funciona", "Remover do inventário"], { defaultValueIndex: cfg.travesseiroSobrevivencia })
    .dropdown("Quem pode usar os poderes", ["Todos", "Só no modo Criativo", "Só operadores"], { defaultValueIndex: cfg.quemUsa })
    .slider("Mísseis na chuva", 24, 72, { defaultValue: cfg.misseis, valueStep: 4 })
    .slider("Duração do domínio (segundos)", 20, 120, { defaultValue: cfg.dominioSegundos, valueStep: 10 })
    .toggle("Efeitos completos (desligue em celular fraco)", { defaultValue: cfg.efeitosCompletos });
  const r = await mostra(p, f);
  if (r.canceled || !r.formValues || !p.isValid) return;
  const [a, b, c, d, e] = r.formValues;
  salvaConfig({ travesseiroSobrevivencia: Number(a), quemUsa: Number(b), misseis: Number(c), dominioSegundos: Number(d), efeitosCompletos: Boolean(e) });
  barra(p, "§aAjustes salvos");
}
