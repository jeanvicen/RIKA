// Jujutsu Nyu · corpo em movimento: corrida, voo, quatro patas, rastejo, combos e membros que somem
import { InputPermissionCategory as IP } from '@minecraft/server';
import { tenta, depois, agora, distXZ, jogadores } from './util.js';
import { S, R, naMao, demo } from './estado.js';
import { MEMBRO_ANIM } from './dados.js';

const CICLO = new Set(['correr', 'correr_arma', 'andar', 'peso', 'voar', 'rastejar', 'mancar', 'caido', 'fera', 'fera_parada', 'carregar']);
export function gesto(p, nome, o = {}) { // animação de uma vez só (golpes, conjuração)
  tenta(() => p.playAnimation('animation.nyu.j.' + nome, { controller: 'nyu_gesto', blendOutTime: .15, ...o })); R(p).gestoAte = agora() + (o.t ?? 14);
}
export function membros(p, para) { // repõe os membros amputados; controlador alternado para ficar por cima da locomoção
  const c = S(p).corpo, r = R(p); if (!para) r.mv = (r.mv ?? 0) ^ 1;
  for (const m in MEMBRO_ANIM) {
    const some = c[m][1] === 2 || c[m][1] === 3, ops = para ? { players: para } : {};
    if (!some && !r.sumiu?.[m]) continue;
    tenta(() => p.playAnimation('animation.nyu.j.' + (some ? 'sem_' + MEMBRO_ANIM[m] : 'nada'), { controller: `nyu_${m}_${r.mv ?? 0}`, ...ops }));
    if (!para) { tenta(() => p.playAnimation('animation.nyu.j.nada', { controller: `nyu_${m}_${(r.mv ?? 0) ^ 1}` })); (r.sumiu ??= {})[m] = some; }
  }
}
export function brotar(p, m) { const r = R(p); (r.sumiu ??= {})[m] = false; for (const k of [0, 1]) tenta(() => p.playAnimation('animation.nyu.j.' + (k === (r.mv ?? 0) ? 'brota_' + MEMBRO_ANIM[m] : 'nada'), { controller: `nyu_${m}_${k}` })); }
export function esconder(p, sim) { tenta(() => p.playAnimation('animation.nyu.j.' + (sim ? 'sumir' : 'nada'), { controller: 'nyu_some' })); R(p).escondido = sim; }

function desejado(p) {
  const s = S(p), r = R(p), c = s.corpo, fora = m => c[m][1] >= 2;
  if (r.escondido) return null;
  const pernas = fora('pd') + fora('pe'), bracos = fora('bd') + fora('be'), montado = tenta(() => p.getComponent('minecraft:riding')?.entityRidingOn);
  if (montado || p.isSleeping || p.isGliding) return null;
  const v = r.andou ?? 0;
  if (r.voando) return 'voar';
  if (pernas === 2) return bracos === 2 || v < .02 ? 'caido' : 'rastejar';
  if (r.carregando) return 'carregar';
  if (pernas === 1) return v > .03 ? 'mancar' : null;
  if (p.isSwimming || p.isInWater || p.isSneaking) return null;
  if (demo(p) && s.fase === 4) return v > .05 ? 'fera' : 'fera_parada';
  if (r.gestoAte > agora() && !p.isSprinting) return null;
  if (v < .04 || !p.isOnGround && v < .2) return null;
  if (s.tog.terremoto && !p.isSprinting) return 'peso';
  if (p.isSprinting) return /katana|odachi|foice|lanca|adaga/.test(naMao(p)?.typeId ?? '') ? 'correr_arma' : 'correr';
  return 'andar';
}
export function locomover() { // a cada 3 ticks
  for (const p of jogadores()) {
    const r = R(p), l = p.location; r.andou = r.pos ? distXZ(l, r.pos) / 3 : 0; r.pos = { ...l }; if (r.andou > 6) r.andou = 0;
    const q = desejado(p) ?? 'nada';
    if (q === r.loco && !(CICLO.has(q) && agora() - (r.locoT ?? 0) > 260)) continue;
    r.loco = q; r.locoT = agora();
    tenta(() => p.playAnimation('animation.nyu.j.' + q, { controller: 'nyu_loco', blendOutTime: .2 })); depois(2, () => membros(p));
  }
}
export function mostrarPara(novato) { // quem acabou de entrar não viu as animações em andamento
  for (const p of jogadores()) { if (p.id === novato.id) continue; R(p).locoT = 0; membros(p, [novato]); if (R(p).escondido) tenta(() => p.playAnimation('animation.nyu.j.sumir', { controller: 'nyu_some', players: [novato] })); }
}
/** Trava/destrava controles sem repetir comando à toa. */
export function travas(p, t) {
  const r = R(p); r.tv ??= {};
  for (const [k, c] of [['lado', IP.LateralMovement], ['pulo', IP.Jump], ['desmonta', IP.Dismount]]) {
    const livre = !t[k]; if ((r.tv[k] ?? true) === livre) continue; r.tv[k] = livre; tenta(() => p.inputPermissions.setPermissionCategory(c, livre));
  }
}
