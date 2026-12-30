import { system } from '@minecraft/server';
import { KATANA, NS, PODERES } from './config.js';

/** @type {Map<string, any>} */
const M = new Map();
export function est(p) {
  let s = M.get(p.id);
  if (!s) {
    let cds = {};
    try { cds = JSON.parse(String(p.getDynamicProperty(NS + ':cds') ?? '{}')); } catch { /* dado antigo */ }
    let eq = String(p.getDynamicProperty(NS + ':eq') ?? 'corte');
    if (!PODERES.some(k => k.id === eq)) eq = 'corte';
    M.set(p.id, s = { eq, cds, trava: 0, imune: 0, semQueda: 0, bonus: 0, carga: undefined, inicioUso: -99, usoTick: -99, menu: false, escudo: undefined, dominio: undefined, apoc: false, disfarce: undefined, defensivo: 0, golpe: 0, msg: undefined });
  }
  return s;
}
export function esquecer(id) { M.delete(id); }
export const agora = () => system.currentTick;
export function equipar(p, id) { est(p).eq = id; p.setDynamicProperty(NS + ':eq', id); }

export function falta(p, id) { return Math.max(0, ((est(p).cds[id] ?? 0) - Date.now()) / 1000); }
export function recarregar(p, id, seg) {
  if (seg <= 0) return;
  const s = est(p); s.cds[id] = Date.now() + seg * 1000;
  p.setDynamicProperty(NS + ':cds', JSON.stringify(s.cds));
  try { p.startItemCooldown('kurokami_' + id, Math.round(seg * 20)); } catch { /* sem selo */ }
}
export function naMao(p) {
  try { return p.getComponent('minecraft:inventory')?.container?.getItem(p.selectedSlotIndex); } catch { return undefined; }
}
export const comKatana = p => naMao(p)?.typeId === KATANA;
export function possui(p) {
  try {
    const c = p.getComponent('minecraft:inventory')?.container;
    for (let i = 0; i < (c?.size ?? 0); i++) if (c.getItem(i)?.typeId === KATANA) return true;
  } catch { /* saindo do mundo */ }
  return false;
}
/** Mensagem curta na barra de ação, segura por ~1,5 s. */
export function dizer(p, t) { const s = est(p); s.msg = { t, ate: agora() + 30 }; try { p.onScreenDisplay.setActionBar(t); } catch { /* saiu */ } }
export const imune = p => { const s = est(p); return s.imune > agora() || !!s.dominio || s.apoc; };
