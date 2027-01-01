// Samurai Sakura: Mil Pétalas - criado por @0neajx
import { world, system, InputButton } from "@minecraft/server";
import { N, JARDIM, ESPACO, est, tentar, registrar, jogadores, cada, depois, cfg, desperto, proprio, emprestado, mao, veste, aviso } from "./nucleo.js";
import "./protecao.js";
import "./espada.js";
import "./bainha.js";
import "./laminas.js";
import "./respiracoes.js";
import "./hashira.js";
import "./insetos.js";
import "./enxames.js";
import "./cobras.js";
import "./supremos.js";
import "./natureza.js";
import "./aliados.js";
import "./florada.js";
import "./colonia.js";
import "./escola.js";
import "./sociedade.js";
import "./onis.js";
import "./kagune.js";
import "./jigoku.js";
import "./furias.js";
import "./vazio.js";
import "./maldicao.js";
import "./armas.js";
import "./espaco.js";
import "./samurai.js";
import { repetirUltimo } from "./registro.js";
import { habilidade } from "./formas.js";
import { prender } from "./bloco.js";
import { armada } from "./alma.js";
import { poderDoDeus } from "./deuses.js";
import { darOrbe } from "./chapeu.js";
import { arrumar, diferente, voltarCorpo } from "./volta.js";
import { sopro } from "./servos.js";
import { poderDaSerpente } from "./serpente.js";
import { plantar } from "./dominio.js";
import { painel, menuSemCorpo, espada, paginaArma, paginaSamurai } from "./menu.js";
import { ehLamina, ehSamurai, armaDe } from "./passos.js";
import { apertando } from "./voo.js";
system.beforeEvents.startup.subscribe((ev) => { for (const k of [JARDIM, ESPACO]) try { ev.dimensionRegistry.registerCustomDimension(k); } catch (e) { registrar("registrar " + k, e); } });
const comOrbe = (p) => mao(p)?.typeId === N + "orbe" || veste(p, "Offhand")?.typeId === N + "orbe";
world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => tentar(() => {
  if (itemStack?.typeId !== N + "orbe") return; const s = est(p); if ((s.usou ?? 0) > system.currentTick) return; s.usou = system.currentTick + 5;
  if (emprestado(p)) return aviso(p, "§dQuem solta os poderes é a alma da lâmina"); if (!desperto(p)) return aviso(p, "§dVista o chapéu de palha para despertar a Sakura"); if (s.fora === "espada" && !p.isSneaking) return void armada(p); if (s.fora) return menuSemCorpo(p); if (p.isSneaking && !s.voo) return painel(p);
  if (s.forma) return void habilidade(p); if (s.gigante) return void poderDoDeus(p); if (poderDaSerpente(p) || sopro(p)) return; repetirUltimo(p);
}, "usar o cristal"));
// agachar 2 vezes, no botão do celular ou no teclado: com o cristal abre o painel; em outro corpo funciona com qualquer coisa na mão
system.runInterval(() => { for (const p of jogadores()) tentar(() => {
  const s = est(p), a = p.isSneaking || (!!s.fora && apertando(p, InputButton.Sneak)), antes = s.agachado; s.agachado = a; if (!a || antes || !desperto(p)) return; const t = system.currentTick, dois = t - s.agacho <= 14; s.agacho = t;
  if (!dois || (s.abriu ?? 0) > t) return;
  if (emprestado(p)) { if (diferente(p)) { s.agacho = -99; s.abriu = t + 16; voltarCorpo(p); } return; }
  const outro = s.fora || s.forma || s.gigante || s.avatar, kat = !outro && !comOrbe(p) && ehLamina(mao(p)?.typeId), arma = !outro && !comOrbe(p) && armaDe(mao(p)?.typeId), sam = !outro && !comOrbe(p) && ehSamurai(mao(p)?.typeId); if (!outro && !comOrbe(p) && !kat && !arma && !sam) return; s.agacho = -99; s.abriu = t + 16; if (s.fora) menuSemCorpo(p); else if (kat) espada(p); else if (sam) paginaSamurai(p); else if (arma) paginaArma(p); else painel(p);
}, "agachar"); }, 1);
// segurando ou batendo no ar sem corpo: a espada viva corta, o bloco para no lugar
world.afterEvents.playerSwingStart.subscribe(({ player: p }) => tentar(() => { const f = est(p).fora; if (f === "espada") aviso(p, "§7Quem bate é a pessoa que carrega você. §dUse o cristal §7para soltar o poder"); else if (f === "bloco") prender(p); }, "gesto sem corpo"));

world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => tentar(() => { arrumar(p, !initialSpawn); if (desperto(p)) { depois(20, () => p.isValid && !initialSpawn && darOrbe(p)); depois(200, () => p.isValid && plantar(p.id)); } else if (initialSpawn) p.sendMessage("§d✿ Samurai Sakura ✿§7 Faça o §fchapéu de palha§7 §7e vista. A receita é longa: Palha Celestial, Coração da Cerejeira e Fio do Vazio."); }, "entrar"));
cada(1200, () => { for (const p of jogadores()) if (proprio(p)) plantar(p.id); }, "cuidar do jardim");
