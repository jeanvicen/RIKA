// Samurai Sakura: Mil Pétalas - criado por @0neajx
import { world, system, InputButton } from "@minecraft/server";
import { N, JARDIM, est, tentar, registrar, jogadores, cada, depois, cfg, setCfg, desperto, mao, veste, vestir, devolverPeca, voltarAoCorpo, cabe, aviso, inv, item } from "./nucleo.js";
import "./protecao.js";
import "./espada.js";
import "./bainha.js";
import "./laminas.js";
import "./natureza.js";
import "./maldicao.js";
import { repetirUltimo } from "./registro.js";
import { limparCorpo, desfazerEnxame, reaparecer } from "./petalas.js";
import { voltarAoNormal, habilidade } from "./formas.js";
import { prender, sairDoBloco } from "./bloco.js";
import { ajudar, sairDaEspada } from "./viva.js";
import { poderDoDeus, voltarDoDeus } from "./deuses.js";
import { darOrbe, levantar, naCama } from "./chapeu.js";
import { sopro } from "./servos.js";
import { plantar, paraCasa } from "./dominio.js";
import { painel, menuSemCorpo, espada } from "./menu.js";
import { ehLamina } from "./passos.js";
import { apertando } from "./voo.js";
import { soltarCamera } from "./camera.js";
system.beforeEvents.startup.subscribe((ev) => { try { ev.dimensionRegistry.registerCustomDimension(JARDIM); } catch (e) { registrar("registrar o jardim", e); } });
const comOrbe = (p) => mao(p)?.typeId === N + "orbe" || veste(p, "Offhand")?.typeId === N + "orbe";
world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => tentar(() => {
  if (itemStack?.typeId !== N + "orbe") return; const s = est(p); if ((s.usou ?? 0) > system.currentTick) return; s.usou = system.currentTick + 5;
  if (!desperto(p)) return aviso(p, "§dVista o chapéu de palha para despertar a Sakura"); if (s.fora) return menuSemCorpo(p); if (p.isSneaking && !s.voo) return painel(p);
  if (s.forma) return void habilidade(p); if (s.gigante) return void poderDoDeus(p); if (sopro(p)) return; repetirUltimo(p);
}, "usar o cristal"));
// agachar 2 vezes, no botão do celular ou no teclado, com ou sem corpo
system.runInterval(() => { for (const p of jogadores()) tentar(() => {
  const s = est(p), a = p.isSneaking || (!!s.fora && apertando(p, InputButton.Sneak)), antes = s.agachado; s.agachado = a; if (!a || antes || !desperto(p)) return; const t = system.currentTick, dois = t - s.agacho <= 14; s.agacho = t;
  if (!dois || (s.abriu ?? 0) > t) return; const kat = !s.fora && !s.forma && !s.gigante && !comOrbe(p) && ehLamina(mao(p)?.typeId); if (!s.fora && !s.forma && !s.gigante && !comOrbe(p) && !kat) return; s.agacho = -99; s.abriu = t + 16; if (s.fora) menuSemCorpo(p); else if (kat) espada(p); else painel(p);
}, "agachar"); }, 1);
// segurando ou batendo no ar sem corpo: a espada viva corta, o bloco para no lugar
world.afterEvents.playerSwingStart.subscribe(({ player: p }) => tentar(() => { const f = est(p).fora; if (f === "espada") ajudar(p, 3); else if (f === "bloco") prender(p); }, "gesto sem corpo"));

/** arruma quem entrou, renasceu ou caiu no meio de uma transformação */
function arrumar(p, morreu) {
  const s = est(p); tentar(() => { if (naCama(p)) levantar(p); if (s.bloco) sairDoBloco(p); if (s.viva) sairDaEspada(p); if (s.fora === "enxame") desfazerEnxame(p); if (s.fora === "sumir") reaparecer(p); if (s.gigante) voltarDoDeus(p); if (s.forma) voltarAoNormal(p, false); limparCorpo(p); s.furia = 0; s.guardando = undefined; s.voo = undefined; s.pose = undefined; }, "arrumar");
  if (cfg(p, "fora", undefined)) voltarAoCorpo(p, cabe(p.dimension, p.location));
  for (const k of ["Head", "Chest", "Legs", "Feet"]) if (cfg(p, "peca_" + k, undefined) || /^njsakura:(forma_|deus_|furia_|avatar$|asas$)/.test(veste(p, k)?.typeId ?? "")) devolverPeca(p, k);
  if (p.nameTag === "") p.nameTag = p.name; tentar(() => p.getComponent("minecraft:movement")?.resetToDefaultValue(), "velocidade"); s.cam = true; soltarCamera(p);
  tentar(() => { p.runCommand("fog @s remove njs_veu"); p.runCommand("fog @s remove njs_jardim"); }, "névoa"); const c = inv(p); for (let i = 0; i < c.size; i++) if (/^njsakura:(forma_|deus_|furia_|avatar$|espada_viva$)/.test(c.getItem(i)?.typeId ?? "")) c.setItem(i);
  if (cfg(p, "chapeu", "") === "cama") { const a = String(cfg(p, "chapeu_antes", "cabeca")); setCfg(p, "chapeu", a); if (!veste(p, "Head") && a !== "sumido" && a !== "guardiao") vestir(p, "Head", item(a === "costas" ? "chapeu_costas" : "chapeu")); }
  if (morreu && p.dimension.id !== JARDIM) { setCfg(p, "no_jardim", undefined); p.setDynamicProperty(N + "volta", undefined); p.setDynamicProperty(N + "jardim_de", undefined); } else if (p.dimension.id === JARDIM) depois(20, () => p.isValid && p.dimension.id === JARDIM && paraCasa(p));
}
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => tentar(() => { arrumar(p, !initialSpawn); if (desperto(p)) { depois(20, () => p.isValid && !initialSpawn && darOrbe(p)); depois(200, () => p.isValid && plantar(p.id)); } else if (initialSpawn) p.sendMessage("§d✿ Samurai Sakura ✿§7 Faça o §fchapéu de palha§7 (3 trigos e uma muda de cerejeira) e vista."); }, "entrar"));
cada(1200, () => { for (const p of jogadores()) if (desperto(p)) plantar(p.id); }, "cuidar do jardim");
