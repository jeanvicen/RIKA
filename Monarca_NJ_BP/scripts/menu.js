// O menu do Orbe: abas com ícones.
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { dist, menos, norma, aviso, gesto, somDe, treme, tentar } from "./base.js";
import { dados, salva, total, nome, mobDe, feridas, PATENTES, COR, GENERAIS, vidaDe, danoDe } from "./arsenal.js";
import { ativas, naFila, vagas, livres, escolhe, invoca, recolhe, manda, ordem } from "./sombras.js";
import { marca, troca, mao, furtividade, arrancada, sede, dominio } from "./poderes.js";
import { ATRIB, precisa } from "./sistema.js";
import { exercito } from "./cena.js";
import { adaga, temAdaga } from "./itens.js";
import { coroado } from "./coroados.js";
const I = (n) => "textures/monarca/menu/" + n, T = "§5Orbe das Sombras", barra = (a, b, n = 16) => { const k = Math.round((n * Math.min(a, b)) / b); return "§d" + "█".repeat(k) + "§8" + "█".repeat(n - k); };
async function tela(p, titulo, corpo, botoes, volta) {
  const f = new ActionFormData().title(titulo).body(corpo), l = [...botoes, ...(volta ? [["Voltar", I("voltar"), volta]] : [])]; for (const [t, i] of l) f.button(t, i);
  const r = await f.show(p); if (r.canceled || !p.isValid || !coroado(p)) return; await l[r.selection][2]?.(p);
}
export const abre = (p) => principal(p).catch((x) => { if (p.isValid) console.warn("[Monarca] menu: " + x + "\n" + (x?.stack ?? "")); });
export function tudo(p) { gesto(p, "recolhe"); const n = recolhe(p); aviso(p, n ? `§d${n} §7sombras voltaram ao Arsenal` : "§7Nenhuma sombra em campo"); }
function principal(p) {
  const d = dados(p), a = ativas(p).length; return tela(p, T, `§7Em campo §d${a}§7/§f${d.cfg.limite}   §7Arsenal §d${total(p)}   §7Nível §d${d.nv}\n`, [
    ["Exército completo", I("exercito"), (q) => exercito(q)], ["Recolher tudo", I("recolher"), tudo], ["Invocar", I("invocar"), invocar], ["Ordens", I("ordens"), ordens], ["Poderes", I("coroa"), poderes], ["Sistema", I("sistema"), sistema], ["Ajustes", I("ajustes"), ajustes]]);
}
const tipos = (p) => Object.keys(dados(p).t).sort((a, b) => GENERAIS.includes(b) - GENERAIS.includes(a) || nome(a).localeCompare(nome(b)));
function invocar(p) {
  const l = tipos(p).map((c) => [c, livres(p, c).reduce((a, b) => a + b, 0), dados(p).t[c].reduce((a, b) => a + b, 0)]);
  return tela(p, "§5Invocar", `§7Vagas em campo: §d${vagas(p)}   §7Se recuperando: §d${feridas(p).length}\n`, [["Exército completo", I("exercito"), (q) => exercito(q)], ...l.map(([c, n, t]) => [`${nome(c)}\n${n ? "§5" : "§8"}${n} de ${t}`, "textures/monarca/rosto/" + mobDe(c), () => quantas(p, c)])], principal);
}
async function quantas(p, c) {
  const n = Math.min(livres(p, c).reduce((a, b) => a + b, 0), vagas(p)); if (!n) { aviso(p, vagas(p) ? "§7Nenhuma disponível agora" : "§7Limite em campo atingido"); return; } let q = 1;
  if (n > 1) { const r = await new ModalFormData().title("§5" + nome(c)).slider("Quantas sombras", 1, n, { defaultValue: Math.min(n, 5), valueStep: 1 }).submitButton("Invocar").show(p); if (r.canceled || !p.isValid || !coroado(p)) return; q = Number(r.formValues?.[0] ?? 1); }
  gesto(p, "ergue"); somDe(p, "levante", 0.6, 1.15); treme(p, 0.2, 0.5); const k = invoca(p, escolhe(p, c, q)); aviso(p, `§5◆ §f${k} §d${nome(c)}`);
}
const ORD = { segue: "Seguir", fica: "Ficar", guarda: "Formação de guarda" };
function ordens(p) {
  const da = (m) => (q) => { manda(q, m); gesto(q, "aponta"); somDe(q, "orbe", 0.7, 0.9); aviso(q, "§5◆ §d" + ORD[m]); };
  return tela(p, "§5Ordens", `§7Ordem atual: §d${ORD[ordem(p)]}\n`, [["Atacar meu alvo", I("atacar"), marca], ["Seguir", I("seguir"), da("segue")], ["Ficar", I("ficar"), da("fica")], ["Formação de guarda", I("guarda"), da("guarda")]], principal);
}
function poderes(p) {
  return tela(p, "§5Poderes", "§7Mire antes de abrir o Orbe.\n", [["Troca de Sombra", I("troca"), trocas], ["Mão do Eclipse\n§8ergue e arremessa", I("mao"), mao], ["Furtividade", I("furtivo"), furtividade], ["Arrancada", I("arrancada"), arrancada], [temAdaga(p) ? "Guardar a Adaga" : "Adagas do Eclipse", I("adagas"), adaga], ["Sede de Sangue\n§8enfraquece em volta", I("sede"), sede], ["Domínio do Monarca", I("dominio"), dominio], ["Montar Vharun", I("montar"), montar]], principal);
}
function trocas(p) {
  const o = p.getHeadLocation(), v = p.getViewDirection(), l = ativas(p).filter((s) => s.fase === 1 && s.e.isValid && s.e.dimension.id === p.dimension.id).map((s) => { const u = norma(menos(s.e.location, o)); return [s, u.x * v.x + u.y * v.y + u.z * v.z]; }).sort((a, b) => b[1] - a[1]).slice(0, 14); if (!l.length) { aviso(p, "§7Nenhuma sombra em campo"); return; }
  return tela(p, "§5Troca de Sombra", "§7As primeiras são as que estão na sua mira.\n", l.map(([s]) => [`${nome(s.chave)}\n§8${Math.round(dist(s.e.location, p.location))} blocos`, "textures/monarca/rosto/" + mobDe(s.chave), () => troca(p, s)]), poderes);
}
function montar(p) {
  const s = ativas(p).find((x) => x.chave === "vharun"); if (!s) { const k = invoca(p, escolhe(p, "vharun", 1)); aviso(p, k ? "§dVharun está chegando. Toque nele para montar" : "§7Vharun não pode vir agora"); return; }
  if (s.fase === 1 && !s.montada) tentar(() => { s.e.teleport(p.location); s.e.getComponent("minecraft:rideable")?.addRider(p); });
}
function sistema(p) {
  const d = dados(p), q = precisa(d.nv), c = [0, 0, 0, 0, 0]; for (const t of Object.values(d.t)) t.forEach((n, i) => (c[i] += n));
  return tela(p, "§5Sistema", `§f${p.name}   §7Nível §d${d.nv}\n${barra(d.xp, q)} §7${d.xp}/${q} XP\n\n` + Object.entries(ATRIB).map(([k, [n]]) => `§7${n}: §d${d.at[k]}`).join("\n") + `\n§7Pontos livres: §d${d.pts}\n\n§7Abates seus: §f${d.k}\n\n` + PATENTES.map((n, i) => `${COR[i]}${n}: §f${c[i]}`).join("\n") + "\n", [[`Atributos${d.pts ? ` (${d.pts})` : ""}`, I("atributos"), atributos], ["Patentes das sombras", I("patente"), patentes]], principal);
}
function atributos(p) {
  const d = dados(p); return tela(p, "§5Atributos", `§7Pontos livres: §d${d.pts}\n`, Object.entries(ATRIB).map(([k, [n, t]]) => [`${n}: ${d.at[k]}\n§8${t}`, I("atributos"), (q) => { if (d.pts > 0) { d.pts--; d.at[k]++; salva(q); somDe(q, "sistema", 0.8, 1.1); } else aviso(q, "§7Sem pontos. Suba de nível!"); return atributos(q); }]), sistema);
}
function patentes(p) {
  const d = dados(p); return tela(p, "§5Patentes", "§7Sombras sobem de patente derrotando inimigos.\n\n" + tipos(p).map((c) => `§f${nome(c)}: ` + d.t[c].map((n, i) => (n ? `${COR[i]}${n} ${PATENTES[i]} §8(${vidaDe(c, i)} vida, ${danoDe(c, i)} dano)` : "")).filter(Boolean).join("§7, ")).join("\n") + "\n", [], sistema);
}
async function ajustes(p) {
  const c = dados(p).cfg, r = await new ModalFormData().title("§5Ajustes").dropdown("LEVANTE-SE", ["Janela com botão", "Agachar sobre o corpo", "Automático"], { defaultValueIndex: c.modo }).slider("Sombras em campo ao mesmo tempo\n§cAcima de 40 pode travar o celular§r", 10, 100, { defaultValue: c.limite, valueStep: 5 }).toggle("Câmera de cinema no Exército completo", { defaultValue: c.camera }).submitButton("Salvar").show(p); if (r.canceled || !p.isValid) return;
  const [m, l, k] = r.formValues ?? []; c.modo = Number(m); c.limite = Math.max(10, Math.min(100, Number(l))); c.camera = !!k; salva(p); somDe(p, "sistema"); if (c.limite > 40) p.sendMessage(`§e⚠ ${c.limite} sombras ao mesmo tempo pode dar lag. Se travar, baixe para 30.`);
}
