// Jujutsu Nyu · combate: dano justo (nada de matar num golpe só), defesas, adaptação, combos e morte
import { world, system, EntityDamageCause as Causa, EntitySwingSource } from '@minecraft/server';
import { tenta, part, som, fx, depois, agora, vida, jogador, criativo, soma, sub, vezes, norm, acima, dist, plano, sorte, entre, lim, efeito, tremer, giroDe, diz, COR, oculto, um, titulo, repetir } from './util.js';
import { S, R, demo, maldito, M, ganharXp, naMao, dar, vidaMax, salvarJ } from './estado.js';
import { CLAS, FASES, TETO, classeDe, MALD } from './dados.js';
import { gesto } from './animacao.js';
import { ferirMembro, pedaco, cortar, semBracos, curarTudo } from './corpo.js';

export const ganchos = { condenar: null, montaria: null, morreuMob: [], morreuJogador: [] };
export const quemBateu = new Map(); // id da vítima -> id do último agressor
const memMob = new Map(); // adaptação e trégua dos mobs
export const M_ = e => { let m = memMob.get(e.id); if (!m) memMob.set(e.id, m = { t: 0, adapt: {} }); m.t = agora(); return m; };
system.runInterval(() => { const t = agora(); for (const [k, v] of memMob) if (t - v.t > 2400) memMob.delete(k); }, 1200);

export const donoDoMob = e => tenta(() => e.getDynamicProperty('nyu:dono'));
export function inimigo(p, e) {
  if (!e?.isValid || e.id === p.id) return false; const dono = donoDoMob(e); if (dono === p.id) return false;
  if (jogador(e)) { if (!M.pvp || criativo(e) && !demo(e)) return false; const a = S(p), b = S(e); if (a.mestre === e.id || b.mestre === p.id || (a.mestre && a.mestre === b.mestre) || R(p).aliados.has(e.id)) return false; return true; }
  if (dono) { const d = world.getEntity(dono); if (d && jogador(d) && !inimigo(p, d)) return false; }
  return !!vida(e);
}
export const alvos = (p, c, r, max = 24, dim = p.dimension) => tenta(() => dim.getEntities({ location: c, maxDistance: r, ...oculto }).filter(e => inimigo(p, e)).slice(0, max), []);
/** O ponto encosta no corpo do alvo? (getEntities mede só até o pé, e tiro na altura da cabeça passava reto) */
export function toca(e, c, r) { const l = e.location, h = Math.max(.6, (tenta(() => e.getHeadLocation().y) ?? l.y + 1) - l.y), y = lim(c.y, l.y, l.y + h); return Math.hypot(c.x - l.x, c.y - y, c.z - l.z) <= r + h * .12; }
export const tocados = (p, c, r, max = 24, dim) => alvos(p, acima(c, -1), r + 6, 40, dim).filter(e => toca(e, c, r)).slice(0, max);
export function mirar(p, d = 24) {
  const o = p.getHeadLocation(), v = p.getViewDirection();
  const h = tenta(() => p.getEntitiesFromViewDirection({ maxDistance: d, ignoreBlockCollision: false }), []).map(x => x.entity).find(e => inimigo(p, e)); if (h) return h;
  let m, n = .93; for (const e of alvos(p, soma(o, vezes(v, d / 2)), d / 2 + 2)) { const a = sub(acima(e.location, 1), o), k = norm(a), c = k.x * v.x + k.y * v.y + k.z * v.z; if (c > n) { n = c; m = e; } } return m; // mira assistida para celular
}
export const cone = (p, d, abre = .5) => { const v = p.getViewDirection(), o = p.getHeadLocation(); return alvos(p, p.location, d).filter(e => { const k = norm(sub(acima(e.location, .9), o)); return k.x * v.x + k.y * v.y + k.z * v.z > abre || dist(e.location, p.location) < 1.6; }); };
/** Onde o poder cai: em quem está na mira; sem ninguém, no bloco olhado. */
export function pontoMira(p, d = 24) { const a = mirar(p, d); if (a) return { ...a.location }; const b = tenta(() => p.getBlockFromViewDirection({ maxDistance: d, includePassableBlocks: false })); return b ? soma(b.block.location, { x: .5, y: b.face === 'Up' ? 1 : .5, z: .5 }) : soma(p.getHeadLocation(), vezes(p.getViewDirection(), d)); }

