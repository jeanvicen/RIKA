// Janelas: esperam o chat fechar e cada botão leva a uma ação.
import { system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { tentar, registrar } from "./nucleo.js";
const limpo = (t) => String(t).replace(/§[0-9a-fr]/g, "");
/** @returns {Promise<any>} */
export function mostrar(p, form, vez = 0) { return form.show(p).then((r) => (r.cancelationReason === "UserBusy" && vez < 24 && p.isValid ? new Promise((ok) => system.runTimeout(() => ok(mostrar(p, form, vez + 1)), 5)) : r)); }
/** opções: [texto, ação, ícone] */
export function tela(p, titulo, corpo, opcoes, voltar) {
  const f = new ActionFormData().title(limpo(titulo)).body(corpo || " "); for (const [t, , ic] of opcoes) f.button(limpo(t), ic); if (voltar) f.button("« Voltar");
  mostrar(p, f).then((r) => { if (r.canceled || r.selection === undefined || !p.isValid) return; const a = r.selection < opcoes.length ? opcoes[r.selection][1] : voltar; tentar(() => a?.(), "tela " + titulo); }).catch((e) => registrar("tela", e));
}
/** campos: ["liga", texto, valor] | ["escolha", texto, lista, índice] | ["regua", texto, min, max, passo, valor] | ["texto", texto, exemplo] */
export function formulario(p, titulo, campos, ao) {
  const f = new ModalFormData().title(limpo(titulo));
  for (const c of campos) { if (c[0] === "liga") f.toggle(c[1], { defaultValue: c[2] }); if (c[0] === "escolha") f.dropdown(c[1], c[2], { defaultValueIndex: c[3] }); if (c[0] === "regua") f.slider(c[1], c[2], c[3], { valueStep: c[4], defaultValue: c[5] }); if (c[0] === "texto") f.textField(c[1], c[2]); }
  mostrar(p, f).then((r) => { if (!r.canceled && r.formValues && p.isValid) tentar(() => ao(r.formValues), "formulário"); }).catch((e) => registrar("formulário", e));
}
