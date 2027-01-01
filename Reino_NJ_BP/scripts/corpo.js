// O corpo de cada mob: nascer, vestir, trocar de modo e a fila que evita vários nascimentos no mesmo tick.
import { world } from "@minecraft/server";
import { ZUMBI, NS, PAPEIS, ERAS, era, cfg } from "./config.js";
import { agora, tentar } from "./util.js";

/* id da entidade -> ficha { e, id, papel, modo, esq, pos, blocos, ... } */
export const vivos = new Map();
const fila = [];
export const naFila = () => fila.length;
export const esvaziaFila = () => { fila.length = 0; };
export const vagas = () => cfg.limite - vivos.size - fila.length;

export const fichaNova = (e, papel) => ({ e, id: e.id, papel, modo: "calmo", esq: null, pos: e.location, meta: null, melhor: Infinity, parado: 0, blocos: papel === "engenheiro" ? 24 : 6, obra: null, flanco: 0, foge: 0, prox: 0 });

/* corpo = { papel, vida?, era? }; aoNascer recebe a ficha pronta */
export function pedeNascimento(dim, pos, corpo, aoNascer) { fila.push({ dim, pos, corpo, aoNascer }); }

export function nasceUm() {
  const n = fila.shift(); if (!n) return;
  tentar(() => {
    const e = world.getDimension(n.dim).spawnEntity(ZUMBI, n.pos, { spawnEvent: NS + n.corpo.papel, initialPersistence: true });
    const m = fichaNova(e, n.corpo.papel); vivos.set(m.id, m);
    m.era = n.corpo.era ?? Math.max(0, era()); veste(e, m.papel, m.era);
    if (n.corpo.vida) tentar(() => e.getComponent("minecraft:health")?.setCurrentValue(n.corpo.vida));
    n.aoNascer?.(m);
  }, undefined, "nascer");
}

/* Mob não tem o componente "equippable" na API: armadura e arma só entram por comando. */
export function veste(e, papel, n) {
  const r = ERAS[n], pe = [];
  if (r?.armadura) { pe.push(["head", "helmet"], ["chest", "chestplate"]); if (papel !== "corredor") pe.push(["legs", "leggings"], ["feet", "boots"]); }
  for (const [lugar, peca] of pe) tentar(() => e.runCommand(`replaceitem entity @s slot.armor.${lugar} 0 ${r.armadura}_${peca}`), undefined, "vestir");
  const mao = papel === "engenheiro" ? (r?.ferramenta ?? "wooden") + "_pickaxe" : !r?.arma ? null : r.arma + (papel === "bruto" ? "_axe" : "_sword");
  if (mao) tentar(() => e.runCommand(`replaceitem entity @s slot.weapon.mainhand 0 ${mao}`), undefined, "armar");
}

/* calmo, investigar, cacar, fugir. Só dispara evento quando muda: trocar grupo de componentes refaz as metas do mob e custa caro. */
export function modo(m, novo) {
  if (m.modo === novo) return;
  m.modo = novo; m.parado = 0; m.meta = null; tentar(() => m.e.triggerEvent(NS + novo), undefined, "modo");
}
export const ACAO = { nada: 0, minerar: 1, construir: 2, farejar: 3, gritar: 4 };
export function acao(m, a) { if (m.acao === a) return; m.acao = a; tentar(() => m.e.setProperty(NS + "acao", a), undefined, "acao"); }

export function papelDe(e) { return PAPEIS[tentar(() => Number(e.getProperty(NS + "papel")), 0)] ?? "soldado"; }
export const vidaDe = (m) => tentar(() => { const h = m.e.getComponent("minecraft:health"); return h ? h.currentValue / h.effectiveMax : 0; }, 0);
export const vivo = (m) => m.e.isValid;