const ELEM = { corte: COR.rubro, impacto: COR.branco, fogo: COR.fogo, som: COR.bronze, raio: COR.ouro, gelo: COR.gelo, tinta: COR.tinta, sangue: COR.sangue, luz: COR.ouro, astral: COR.astral, petala: COR.rosa, mordida: COR.rubro };
export function poder(p) { // multiplicador de ataque
  const s = S(p), r = R(p); return (1 + s.nivel * .028 + s.brasas * .03 + s.sangue * .06 + s.rank * .05 + FASES[s.cla === 'demo' ? s.fase : 0].forca * .16) * (s.cla === 'demo' ? 1.9 : 1) * (r.dominio ? 1.25 : 1) * (r.bonus.dano > agora() ? 1.4 : 1) * (semBracos(p) ? .5 : 1);
}
/** Passa o golpe pelas defesas do alvo. Só mexe em memória: pode rodar dentro de evento "before". */
function defender(alvo, d, tipo, por, fura, leve) {
  const hp = vida(alvo), max = Math.max(1, hp?.effectiveMax ?? 20);
  if (jogador(alvo)) {
    const s = S(alvo), r = R(alvo), t = agora();
    if (r.condenado || r.intocavel > t) return { d: 0, motivo: r.condenado ? 'condenado' : 'passa' };
    if (s.cla === 'demo') { if (s.cfg.imortal) return { d: 0, motivo: s.tog.sangue ? 'sangue' : s.tog.sakura !== false ? 'petala' : 'rei' }; if (s.tog.sangue) d *= .4; if (s.tog.sakura !== false) d *= .5; }
    if (r.bonus.instinto > t && !fura && sorte(.55)) return { d: 0, motivo: 'esquiva' };
    if (s.tog.casulo && !fura && s.ener > d * 1.5) { s.ener -= d * 1.5; return { d: 0, motivo: 'casulo' }; }
    if (r.bonus.escudo > t && !fura) d *= .35;
    if (s.cla === 'carrilhao' || r.bonus.adapta > t) { const a = r.adapt[tipo] ?? 0; r.adapt[tipo] = Math.min(.8, a + (r.dominio ? .16 : .08)); if (!fura) d *= 1 - a; if (a < .8 && a + .08 >= .8) r.adaptou = tipo; }
    d *= 1 - lim(s.nivel * .006 + s.sangue * .01 + s.brasas * .008, 0, .5); d = Math.min(d, max * (leve ? .05 : r.ult > t ? .26 : .19));
    if (por && por.id !== alvo.id && jogador(por)) { // uma conjurada cheia de golpes não pode matar sozinha: até 60% da vida a cada 2 s, por atacante
      const j = r.janela ??= {}; let w = j[por.id]; if (!w || t > w.t + 40) w = j[por.id] = { t, s: 0 }; d = Math.min(d, max * .6 - w.s); if (d <= .05) return { d: 0, motivo: 'passa' }; w.s += d;
    }
  } else { const cl = classeDe(alvo); if (cl === 'S' || cl === 'Z') { const m = M_(alvo); if (alvo.typeId === 'nyu:carrilhao') { const a = m.adapt[tipo] ?? 0; m.adapt[tipo] = Math.min(.7, a + .05); if (!fura) d *= 1 - a; } } if (cl) d = Math.min(d, max * TETO[cl]); }
  return { d };
}
function reacao(alvo, motivo) {
  const l = acima(alvo.location, 1), dim = alvo.dimension;
  if (motivo === 'petala') { part(dim, 'petala_orbita', alvo.location, { n: 16 }); part(dim, 'petala', l, { n: 10 }); som(dim, 'dig.grass', l, .8, 1.5); }
  else if (motivo === 'sangue') { part(dim, 'sangue', l, { n: 16, vel: 5 }); fx(dim, 'esfera', alvo.location, { cor: COR.sangue, esc: 1.5, dura: 7 }); som(dim, 'mob.slime.squish', l, 1, .7); }
  else if (motivo === 'casulo') { fx(dim, 'esfera', alvo.location, { cor: COR.astral, esc: 1.5, dura: 7 }); part(dim, 'estrela', l, { cor: COR.astral, n: 6 }); som(dim, 'block.beehive.drip', l, 1, .5); }
  else if (motivo === 'esquiva') { gesto(alvo, 'defesa', { t: 8 }); part(dim, 'corte_ar', l, { cor: COR.lua, tam: 1.2 }); som(dim, 'random.bow', l, .7, 1.7); const v = plano(alvo.getViewDirection()); tenta(() => alvo.applyKnockback({ x: -v.z * (sorte(.5) ? 1 : -1), z: v.x * (sorte(.5) ? 1 : -1) }, .12)); }
  else if (motivo === 'condenado') { gesto(alvo, 'cortado', { t: 10 }); part(dim, 'sangue', l, { n: 18 }); part(dim, 'corte_ar', l, { cor: COR.rubro }); }
}
function sangrar(alvo, tipo, d, por) {
  const l = acima(alvo.location, tenta(() => alvo.getHeadLocation().y - alvo.location.y, 1) * .62), dim = alvo.dimension, dir = por?.isValid ? norm(sub(l, acima(por.location, 1))) : { x: 0, y: .5, z: 0 };
  if (tipo === 'corte' || tipo === 'mordida' || tipo === 'sangue') { part(dim, 'sangue', l, { n: lim(6 + d * 1.2, 6, 26), vel: 5, dir: { x: dir.x, y: .45, z: dir.z } }); if (d > 6) part(dim, 'sangue_nevoa', l, { n: 4 }); }
  if (tipo !== 'mordida') part(dim, 'faisca', l, { cor: ELEM[tipo] ?? COR.branco, n: 7 });
  if (jogador(alvo)) tremer(dim, alvo.location, 1.5, lim(d / 24, .08, .5), .2);
}
let interno = 0;
/** Tira vida mesmo com o alvo piscando (golpes múltiplos), respeitando a morte normal do jogo. */
export function golpeSeco(alvo, d, por) {
  const h = vida(alvo); if (!h || d <= 0 || h.currentValue <= 0) return false; const antes = h.currentValue; interno++;
  try {
    const ok = alvo.applyDamage(d, por?.isValid ? { cause: Causa.entityAttack, damagingEntity: por } : { cause: Causa.override });
    const h2 = vida(alvo); const falta = h2 ? h2.currentValue - (antes - d) : 0;
    if (h2 && h2.currentValue > 0 && falta > .05) { if (antes - d <= 0) { if (!alvo.applyDamage(9999, { cause: Causa.override })) alvo.kill(); } else h2.setCurrentValue(Math.max(.5, antes - d)); }
    return ok || true;
  } catch { return false; } finally { interno--; }
}
/** Golpe de poder. o = {por, tipo, kb, sobe, membro, leve, fura} */
export function ferir(alvo, base, o = {}) {
  if (!alvo?.isValid || !vida(alvo) || vida(alvo).currentValue <= 0) return 0; const { por, tipo = 'impacto' } = o;
  let d = base * (por && jogador(por) ? poder(por) : 1) * entre(.9, 1.12); const r = defender(alvo, d, tipo, por, o.fura, o.leve);
  if (r.motivo) { reacao(alvo, r.motivo); if (r.motivo !== 'passa' && jogador(alvo) && tipo === 'corte' && o.membro && r.motivo !== 'casulo' && r.motivo !== 'esquiva') ferirMembro(alvo, 45, sorte(.5)); return 0; }
  d = r.d; if (por) { quemBateu.set(alvo.id, por.id); if (jogador(por)) R(por).raiva += .6; } if (jogador(alvo)) R(alvo).raiva += 1;
  if (jogador(alvo) && !criativo(alvo) && vida(alvo).currentValue - d <= .5 && segurarMorte(alvo, por)) { sangrar(alvo, 'corte', 12, por); return d; }
  sangrar(alvo, tipo, d, por); golpeSeco(alvo, d, por);
  if (!alvo.isValid) return d;
  if (o.kb || o.sobe) { const v = por ? plano(sub(alvo.location, o.de ?? por.location)) : { x: 0, z: 0 }; tenta(() => alvo.applyKnockback({ x: v.x * (o.kb ?? 0), z: v.z * (o.kb ?? 0) }, o.sobe ?? .25)); }
  if (tipo === 'fogo') tenta(() => alvo.setOnFire(5, true)); if (tipo === 'gelo') efeito(alvo, 'slowness', 50, 2);
  if (jogador(alvo)) { if (tipo === 'corte' || tipo === 'mordida' || o.membro) ferirMembro(alvo, o.membro ? 60 : o.leve ? 9 : 26, o.membro && sorte(.65)); } else if (o.membro && sorte(.5)) pedaco(alvo.dimension, acima(alvo.location, 1));
  return d;
}
export const ferirArea = (p, c, r, base, o = {}) => { const l = alvos(p, c, r, 24); for (const e of l) ferir(e, base, { por: p, de: c, ...o }); return l; };

