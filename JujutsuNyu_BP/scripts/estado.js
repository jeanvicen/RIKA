// Jujutsu Nyu · estado de cada jogador (persistente) e do mundo
import { world, ItemStack, EquipmentSlot, ItemLockMode } from '@minecraft/server';
import { tenta, erro, agora, jogadores, diz, titulo, som, part, mundo, efeito, vida } from './util.js';
import { CLAS } from './dados.js';

const novo = () => ({ v: 1, cla: null, mald: false, nivel: 1, xp: 0, ener: 100, desb: [], sel: null, arma: {}, sangue: 0, mestre: null, mestreNome: '', rank: 0, brasas: 0, capt: [], missao: null, fase: 0,
  corpo: { bd: [100, 0, 0, 0], be: [100, 0, 0, 0], pd: [100, 0, 0, 0], pe: [100, 0, 0, 0] }, // [vida, estado 0 ok 1 ferido 2 cortado 3 regenerando, enfaixado, contador]
  tog: {}, cfg: { corpoHud: 0, cinema: true, imortal: true, cortavel: true, furia: false } });
const mem = new Map();
/** Estado completo: s = salvo, r = só desta sessão */
export function E(p) {
  let e = mem.get(p.id);
  if (!e) {
    let s = novo(); const t = tenta(() => p.getDynamicProperty('nyu:s'));
    if (typeof t === 'string') try { const l = JSON.parse(t); s = { ...s, ...l, cfg: { ...s.cfg, ...l.cfg }, corpo: { ...s.corpo, ...l.corpo } }; } catch (x) { erro(x, 'estado'); }
    e = { s, r: { cd: {}, conj: 0, preso: 0, adapt: {}, bonus: {}, aliados: new Set(), combo: 0, comboT: 0, raiva: 0, ult: 0, meus: new Set() } }; mem.set(p.id, e);
  }
  return e;
}
export const S = p => E(p).s, R = p => E(p).r;
export const salvarJ = p => tenta(() => p.setDynamicProperty('nyu:s', JSON.stringify(S(p))));
export const esquecer = id => mem.delete(id);
export const demo = p => S(p).cla === 'demo';
export const maldito = p => { const s = S(p); return s.mald || s.cla === 'demo'; };
export const servoDe = (servo, rei) => S(servo).mestre === rei.id;
export const maxEner = s => Math.round((100 + s.nivel * 8 + s.brasas * 10) * (CLAS[s.cla]?.ener ?? 1));
export const xpPara = n => 60 + n * 36;

// ---- mundo
export const M = { donos: {}, porNivel: false, pvp: true, destruir: true, brasas: 0, estr: {}, rei: null };
export function carregarMundo() { const t = world.getDynamicProperty('nyu:m'); if (typeof t === 'string') try { Object.assign(M, JSON.parse(t)); } catch (e) { erro(e, 'mundo'); } mundo.destruir = M.destruir; }
export function salvarMundo() { mundo.destruir = M.destruir; tenta(() => world.setDynamicProperty('nyu:m', JSON.stringify(M))); }

// ---- itens que nunca se perdem
export function dar(p, id, q = 1) { const i = new ItemStack('nyu:' + id, q), c = p.getComponent('minecraft:inventory')?.container; const sobra = c?.addItem(i); if (sobra) p.dimension.spawnItem(sobra, p.location); }
export function garantirOrbe(p) {
  const s = S(p); if (!s.cla) return; const id = 'nyu:orbe_' + s.cla, c = p.getComponent('minecraft:inventory')?.container; if (!c) return;
  let tem = false;
  for (let i = 0; i < c.size; i++) { const t = c.getItem(i); if (!t?.typeId.startsWith('nyu:orbe_')) continue; if (t.typeId === id && !tem) tem = true; else c.setItem(i); }
  if (tem || !c.emptySlotsCount) return;
  const it = new ItemStack(id, 1); it.keepOnDeath = true; it.lockMode = ItemLockMode.inventory; it.setLore([`§7${CLAS[s.cla].tema}`, '§8Agache 2x segurando: painel', '§8Toque/use: solta o poder', '§8Segure agachado: carrega energia']);
  let vago; for (let i = 8; i >= 0; i--) if (!c.getItem(i)) vago = i; if (vago !== undefined) c.setItem(vago, it); else c.addItem(it);
}
export const cabeca = p => tenta(() => p.getComponent('minecraft:equippable')?.getEquipment(EquipmentSlot.Head));
export function porNyu(p, fase) {
  const it = new ItemStack('nyu:migu_' + fase, 1); it.keepOnDeath = true; it.setLore(['§dNyu, a maldição viva do Rei.', '§7Imortal. Nunca se perde.']);
  const eq = p.getComponent('minecraft:equippable'), a = eq.getEquipment(EquipmentSlot.Head); if (a && !a.typeId.startsWith('nyu:migu_')) { const s = p.getComponent('minecraft:inventory').container.addItem(a); if (s) p.dimension.spawnItem(s, p.location); }
  eq.setEquipment(EquipmentSlot.Head, it);
}
export const naMao = p => tenta(() => p.getComponent('minecraft:equippable')?.getEquipment(EquipmentSlot.Mainhand));
export function gastar(p, q = 1) { const eq = p.getComponent('minecraft:equippable'), it = eq.getEquipment(EquipmentSlot.Mainhand); if (!it) return; if (it.amount > q) { it.amount -= q; eq.setEquipment(EquipmentSlot.Mainhand, it); } else eq.setEquipment(EquipmentSlot.Mainhand); }

