// Reino da Noite, por 0neajx. Tudo que é ajustável mora aqui.
import { world } from "@minecraft/server";

export const NS = "reinonj:";
export const ZUMBI = NS + "zumbi", RASTRO = NS + "rastro", OLHO = NS + "olho", VISTO = "reino_visto";
export const PAPEIS = ["soldado", "corredor", "bruto", "engenheiro", "gritador"];

/* As três camadas do cérebro, em blocos até o jogador mais próximo. SIMULA e VOLTA são diferentes de propósito:
   sem essa folga, um esquadrão parado na fronteira ficaria sumindo e voltando o tempo todo. */
export const PERTO = 32, SIMULA = 60, VOLTA = 46;
export const ESQUADRAO_MAX = 6;
export const ORCAMENTO_MS = 3;      // o cérebro para de pensar neste tick quando passa disso
export const OBRAS_MAX = 4;         // quantos mobs podem quebrar ou construir ao mesmo tempo

export const DIFICULDADES = [
  { nome: "Difícil", visao: 24, memoria: 120, obra: 1, volta: 240 },
  { nome: "Pesadelo", visao: 32, memoria: 200, obra: 0.7, volta: 180 },
  { nome: "Impossível", visao: 40, memoria: 320, obra: 0.45, volta: 120 },
];

/* As eras dos 100 dias. No protótipo elas só trocam o equipamento. */
export const ERAS = [
  { dia: 1, nome: "Desarmados", armadura: null, arma: null, ferramenta: null },
  { dia: 11, nome: "Ferramentas", armadura: "leather", arma: "stone", ferramenta: "stone" },
  { dia: 26, nome: "Ferro", armadura: "iron", arma: "iron", ferramenta: "iron" },
  { dia: 51, nome: "Diamante", armadura: "diamond", arma: "diamond", ferramenta: "diamond" },
  { dia: 76, nome: "Netherite", armadura: "netherite", arma: "netherite", ferramenta: "netherite" },
];

const PADRAO = { dificuldade: 1, destruicao: true, limite: 24, hud: true, natural: true, diaExtra: 0 };
export const cfg = { ...PADRAO };
export function carrega() {
  try { Object.assign(cfg, JSON.parse(String(world.getDynamicProperty(NS + "cfg") ?? "{}"))); } catch { Object.assign(cfg, PADRAO); }
}
export function salva() { world.setDynamicProperty(NS + "cfg", JSON.stringify(cfg)); }

export const dif = () => DIFICULDADES[cfg.dificuldade] ?? DIFICULDADES[1];
export const dia = () => world.getDay() + 1 + cfg.diaExtra;
export const era = (d = dia()) => ERAS.findLastIndex((e) => d >= e.dia);
export const noite = () => { const h = world.getTimeOfDay(); return h >= 13000 && h < 23000; };
