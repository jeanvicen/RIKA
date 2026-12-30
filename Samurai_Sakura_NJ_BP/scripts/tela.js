// Janelas: esperam o chat fechar e cada botão leva a uma ação.
import { system } from "@minecraft/server";
import { ActionFormData, ModalFormData, CustomForm } from "@minecraft/server-ui";
import { tentar, registrar, est, cfg, setCfg, quemVe, comoAlma, aviso } from "./nucleo.js";
const limpo = (t) => String(t).replace(/§[0-9a-fr]/g, ""), rotulo = (t) => (typeof t === "string" ? limpo(t) : t);
/** o que a alma escolheu acontece em quem carrega a lâmina, se ainda carregar */
const emNome = (v, q, a) => (...x) => { if (!q.isValid || est(q).alma !== v.id) return aviso(v, "§7Essa pessoa não está mais com você"); return comoAlma(v, q, () => a(...x)); };
/** @returns {Promise<any>} */
export function mostrar(p, form, vez = 0) { return form.show(p).then((r) => (r.cancelationReason === "UserBusy" && vez < 24 && p.isValid ? new Promise((ok) => system.runTimeout(() => ok(mostrar(p, form, vez + 1)), 5)) : r)); }
/** a janela que nenhum pacote de textura altera: serve quando outro mod esvazia a lista de botões do jogo */
function simples(p, titulo, corpo, opcoes, voltar, vez = 0) {
  let ja = false; const f = new CustomForm(p, limpo(titulo)), b = (t, a) => f.button(typeof t === "string" ? limpo(t).replaceAll("\n", ": ") : t, () => { if (ja) return; ja = true; try { f.close(); } catch (e) { /* já fechou sozinha */ } system.runTimeout(() => p.isValid && tentar(a, "painel " + titulo), 4); });
  if (typeof corpo === "string" ? corpo.trim() : corpo) f.label(corpo); for (const [t, a] of opcoes) b(t, a); if (voltar) b("« Voltar", voltar); else b("Voltar ao painel com ícones", () => { setCfg(p, "painel_simples", undefined); est(p).fechou = undefined; tela(p, titulo, corpo, opcoes, voltar); }); f.closeButton();
  f.show().then((r) => { if (r === "UserBusy" && !ja && vez < 24) system.runTimeout(() => p.isValid && tentar(() => simples(p, titulo, corpo, opcoes, voltar, vez + 1), "painel"), 5); }).catch((e) => { registrar("painel simples", e); if (p.isValid) setCfg(p, "painel_simples", undefined); });
}
/** opções: [texto, ação, ícone] */
export function tela(p, titulo, corpo, opcoes, voltar) {
  const v = quemVe(p); if (v.id !== p.id) { const q = p; opcoes = opcoes.map(([t, a, ic]) => [t, emNome(v, q, a), ic]); voltar = voltar && emNome(v, q, voltar); p = v; }
  if (cfg(p, "painel_simples", false)) return simples(p, titulo, corpo, opcoes, voltar);
  const f = new ActionFormData().title(limpo(titulo)).body(corpo || " "); for (const [t, , ic] of opcoes) f.button(rotulo(t), ic); if (voltar) f.button("« Voltar");
  mostrar(p, f).then((r) => { if (!p.isValid) return; const s = est(p), t = system.currentTick;
    // fechou o painel duas vezes seguidas sem nunca tocar em nada: os botões não apareceram, então o próximo abre na janela simples
    if (r.cancelationReason === "UserClosed" && (titulo === "Mil Pétalas" || titulo === "Lâmina Viva") && !s.tocou) { if (t - (s.fechou ?? -9999) < 600) setCfg(p, "painel_simples", true); s.fechou = t; }
    if (r.canceled || r.selection === undefined) return; s.tocou = true; const a = r.selection < opcoes.length ? opcoes[r.selection][1] : voltar; tentar(() => a?.(), "tela " + titulo); }).catch((e) => registrar("tela", e));
}
/** campos: ["liga", texto, valor] | ["escolha", texto, lista, índice] | ["regua", texto, min, max, passo, valor] | ["texto", texto, exemplo] */
export function formulario(p, titulo, campos, ao) {
  const v = quemVe(p); if (v.id !== p.id) { ao = emNome(v, p, ao); p = v; }
  const f = new ModalFormData().title(limpo(titulo));
  for (const c of campos) { if (c[0] === "liga") f.toggle(c[1], { defaultValue: c[2] }); if (c[0] === "escolha") f.dropdown(c[1], c[2], { defaultValueIndex: c[3] }); if (c[0] === "regua") f.slider(c[1], c[2], c[3], { valueStep: c[4], defaultValue: c[5] }); if (c[0] === "texto") f.textField(c[1], c[2]); }
  mostrar(p, f).then((r) => { if (!r.canceled && r.formValues && p.isValid) tentar(() => ao(r.formValues), "formulário"); }).catch((e) => registrar("formulário", e));
}
