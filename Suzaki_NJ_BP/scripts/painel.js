// Painel do orbe: agachar 2x abre; escolheu e levantou, o poder sai.
import { world, system, GameMode } from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";
import { N, tentar, cada, jogadores, agora, est, ativo, mao, podeAgir, aviso, opcao, trocaOpcao, recarga, segundos, dist } from "./base.js";
import { gesto, paraGesto, part, som } from "./efeitos.js";
import { vivo } from "./combate.js";
import { CATEGORIAS, PODERES, conjura, falta } from "./poderes.js";
import { CHANCE, ligaSopro, noSopro, sabeSopro, treina, treino, raiva, naFuria } from "./estados.js";
import { ORBE, rosto } from "./itens.js";
import { usa } from "./armas.js";

const I = (n) => "textures/njsz/itens/" + n, JANELA = 16;
async function menu(p, titulo, corpo, botoes) {
  const f = new ActionFormData().title(titulo).body(corpo); for (const b of botoes) f.button(b.t, b.i);
  for (let n = 0; n < 12; n++) { const r = await f.show(p); if (r.canceled) { if (r.cancelationReason === FormCancelationReason.UserBusy) { await system.waitTicks(6); continue; } return; } return botoes[r.selection]?.f?.(); }
}
/** guarda a escolha e espera o jogador ficar de pé */
function arma(p, id) { const s = est(p); p.setDynamicProperty(N + "escolhido", id); s.armado = { id, ate: agora() + 200 }; if (p.isSneaking) aviso(p, `§b${PODERES[id].nome} §7— levante para soltar`); }
function categoria(p, c) {
  const L = Object.entries(PODERES).filter(([, x]) => x.cat === c); return menu(p, CATEGORIAS[c][0], CATEGORIAS[c][1], [...L.map(([id, x]) => { const f = falta(p, x), r = recarga(p, id); return { t: `§l${x.nome}§r\n${f || (r ? `§8Recarrega em ${segundos(r)}s` : "§8" + x.desc)}`, i: I("p_" + id), f: () => arma(p, id) }; }), { t: "Voltar", i: I("p_volta"), f: () => principal(p) }]);
}
const chave = (p, k, padrao, nome, desc, icone, depois) => ({ t: `§l${nome}: ${opcao(p, k, padrao) ? "§2ligado" : "§4desligado"}§r\n§8${desc}`, i: I(icone), f: () => { trocaOpcao(p, k, padrao); depois?.(); return estados(p); } });
function estados(p) {
  const criativo = tentar(() => p.getGameMode() === GameMode.Creative);
  return menu(p, "§bEstados", `Raiva: ${Math.floor(raiva(p))}%   Sopro: ${Math.floor(treino(p))}%`, [
    sabeSopro(p) ? { t: `§lSopro: ${noSopro(p) ? "§2ligado" : "§4desligado"}§r\n§8Desvia de 100% e soca à distância`, i: I("p_sopro"), f: () => { ligaSopro(p, !noSopro(p)); } } : { t: `§lSopro: §8${Math.floor(treino(p))}% aprendido§r\n${criativo ? "§8Criativo: toque para aprender já" : "§8Desvie, derrube ou medite com o orbe"}`, i: I("p_sopro"), f: () => { if (criativo) treina(p, 100); else aviso(p, "§7Fique agachado e parado com o orbe na mão para meditar"); } },
    chave(p, "esquiva", true, "Esquiva", `Chance de ${CHANCE}% de sair do golpe`, "p_esquiva"), chave(p, "instinto", false, "Instinto", "Segura o golpe e devolve o mesmo dano", "p_instinto"), chave(p, "agil", false, "Agilidade", "Velocidade, salto duplo e parede", "p_agil"), chave(p, "furia_auto", true, "Fúria automática", "Dispara sozinha com pouca vida", "p_furia"), chave(p, "traje", true, "Traje visível", "Desligado: os poderes ficam, a roupa some", "mascara", () => rosto(p)), chave(p, "destroi", true, "Destruição", "Os golpes grandes quebram o terreno", "p_destroi"), { t: "Voltar", i: I("p_volta"), f: () => principal(p) }]);
}
function principal(p) {
  const ult = PODERES[String(p.getDynamicProperty(N + "escolhido") ?? "")]; return menu(p, "§3Suzaki", `${ult ? "Último poder: " + ult.nome + "\n" : ""}${naFuria(p) ? "§cEm fúria§r" : "Raiva: " + Math.floor(raiva(p)) + "%"}   ${noSopro(p) ? "§aSopro ligado" : ""}`,
    [...Object.entries(CATEGORIAS).map(([k, [n, d]]) => ({ t: `§l${n.slice(2)}§r\n§8${d}`, i: I({ ninjutsu: "p_jato", sopro: "p_palma", guardioes: "p_eclipse", furia: "p_furia" }[k]), f: () => categoria(p, k) })), { t: "§lEstados§r\n§8Sopro, esquiva, instinto, agilidade, traje", i: I("p_sopro"), f: () => estados(p) }]);
}
async function abre(p) { const s = est(p); if (s.menu) return; s.menu = true; s.armado = undefined; som(p.dimension, "menu", p.location, 0.6, 1.2); try { await principal(p); } catch (e) { if (tentar(() => p.isValid, false)) console.warn("[Suzaki NJ] painel: " + e); } finally { s.menu = false; } }
world.afterEvents.entityStartSneaking.subscribe(({ entity: p }) => tentar(() => { if (p.typeId !== "minecraft:player" || !ativo(p) || mao(p)?.typeId !== ORBE) return; const s = est(p), t = agora(), d = t - (s.agacho ?? -99); s.agacho = t; if (d > 1 && d <= JANELA && podeAgir(p)) { s.agacho = -99; abre(p); } }));
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => tentar(() => { if (i?.typeId === ORBE && ativo(p)) { est(p).usou = agora(); if (est(p).menu) return; const id = String(p.getDynamicProperty(N + "escolhido") ?? ""); if (PODERES[id]) conjura(p, id); else aviso(p, "§7Agache 2 vezes para escolher um poder"); } else if (i) usa(p, i.typeId); }));
cada(1, () => { for (const p of jogadores()) { const s = est(p), a = s.armado; if (!a || s.menu) continue; if (a.ate < agora() || !ativo(p)) s.armado = undefined; else if (!p.isSneaking) { s.armado = undefined; conjura(p, a.id); } } });
// meditação: agachado e parado com o orbe, o Sopro vem aos poucos
cada(20, () => { for (const p of jogadores()) { const s = est(p), l = p.location, quieto = s.onde && dist(s.onde, l) < 0.05; s.onde = { ...l }; const medita = quieto && ativo(p) && vivo(p) && p.isSneaking && !s.menu && !s.armado && mao(p)?.typeId === ORBE && !sabeSopro(p); if (medita) { if (++s.calma === 2) gesto(p, "medita", 0.4); if (s.calma > 2) { treina(p, 2); part(p.dimension, "suga", { x: l.x, y: l.y + 1, z: l.z }, "jade", 12, 1.8); if (!sabeSopro(p)) aviso(p, `§aMeditando... §f${Math.floor(treino(p))}%`); if (s.calma % 4 === 0) som(p.dimension, "sopro", l, 0.4, 0.8); } } else { if (s.calma > 1) paraGesto(p); s.calma = 0; } } });