/** Golpe que mataria: domínio condena, maldição se recusa a morrer de vez em quando. */
function segurarMorte(p, por) {
  const s = S(p), r = R(p), t = agora(); if (ganchos.condenar?.(p, por)) return true;
  if (s.mald && !demo(p) && (r.recusa ?? 0) < t) {
    r.recusa = t + 20 * 90; interno++; tenta(() => vida(p).setCurrentValue(Math.max(4, vida(p).effectiveMax * .22))); interno--; r.intocavel = t + 40;
    for (const m of ['bd', 'pe', 'pd']) if (sorte(.6)) cortar(p, m, true); titulo(p, '§4Maldições não morrem fácil', '§7Seu corpo se recusa a cair', [2, 30, 10]); part(p.dimension, 'sangue_nevoa', acima(p.location, 1), { n: 30, tam: 1 }); som(p.dimension, 'mob.wither.hurt', p.location, 1.4, .6); return true;
  }
  return false;
}

export function ligarCombate() {
  world.beforeEvents.entityHurt.subscribe(ev => {
    if (interno) return; const a = ev.hurtEntity, f = ev.damageSource, por = f.damagingEntity;
    try {
      if (ganchos.montaria?.(a, por, ev)) return;
      if (jogador(a)) {
        const s = S(a), r = R(a);
        if (r.condenado || r.intocavel > agora() || (s.cla === 'demo' && s.cfg.imortal && f.cause !== Causa.void) || (r.montaria && f.cause !== Causa.void)) { ev.cancel = true; if (por) { const m = s.tog.sangue ? 'sangue' : 'petala'; system.run(() => a.isValid && demo(a) && reacao(a, r.condenado ? 'condenado' : m)); } return; }
        if ((s.mald || s.cla === 'errante' || s.cla === 'demo') && f.cause === Causa.fall) { ev.damage *= .25; if (ev.damage < 1) ev.cancel = true; return; }
      }
      if (!por || !por.isValid) return;
      if (jogador(por)) {
        if (semBracos(por)) { ev.cancel = true; return; } const dono = donoDoMob(a); if (dono === por.id || (jogador(a) && !inimigo(por, a))) { ev.cancel = true; return; }
        const m = naMao(por)?.typeId ?? ''; const lam = /nyu:(katana|odachi|foice|lanca|adaga)|sword|axe/.test(m); let d = ev.damage * poder(por) * (S(por).cla === 'errante' ? 1.45 : 1); if (!m && S(por).cla) d += 2 + S(por).nivel * .12;
        const r = defender(a, d, lam ? 'corte' : 'impacto', por, m === 'nyu:adaga_furaveu', false);
        if (r.motivo) { ev.cancel = true; system.run(() => a.isValid && reacao(a, r.motivo)); return; }
        ev.damage = r.d; const letal = jogador(a) && !criativo(a) && vida(a).currentValue - r.d <= .5; if (letal && (R(a).dominado || (S(a).mald && (R(a).recusa ?? 0) < agora()))) { ev.cancel = true; system.run(() => a.isValid && segurarMorte(a, por)); return; }
        quemBateu.set(a.id, por.id); R(por).raiva += .8; system.run(() => { if (!a.isValid) return; sangrar(a, lam ? 'corte' : 'impacto', r.d, por); if (jogador(a) && lam) ferirMembro(a, 20); });
      } else if (jogador(a)) {
        const cl = classeDe(por); const r = defender(a, ev.damage, por.typeId === 'nyu:garganta' ? 'mordida' : 'impacto', por); if (r.motivo) { ev.cancel = true; system.run(() => a.isValid && reacao(a, r.motivo)); return; }
        ev.damage = r.d; if (!criativo(a) && vida(a).currentValue - r.d <= .5 && (R(a).dominado || (S(a).mald && (R(a).recusa ?? 0) < agora()))) { ev.cancel = true; system.run(() => a.isValid && segurarMorte(a, por)); return; }
        R(a).raiva += 1.5; if (cl) system.run(() => { if (!a.isValid) return; sangrar(a, 'corte', r.d, por); if (cl !== 'C') ferirMembro(a, { B: 14, A: 24, S: 34, Z: 42 }[cl]); });
      }
    } catch (e) { console.error('[Nyu] dano ' + e + e.stack); }
  });
  world.afterEvents.entityHurt.subscribe(({ hurtEntity: a }) => { if (a?.isValid && jogador(a)) { const t = R(a).adaptou; if (t) { R(a).adaptou = null; titulo(a, '§6♪ Adaptado', `§7Golpes de ${t} quase não doem mais`, [2, 24, 8]); som(a.dimension, 'block.bell.hit', a.location, 2, .5); part(a.dimension, 'anel', acima(a.location, .2), { cor: COR.bronze, tam: 4 }); } } });
  // combos: cada batida toca um golpe diferente
  world.afterEvents.playerSwingStart.subscribe(ev => {
    const p = ev.player; if (ev.swingSource !== EntitySwingSource.Attack || !p.isValid || semBracos(p) || !S(p).cla) return; const r = R(p), t = agora(); if (t - r.comboT < 5 || r.gestoAte > t + 6) return; if (t - r.comboT > 26) r.combo = 0; r.comboT = t; const n = r.combo++ % 4;
    const arma = /katana|odachi|foice|lanca|adaga|sword/.test(ev.heldItemStack?.typeId ?? ''), dim = p.dimension, v = p.getViewDirection(), l = soma(p.getHeadLocation(), vezes(v, 1.6));
    if (!arma && ev.heldItemStack && !ev.heldItemStack.typeId.startsWith('nyu:orbe')) return;
    gesto(p, (arma ? ['espada1', 'espada2', 'espada3', 'estocada'] : ['soco1', 'soco2', 'soco1', 'chute'])[n], { t: 9 }); som(dim, arma ? 'item.trident.throw' : 'random.bow', l, .5, arma ? 1.3 + n * .1 : .7);
    if (arma) { part(dim, 'corte_ar', l, { cor: CORARMA[ev.heldItemStack.typeId.slice(4)] ?? COR.branco, tam: 1 + n * .15 }); if (n === 2) { fx(dim, 'corte', p.location, { cor: CORARMA[ev.heldItemStack.typeId.slice(4)] ?? COR.branco, esc: 1.15, rot: p.getRotation().y }); for (const e of cone(p, 3.6, .2)) ferir(e, 2.5, { por: p, tipo: 'corte', leve: true, kb: .5 }); } }
    else if (n === 3) for (const e of cone(p, 3.2, .3)) { ferir(e, 3, { por: p, kb: 1.4, leve: true }); som(dim, 'mob.irongolem.hit', l, .7, 1); }
  });
  world.afterEvents.entityDie.subscribe(({ deadEntity: a, damageSource: f }) => {
    const id = tenta(() => a.id), tipo = tenta(() => a.typeId); if (!tipo) return; let por = f.damagingEntity ?? (quemBateu.has(id) ? world.getEntity(quemBateu.get(id)) : undefined); quemBateu.delete(id);
    if (por?.isValid && !jogador(por)) { const dono = donoDoMob(por); if (dono) por = world.getEntity(dono); }
    if (tipo === 'minecraft:player') { for (const g of ganchos.morreuJogador) tenta(() => g(a, por)); return; }
    const m = MALD[tipo.slice(4)]; if (tipo.startsWith('nyu:') && m) for (const g of ganchos.morreuMob) tenta(() => g(a, por, m));
    else if (por?.isValid && jogador(por)) ganharXp(por, 4);
  });
}
export const CORARMA = { katana_florada: COR.rosa, katana_eclipse: COR.ouro, katana_mare: COR.ciano, katana_brasa: COR.fogo, katana_geada: COR.gelo, katana_trovoada: [1, .95, .45], odachi_ossada: COR.osso, foice_lua: COR.lua, lanca_sino: COR.bronze, adaga_furaveu: COR.roxo };
