// Menus do Orbe e do Diário. Botões grandes, poucos por tela, pensados para o dedo.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData, MessageFormData } from "@minecraft/server-ui";
import { J, roda, tenta, agora, aviso, suja, opcoes, muda, golpeDe, salva } from "./base.js";
import { solta, resta, custo } from "./golpes.js";
import { despe } from "./formas.js";
import { hk, alterna, rei, temRei, TREINO } from "./haki.js";
import { FRUTAS } from "../dados/golpes.js";
import { CATALOGO } from "../dados/catalogo.js";
const UI = "textures/frutasnj/ui/", ABAS = [["ataque", "Ataque", "g_punho"], ["defesa", "Defesa", "g_escudo"], ["movimento", "Movimento", "g_bota"], ["transformacao", "Transformação", "g_estrela"], ["despertar", "Despertar", "g_coroa"]];
export const extras = { diario: [], admin: null };           // piratas e admin se penduram aqui
export const ehAdmin = (p) => tenta(() => p.commandPermissionLevel >= 1, false);
/** mostra e cuida do "fechou" e do erro */
export const mostra = (p, form, f) => system.run(() => form.show(p).then((r) => { if (!r.canceled) roda("menu", () => f(r)); }).catch((e) => { if (p.isValid) console.warn("[frutasnj] ERRO menu: " + e); }));
const lista = (p, titulo, corpo, botoes, volta) => { const f = new ActionFormData().title(titulo).body(corpo); const b = volta ? [...botoes, ["Voltar", "g_troca", volta]] : botoes; for (const [t, i] of b) i ? f.button(t, i.includes("/") ? i : UI + i) : f.button(t); mostra(p, f, (r) => b[r.selection]?.[2]?.()); };
export { lista };
export function menuOrbe(p) {
  const j = J(p), F = FRUTAS[j.d.f]; if (!F) return menuDiario(p);
  lista(p, F.nome, `§7${F.tipo} · Maestria §f${j.d.n}§7 (${Math.floor(j.d.xp)}/${custo(j.d.n)})\nSelecionado: §f${golpeDe(j.d.f, j.d.sel)?.nome ?? "nenhum"}`, [...ABAS.map(([id, n, i]) => [n, i, () => aba(p, id)]), ...(j.forma && !j.desp ? [["§cDesfazer forma", "g_troca", () => despe(p)]] : []), ["Haki", "g_olho", () => menuHaki(p)], ["Diário de Bordo", "g_mapa", () => menuDiario(p)]]);
}
function aba(p, id) {
  const j = J(p), F = FRUTAS[j.d.f], l = F.golpes.filter((g) => g.aba === id);
  lista(p, ABAS.find((a) => a[0] === id)[1], id === "transformacao" ? "§7Toque para virar na hora." : "§7Toque para deixar na mão. Depois é só usar o orbe.", l.map((g, i) => { const fecha = g.nivel > j.d.n, q = resta(p, g.id), prende = id === "despertar" && i > 0 && !j.desp; return [`${fecha ? "§8" : j.d.sel === g.id ? "§2" : ""}${g.nome}\n§r${fecha ? `§4Maestria ${g.nivel}` : prende ? "§4Só desperto" : q > 0 ? `§4${q.toFixed(0)} s` : "§2pronto"}`, fecha ? "g_cadeado" : `${j.d.f}_${g.icone}`, () => golpe(p, g, fecha, id, i)]; }), () => menuOrbe(p));
}
function golpe(p, g, fecha, id, i) {
  const j = J(p); const txt = `${g.desc}\n\n§7Recarga ${g.cd} s · ${g.canon ? "golpe da obra" : "adaptação para o jogo"}`; if (fecha) return lista(p, g.nome, `${txt}\n§cLibera na maestria ${g.nivel}. Use os golpes que você já tem.`, [], () => aba(p, id));
  if (id === "transformacao" || id === "despertar" && i === 0) { const m = solta(p, g.id); if (m.trim()) aviso(p, "§c" + m); return; } j.d.sel = g.id; suja(p); aviso(p, `§a${g.nome}§7 na mão · ${g.desc}`);
}
export function menuHaki(p) {
  const j = J(p), h = hk(p), e = (q, n, on) => `${n} ${h[q] ? `Nv ${h[q]}` : "(dormindo)"}\n§r${!h[q] ? "§4" + TREINO[q].split(".")[0] : on === undefined ? "§2soltar" : on ? "§2ligado" : "§8desligado"}`;
  lista(p, "Haki", `§7Fôlego: §f${Math.round(j.gas)}%\n§7Armamento acerta Logia e bate mais. Observação esquiva e sente inimigos. Rei derruba os fracos.`, [[e("a", "Armamento", j.d.ha), "g_punho", () => alterna(p, "a")], [e("o", "Observação", j.d.ho), "g_olho", () => alterna(p, "o")], [temRei(p) ? e("r", "Rei") : `Rei (dormindo)\n§4${TREINO.r.split(".")[0]}`, "g_coroa", () => rei(p)]], j.d.f ? () => menuOrbe(p) : () => menuDiario(p));
}
export function menuDiario(p) {
  lista(p, "Diário de Bordo", "§7Tudo sobre a sua viagem.", [["Como jogar", "g_mapa", () => guia(p)], ...(J(p).d.f ? [["Minha fruta", "g_estrela", () => menuOrbe(p)]] : []), ["Haki", "g_olho", () => menuHaki(p)], ...extras.diario.map(([n, i, f]) => [n, i, () => f(p)]), ["Catálogo de frutas", "g_flor", () => catalogo(p)], ["Opções", "g_config", () => config(p)], ...(extras.admin && ehAdmin(p) ? [["§4Admin", "g_cadeado", () => extras.admin(p)]] : [])]);
}
const GUIA = ["§6Achar uma fruta§r\nÁrvores raríssimas de folha florida com uma fruta só pendurada no galho baixo. Baús enterrados debaixo de uma azaleia florida sozinha. Mapas do tesouro, chefes piratas e, com muita sorte, a pesca.", "§6Comer§r\nSegure a fruta. Você ganha o Orbe, que nunca se perde. Uma fruta por pessoa, pra vida toda.", "§6Lutar§r\nToque com o Orbe: solta o golpe. Agachado + toque: menu. Agachado + soco: próximo golpe. Forma que voa: pulo duplo.", "§6Maestria§r\nUsar a fruta sobe de nível e libera golpes. No 50 vem o Despertar.", "§6Fraquezas§r\nÁgua na cintura tira os poderes e puxa pra baixo. Kairoseki apaga a fruta. Barco e navio são seus amigos.", "§6Logia§r\nGolpe comum atravessa. Quem acerta: Haki do Armamento, outra fruta, Kairoseki e chefes piratas.", "§6Piratas§r\nChefes aparecem na superfície de vez em quando. Berries compram coisas no Mercado do cartaz."];
const guia = (p) => lista(p, "Como jogar", GUIA.join("\n\n"), [], () => menuDiario(p));
function catalogo(p, t) { const tipos = ["Paramecia", "Logia", "Zoan", "Zoan Antiga", "Zoan Mítica"]; if (!t) return lista(p, "Catálogo", `§7${CATALOGO.length} frutas da obra. ${CATALOGO.filter((c) => c[3]).length} já dá pra comer.`, tipos.map((x) => [x, "g_flor", () => catalogo(p, x)]), () => menuDiario(p)); lista(p, t, CATALOGO.filter((c) => c[1] === t).map((c) => `${c[3] ? "§a✔" : "§8·"} §f${c[0]}\n   §7${c[2]}`).join("\n"), [], () => catalogo(p)); }
function config(p) {
  const d = J(p).d, adm = ehAdmin(p), o = opcoes(), f = new ModalFormData().title("Opções").toggle("Tremor de câmera", { defaultValue: d.cf.tremor }).toggle("Cutscenes", { defaultValue: d.cf.cena }).toggle("Painel do golpe na tela", { defaultValue: d.cf.hud });
  if (adm) f.toggle("MUNDO: golpes quebram o cenário", { defaultValue: o.estrago }).toggle("MUNDO: regra canônica (a segunda fruta mata)", { defaultValue: o.canonica }).toggle("MUNDO: partículas leves (celular fraco)", { defaultValue: o.leve });
  mostra(p, f, ({ formValues: v }) => { [d.cf.tremor, d.cf.cena, d.cf.hud] = v; salva(p); if (adm) { muda("estrago", v[3]); muda("canonica", v[4]); muda("leve", v[5]); } aviso(p, "§aOpções salvas"); });
}
