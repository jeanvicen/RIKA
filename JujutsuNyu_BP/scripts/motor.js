// Jujutsu Nyu · motor dos poderes: projétil, feixe, prisão, invocação, barra de energia e regras de uso
import { world, system, EntityComponentTypes } from '@minecraft/server';
import { tenta, part, som, fx, depois, repetir, agora, soma, sub, vezes, norm, acima, dist, plano, lado, quebrar, efeito, vida, jogador, tremer, giroDe, diz, COR, jogadores, linha, solo, entre, titulo } from './util.js';
import { S, R, E, demo, maldito, maxEner, M, salvarJ } from './estado.js';
import { gesto } from './animacao.js';
import { alvos, tocados, ferir, inimigo, mirar, pontoMira } from './combate.js';
import { semBracos, limites } from './corpo.js';
import { CLAS } from './dados.js';

export const PODER = new Map(); // id -> definição
export const GRUPO = {}; // clã/arma/domínio -> [ids]
/** registra uma lista: [id, nome, nível, energia, recarga(s), descrição, função, extra] */
export function lista(grupo, l) { GRUPO[grupo] = l.map(([id, n, nv, c, cd, d, fn, x]) => { const k = `${grupo}.${id}`; PODER.set(k, { id: k, grupo, n, nv, c, cd: cd * 20, d, fn, ...x }); return k; }); }

export function projetil(p, o) {
  const dim = o.dim ?? p.dimension; let l = o.de ?? soma(p.getHeadLocation(), vezes(p.getViewDirection(), 1)), v = norm(o.dir ?? p.getViewDirection()); const vel = o.vel ?? 1.4, pegou = new Set(); let and = 0, vivo = true;
  repetir(Math.ceil((o.alc ?? 32) / vel), 1, i => {
    if (!vivo || !p.isValid) return false;
    if (o.guia?.isValid) v = norm(soma(vezes(v, 1 - (o.curva ?? .2)), vezes(norm(sub(acima(o.guia.location, 1), l)), o.curva ?? .2))); if (o.queda) v = { x: v.x, y: v.y - o.queda, z: v.z };
    const prox = soma(l, vezes(v, vel)); o.rastro?.(dim, l, i, v);
    const b = tenta(() => dim.getBlock(prox)); if (b === undefined) { vivo = false; return false; }
    if (!b.isAir && !b.isLiquid && !b.typeId.startsWith('nyu:piso') && b.typeId !== 'nyu:espelho') { if (o.fura) quebrar(dim, prox, o.fura, 90); else { vivo = false; o.fim?.(dim, l); return false; } }
    for (const e of tocados(p, prox, o.raio ?? 1.1, 8, dim)) { if (pegou.has(e.id)) continue; pegou.add(e.id); o.acerta?.(e, prox); if (!o.atravessa) { vivo = false; o.fim?.(dim, prox); return false; } }
    l = prox; and += vel;
  }, () => { if (vivo) o.fim?.(dim, l); });
}
/** Linha instantânea: devolve o ponto final e acerta todo mundo no caminho. */
export function feixe(p, alc, larg, o = {}) {
  const dim = p.dimension, a = o.de ?? p.getHeadLocation(), v = o.dir ?? p.getViewDirection(); let fim = alc;
  if (!o.atravessaBloco) { const b = tenta(() => dim.getBlockFromRay(a, v, { maxDistance: alc, includePassableBlocks: false })); if (b) fim = Math.max(1, dist(a, b.block.location)); }
  const pegou = new Map(); for (let d = 1; d <= fim; d += Math.max(1, larg * .9)) for (const e of tocados(p, soma(a, vezes(v, d)), larg, 10)) pegou.set(e.id, e);
  for (const e of pegou.values()) o.acerta?.(e); return { a, v, fim, ponto: soma(a, vezes(v, fim)), pegos: [...pegou.values()] };
}
export function prender(e, t) { if (jogador(e)) { if (demo(e) && S(e).cfg.imortal) return; R(e).preso = agora() + t; limites(e); depois(t + 1, () => e.isValid && limites(e)); } else { efeito(e, 'slowness', t, 9); efeito(e, 'weakness', t, 4); } tenta(() => e.clearVelocity()); }
export const empurrar = (e, de, f, sobe = .35) => tenta(() => { const v = plano(sub(e.location, de)); e.applyKnockback({ x: v.x * f, z: v.z * f }, sobe); });
export const puxar = (e, c, f) => tenta(() => { const v = sub(c, e.location), d = tam3(v); if (d < 1) return; const k = vezes(v, Math.min(1, f / d)); e.applyKnockback({ x: k.x, z: k.z }, Math.max(.05, k.y * .6)); });
const tam3 = a => Math.hypot(a.x, a.y, a.z);
export function investida(p, f, sobe = .15) { const v = plano(p.getViewDirection()); tenta(() => p.applyKnockback({ x: v.x * f, z: v.z * f }, sobe)); }
export function saltar(p, d) { // teleporte curto e seguro
  const dim = p.dimension, v = p.getViewDirection(); let ok; for (let i = d; i > 1; i -= 1) { const l = soma(p.location, vezes(v, i)); const a = tenta(() => dim.getBlock(acima(l, .1))), b = tenta(() => dim.getBlock(acima(l, 1.1))); if (a && b && (a.isAir || a.isLiquid) && (b.isAir || b.isLiquid)) { ok = l; break; } } if (ok) p.teleport(ok, { checkForBlocks: false }); return ok;
}
export function invocar(p, tipo, l, o = {}) {
  const e = tenta(() => p.dimension.spawnEntity('nyu:' + tipo, l)); if (!e) return; const r = R(p);
  tenta(() => { e.setDynamicProperty('nyu:dono', p.id); e.addTag('nyu_aliado'); e.triggerEvent('nyu:aliado'); e.getComponent('minecraft:tameable')?.tame(p); e.nameTag = o.nome ?? `§7${tipo[0].toUpperCase() + tipo.slice(1)} de ${p.name}`; });
  r.meus.add(e.id); if (o.dura) depois(o.dura, () => { r.meus.delete(e.id); if (e.isValid) { part(e.dimension, 'fumaca', acima(e.location, .8), { cor: CLAS[S(p).cla]?.cor }); e.remove(); } }); return e;
}
export const meus = p => { const r = R(p), l = []; for (const id of r.meus) { const e = world.getEntity(id); if (e?.isValid) l.push(e); else r.meus.delete(id); } return l; };

