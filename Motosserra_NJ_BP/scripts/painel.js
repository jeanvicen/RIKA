// Painel do orbe: formas, golpes, pactos, chefes e ajustes.
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { st, salva, som, tenta, criativo } from "./base.js";
import { FORMAS, liberada, transforma, desliga } from "./forma.js";
import { GOLPES, solta } from "./golpes.js";
import { PACTOS, invoca, preco } from "./pactos.js";
import { CHEFE, chama } from "./bichos.js";
const ic = (n) => `textures/njserra/itens/${n}`;
async function menu(p, titulo, corpo, itens) { const f = new ActionFormData().title(titulo).body(corpo); for (const [t, i] of itens) f.button(t, i ? ic(i) : undefined); const r = await f.show(p); if (r.canceled || !p.isValid) return; som(p.dimension, "menu", p.location, .6); return itens[r.selection]?.[2]?.(); }
export async function painel(p) {
  const s = st(p), d = s.d; som(p.dimension, "menu", p.location);
  return menu(p, "Besouro-Serra", `§cSeiva: §f${Math.floor(d.seiva)}/100   §6Inimigos: §f${d.mortes}\n§6Golpe no orbe: §f${GOLPES[d.golpe].nome}`, [
    ["§lFormas§r\nEscolher e transformar", "f1", () => formas(p)], ["§lGolpes§r\nEscolher o que o orbe solta", "g_" + d.golpe, () => golpes(p)], ["§lPactos§r\nCriaturas do folclore", "p_boitata", () => pactos(p)], ["§lChefes§r\nChamar para a briga", "b_tesoura", () => chefes(p)],
    ...(s.forma ? [["§lDesligar o motor", "motor", () => desliga(p)]] : []), ["§lAjustes", "orbe", () => ajustes(p)], ["§lComo jogar", "b_ronco", () => ajuda(p)]]);
}
const formas = (p) => { const s = st(p); return menu(p, "Formas", "Cada forma muda o corpo e a força.", Object.entries(FORMAS).map(([f, x]) => { const ok = liberada(p, +f); return [`${ok ? "§l" : "§8§l"}${x.nome}${s.forma === +f ? " §a(ligada)" : ""}§r\n${ok ? x.dica : x.chefe ? "Vença um chefe" : `${s.d.mortes}/${x.pede} inimigos`}`, "f" + f, () => ok ? transforma(p, +f) : formas(p)]; })); };
const golpes = (p) => { const d = st(p).d; return menu(p, "Golpes", "O escolhido sai quando você usa o orbe com o motor ligado.\nBater normal faz o combo de quatro cortes.", Object.entries(GOLPES).map(([k, x]) => [`§l${x.nome}${d.golpe === k ? " §a(no orbe)" : ""}§r §8${x.custo} de seiva§r\n${x.dica}`, "g_" + k, () => { d.golpe = k; salva(p); p.onScreenDisplay.setActionBar(`§6Orbe: §f${x.nome}`); }])); };
const pactos = (p) => menu(p, "Pactos", "Toque para invocar. Toda criatura cobra um preço.", Object.entries(PACTOS).map(([k, x]) => [`§l${x.nome}§r §8${preco(x)}§r\n${x.dica}`, "p_" + k, () => invoca(p, k)]));
const chefes = (p) => menu(p, "Chefes", "Aparecem na sua frente. Vencer um libera o Colosso da Seiva.\n§7Escolha um lugar aberto.", Object.entries(CHEFE).map(([k, x]) => [`§l${x.nome}§r\n${x.dica}`, "b_" + k, () => chama(p, k)]));
async function ajustes(p) {
  const d = st(p).d, L = [["sangue", "Respingo de seiva"], ["pula", "Pular cenas de cinema sempre"], ["destroi", "Golpes quebram o cenário"], ["motor", "Som do motor ligado"], ["ronco", "Ronco me segue"], ["livre", "Liberar tudo"]], f = new ModalFormData().title("Ajustes"); for (const [k, t] of L) f.toggle(t, { defaultValue: d[k] }); f.submitButton("Salvar");
  const r = await f.show(p); if (r.canceled || !p.isValid) return; L.forEach(([k], i) => d[k] = !!r.formValues[i]); salva(p); p.onScreenDisplay.setActionBar("§aAjustes salvos");
}
const ajuda = (p) => menu(p, "Como jogar", "§6Orbe na mão§r\n- Usar: liga o motor. Já ligado, solta o golpe escolhido.\n- Agachar 2x: abre este painel.\n- Bater: combo de quatro cortes.\n\n§6Seiva§r\n- Enche ao acertar e ao derrotar inimigos.\n- Com 40 ou mais, o golpe fatal não mata: o motor pega de novo. Volta a valer em 60 s.\n\n§6Cenas§r\n- Pule ou agache para pular.\n\n§6Carapaça e Colosso§r\n- Pule de novo no ar. Segure pular para planar.\n\n§7Mod original por @0neajx.", [["Voltar", "orbe", () => painel(p)]]);