// ---- clã, nível, raça
export function donoDe(cla) { return cla === 'livre' ? null : M.donos[cla] ?? null; }
export function virarCla(p, cla, forca = false) {
  const s = S(p); if (s.cla === cla) return true; const d = donoDe(cla); if (d && d.id !== p.id && !forca) return false;
  if (d && d.id !== p.id) { const o = jogadores().find(x => x.id === d.id); if (o) { S(o).cla = 'livre'; S(o).desb = []; S(o).sel = null; garantirOrbe(o); salvarJ(o); diz(o, '§cO Rei tirou o seu clã.'); } }
  if (s.cla && M.donos[s.cla]?.id === p.id) delete M.donos[s.cla];
  if (cla !== 'livre') M.donos[cla] = { id: p.id, nome: p.name };
  s.cla = cla; s.sel = null; s.tog = {}; s.desb = []; s.ener = maxEner(s); salvarMundo(); salvarJ(p); garantirOrbe(p); vidaMax(p); return true;
}
export function vidaMax(p) { // corações extras por nível, clã, sangue e brasas
  const s = S(p); const a = Math.floor((CLAS[s.cla]?.vida ?? 0) * .7 + s.nivel / 14 + s.sangue / 6 + s.brasas / 8 + (s.mald ? 1 : 0));
  const at = tenta(() => p.getEffect('health_boost')); if (a <= 0) { if (at) p.removeEffect('health_boost'); return; }
  if (at?.amplifier !== Math.min(5, a) - 1 || at.duration < 4000) { const h = vida(p)?.currentValue; efeito(p, 'health_boost', 20000000, Math.min(5, a) - 1); if (h > 0) tenta(() => vida(p).setCurrentValue(Math.min(h, vida(p).effectiveMax))); }
}
export function ganharXp(p, q) {
  const s = S(p); if (!s.cla || s.cla === 'demo') return; s.xp += Math.round(q); let subiu = false;
  while (s.nivel < 60 && s.xp >= xpPara(s.nivel)) { s.xp -= xpPara(s.nivel); s.nivel++; subiu = true; }
  if (!subiu) return; vidaMax(p); s.ener = maxEner(s); titulo(p, `§dNível ${s.nivel}`, M.porNivel || !M.rei ? '§7Veja os poderes novos no painel' : '§7O Rei pode liberar mais poderes', [3, 24, 8]);
  som(p.dimension, 'random.levelup', p.location, 1, 1.2); part(p.dimension, 'estrela', p.location, { cor: CLAS[s.cla].cor, n: 24 }); salvarJ(p);
}
export function dose(p, rei, q = 1) { // sangue do Rei
  const s = S(p); if (s.cla === 'demo') return; const era = s.mald; s.mald = true; s.sangue += q; if (rei) { s.mestre = rei.id; s.mestreNome = rei.name; }
  p.addTag('nyu_servo'); vidaMax(p); salvarJ(p);
  titulo(p, era ? '§4O sangue ferve' : '§4Você virou uma maldição', `§cDoses do Rei: ${s.sangue}`, [4, 40, 14]);
  part(p.dimension, 'sangue_nevoa', p.location, { n: 24, tam: 1 }); part(p.dimension, 'suga', p.location, { cor: COR_S, raio: 4, n: 30 }); som(p.dimension, 'mob.warden.heartbeat', p.location, 2, .7); efeito(p, 'nausea', 100); efeito(p, 'regeneration', 100, 2);
}
const COR_S = [.8, .02, .08];
export function humanizar(p) { const s = S(p); s.mald = false; s.sangue = 0; s.mestre = null; s.mestreNome = ''; s.rank = 0; p.removeTag('nyu_servo'); vidaMax(p); salvarJ(p); }
export const tick = agora;