// ---------------------------------------------------------------- regras de uso
/** Sem Rei no mundo, os poderes abrem por nível; com Rei, só ele libera (ou liga a regra do nível). */
export const porNivel = () => M.porNivel || !M.rei;
export function liberado(p, id) { const s = S(p), d = PODER.get(id); if (!d) return false; if (s.cla === 'demo') return true; if (d.grupo === 'brasa') return s.brasas >= d.nv; if (d.grupo === 'exp') return s.desb.includes(id) || (CLAS[s.cla]?.dom === id.slice(4) && porNivel() && s.nivel >= d.nv); if (d.grupo.startsWith('dom_')) return R(p).dominio?.id === d.grupo.slice(4); if (s.desb.includes(id)) return true; return d.grupo === s.cla && (d.nv <= 1 || (porNivel() && s.nivel >= d.nv)); }
export function meusPoderes(p) { const s = S(p), r = R(p), l = []; if (r.montaria) return GRUPO[r.montaria] ?? []; if (r.dominio) l.push(...(GRUPO['dom_' + r.dominio.id] ?? [])); if (s.cla) l.push(...GRUPO[s.cla]); const dm = CLAS[s.cla]?.dom; if (dm && s.cla !== 'demo') l.push('exp.' + dm); if (s.brasas) l.push(...GRUPO.brasa); for (const d of s.desb) if (!l.includes(d)) l.push(d); return l; }
export const bloqueado = p => semBracos(p) || R(p).preso > agora() || R(p).conj > agora() || R(p).condenado;
export function usar(p, id, livre) {
  const d = PODER.get(id), s = S(p), r = R(p), t = agora(); if (!d) return false;
  if (bloqueado(p)) { if (semBracos(p)) diz(p, '§7Sem braços não dá para conjurar nada.'); return false; }
  if (!livre && !liberado(p, id)) { diz(p, `§7${d.n} está selado. ${porNivel() ? `Abre no nível ${d.nv}.` : 'Só o Rei pode liberar.'}`); return false; }
  if (r.silencio > t && !demo(p)) { diz(p, '§8Sua energia está calada.'); return false; }
  const falta = (r.cd[id] ?? 0) - t; if (falta > 0) { p.onScreenDisplay.setActionBar(`§7${d.n} volta em §f${(falta / 20).toFixed(1)}s`); r.barraAte = t + 14; return false; }
  const custo = demo(p) || r.dominio ? 0 : Math.round(d.c * (r.bonus.olhar > t ? .5 : 1) * (r.pesado ? 2 : 1)); if (s.ener < custo) { p.onScreenDisplay.setActionBar(`§cEnergia insuficiente §7(${Math.floor(s.ener)}/${custo}) — segure agachado para carregar`); r.barraAte = t + 20; return false; }
  let ok; try { ok = d.fn(p, d); } catch (e) { console.error(`[Nyu] ${id}: ${e} ${e.stack}`); ok = false; } if (ok === false) return false;
  s.ener -= custo; r.cd[id] = t + Math.round(d.cd * (demo(p) ? .35 : r.dominio ? .5 : 1)); r.raiva += .5; return true;
}
