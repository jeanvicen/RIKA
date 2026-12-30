import { system } from '@minecraft/server';
import { KATANA, NS, PODERES, cfgMundo } from './config.js';

/** @type {Map<string, any>} */
const M = new Map();
export function est(p) {
  let s = M.get(p.id);
  if (!s) {
    let cds = {};
    try { cds = JSON.parse(String(p.getDynamicProperty(NS + ':cds') ?? '{}')); } catch { /* dado antigo */ }
    for (const k in cds) if (!k.includes(':') || cds[k] < Date.now()) delete cds[k];
    let eq = String(p.getDynamicProperty(NS + ':eq') ?? 'purple');
    if (!PODERES.some(k => k.id === eq)) eq = 'purple';
    M.set(p.id, s = { eq, cds, trava: 0, imune: 0, semQueda: 0, carga: undefined, inicioUso: -99, usoTick: -99, menu: false, azul: undefined, dominio: undefined, blocos: undefined, asas: undefined, msg: undefined });
  }
  return s;
}
export function esquecer(id) { M.delete(id); }
export const agora = () => system.currentTick;
export function equipar(p, id) { est(p).eq = id; p.setDynamicProperty(NS + ':eq', id); }

/** recargas: chave "poder:golpe" */
export function falta(p, k) { return cfgMundo().recargas ? Math.max(0, ((est(p).cds[k] ?? 0) - Date.now()) / 1000) : 0; }
export function recarregar(p, k, seg) {
  if (seg <= 0) return;
  const s = est(p); s.cds[k] = Date.now() + seg * 1000;
  if (seg >= 8) p.setDynamicProperty(NS + ':cds', JSON.stringify(s.cds));
}
export function naMao(p) {
  try { return p.getComponent('minecraft:inventory')?.container?.getItem(p.selectedSlotIndex); } catch { return undefined; }
}
export const comKatana = p => naMao(p)?.typeId === KATANA;
/** poder que o item na mão comanda: a katana usa o equipado, o selo usa o dele */
export function poderDe(p, id) { return id === KATANA ? est(p).eq : id?.startsWith(NS + ':selo_') ? id.slice(NS.length + 6) : undefined; }
export function possui(p) {
  try {
    const c = p.getComponent('minecraft:inventory')?.container;
    for (let i = 0; i < (c?.size ?? 0); i++) if (c.getItem(i)?.typeId === KATANA) return true;
  } catch { /* saindo do mundo */ }
  return false;
}
/** Mensagem curta na barra de ação, segura por ~1,5 s. */
export function dizer(p, t, ticks = 30) { const s = est(p); s.msg = { t, ate: agora() + ticks }; try { p.onScreenDisplay.setActionBar(t); } catch { /* saiu */ } }
