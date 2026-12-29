// Jujutsu Nyu · corpo: cortes, sangramento, faixa, regeneração lenta e o bonequinho na tela
import { world, EquipmentSlot } from '@minecraft/server';
import { tenta, part, som, depois, repetir, agora, efeito, vida, acima, soma, norm, entre, sorte, um, jogadores, diz, criativo, tremer } from './util.js';
import { S, R, maldito, demo, naMao, gastar } from './estado.js';
import { membros, brotar, gesto, travas } from './animacao.js';
import { MEMBROS } from './dados.js';
import { golpeSeco } from './combate.js';

export const cortado = (p, m) => S(p).corpo[m][1] >= 2;
export const semBracos = p => cortado(p, 'bd') && cortado(p, 'be');
export const semPernas = p => cortado(p, 'pd') && cortado(p, 'pe');
const posDe = (p, m) => { const a = p.getRotation().y * Math.PI / 180, d = m[1] === 'd' ? -1 : 1, x = m[0] === 'b' ? .38 : .14, y = m[0] === 'b' ? 1.25 : .55; return { x: p.location.x + Math.cos(a) * x * d, y: p.location.y + y, z: p.location.z + Math.sin(a) * x * d }; };

/** Voa um pedaço cenográfico + jorro de sangue (serve para mobs também). */
export function pedaco(dim, pos, forca = .35) {
  part(dim, 'sangue', pos, { n: 34, vel: 7, dir: { x: 0, y: .8, z: 0 } }); part(dim, 'sangue_nevoa', pos, { n: 9 }); som(dim, 'mob.slime.squish', pos, 1.4, .6); som(dim, 'item.trident.hit', pos, .9, .7);
  const e = tenta(() => dim.spawnEntity('nyu:membro', pos)); if (!e) return;
  tenta(() => { e.setRotation({ x: 0, y: entre(-180, 180) }); e.applyImpulse({ x: entre(-forca, forca), y: .38, z: entre(-forca, forca) }); });
  repetir(12, 8, () => { if (!e.isValid) return false; part(dim, 'sangue_pinga', acima(e.location, .15), { n: 2 }); }); depois(400, () => { if (e.isValid) e.remove(); });
}
export function cortar(p, m, calado) {
  const c = S(p).corpo[m]; if (c[1] >= 2 || (demo(p) && !S(p).cfg.cortavel)) return false;
  c[0] = 0; c[1] = 2; c[2] = 0; c[3] = 0; R(p).ultCorte = agora();
  pedaco(p.dimension, posDe(p, m)); membros(p); gesto(p, 'cortado', { t: 12 }); tremer(p.dimension, p.location, 8, .5, .3); limites(p);
  if (!calado) diz(p, `§cSeu ${MEMBROS[m]} foi cortado! §7${maldito(p) ? 'Vai regenerar devagar.' : 'Segure uma §fFaixa§7 para não sangrar até morrer.'}`.replace('Seu perna', 'Sua perna').replace('foi cortado! §7', m[0] === 'p' ? 'foi cortada! §7' : 'foi cortado! §7'));
  return true;
}
/** Um golpe cortante acerta um membro; quando a vida dele zera, cai. */
export function ferirMembro(p, forca, certeiro) {
  const c = S(p).corpo, livres = Object.keys(c).filter(m => c[m][1] < 2); if (!livres.length) return;
  const m = um(livres), k = c[m]; k[0] = Math.max(0, k[0] - forca); if (k[0] < 60 && k[1] === 0) k[1] = 1;
  if ((k[0] <= 0 || certeiro) && agora() - (R(p).ultCorte ?? -999) > 70) return cortar(p, m);
  k[0] = Math.max(4, k[0]);
}
export function curarTudo(p) {
  const c = S(p).corpo; for (const m in c) { if (c[m][1] >= 2) brotar(p, m); c[m] = [100, 0, 0, 0]; } limites(p); part(p.dimension, 'regenera', acima(p.location, 1), { n: 30, raio: 1 });
}
export function limites(p) {
  const s = S(p), r = R(p), pernas = cortado(p, 'pd') + cortado(p, 'pe'), nada = semPernas(p) && semBracos(p), preso = r.preso > agora() || r.conj > agora();
  const montado = tenta(() => p.getComponent('minecraft:riding')?.entityRidingOn);
  travas(p, { lado: preso || (nada && !montado), pulo: preso || pernas === 2 || (pernas === 1 && !maldito(p)), desmonta: !!r.montaria });
  if (pernas && !montado) efeito(p, 'slowness', 25, pernas === 2 ? 3 : 0);
  if (cortado(p, 'bd') && !semBracos(p)) efeito(p, 'mining_fatigue', 25, 1); if (semBracos(p)) { efeito(p, 'mining_fatigue', 25, 9); efeito(p, 'weakness', 25, 9); }
}
let volta = 0;
export function baterCorpo() { // a cada 10 ticks
  volta++;
  for (const p of jogadores()) tenta(() => {
    const s = S(p), r = R(p), c = s.corpo, mal = maldito(p); let sangra = 0, aberto = null;
    for (const m in c) {
      const k = c[m];
      if (k[1] <= 1) { if (k[0] < 100) k[0] = Math.min(100, k[0] + (mal ? 1.2 : .35)); k[1] = k[0] < 60 ? 1 : 0; continue; }
      k[3]++;
      if (k[1] === 2) {
        if (!k[2]) { if (!mal) { sangra++; aberto = m; } else if (k[3] < 12) sangra++; part(p.dimension, 'sangue_pinga', posDe(p, m), { n: mal ? 2 : 4 }); }
        if (mal && k[3] > (demo(p) ? 6 : Math.max(8, 20 - s.nivel / 4)) && !r.condenado) { k[1] = 3; k[0] = 1; som(p.dimension, 'mob.slime.squish', p.location, .8, .5); }
      } else { // regenerando, devagar
        k[0] += demo(p) ? 6 : 1.1 + s.nivel * .03 + s.sangue * .15; if (volta % 2 === 0) part(p.dimension, 'regenera', posDe(p, m), { n: 5, raio: .25 });
        if (volta % 6 === 0) { part(p.dimension, 'sangue_pinga', posDe(p, m)); som(p.dimension, 'mob.slime.squish', p.location, .35, entre(.6, .9)); }
        if (k[0] >= 100) { c[m] = [100, 0, 0, 0]; brotar(p, m); som(p.dimension, 'mob.slime.big', p.location, 1, .7); part(p.dimension, 'sangue', posDe(p, m), { n: 14 }); diz(p, `§aSeu ${MEMBROS[m]} voltou.`.replace('Seu perna', 'Sua perna')); }
      }
    }
    r.sangrando = sangra > 0 && !mal;
    if (sangra && !mal && volta % 4 === 0 && !criativo(p)) { golpeSeco(p, sangra); if (volta % 24 === 0) som(p.dimension, 'mob.warden.heartbeat', p.location, 1, 1.3); }
    // faixa: é só segurar
    const mao = naMao(p)?.typeId === 'nyu:faixa', off = !mao && tenta(() => p.getComponent('minecraft:equippable').getEquipment(EquipmentSlot.Offhand))?.typeId === 'nyu:faixa', alvo = aberto ?? Object.keys(c).find(m => c[m][1] === 1);
    if ((mao || off) && alvo) {
      r.faixa = (r.faixa ?? 0) + 1; if (r.faixa === 1) { gesto(p, 'enfaixar', { t: 30 }); som(p.dimension, 'armor.equip_leather', p.location, 1, 1.2); }
      if (r.faixa >= 4) {
        r.faixa = 0; if (c[alvo][1] === 2) c[alvo][2] = 1; else { c[alvo][0] = 100; c[alvo][1] = 0; }
        if (mao) gastar(p); else { const eq = p.getComponent('minecraft:equippable'), it = eq.getEquipment(EquipmentSlot.Offhand); if (it.amount > 1) { it.amount--; eq.setEquipment(EquipmentSlot.Offhand, it); } else eq.setEquipment(EquipmentSlot.Offhand); }
        som(p.dimension, 'armor.equip_leather', p.location, 1, .8); diz(p, `§fFaixa no ${MEMBROS[alvo]}. §7Parou de sangrar.`.replace('no perna', 'na perna'));
      }
    } else r.faixa = 0;
    limites(p);
  });
}
/** Letra da fonte própria: E0–E2 têm 256 bonecos cada (4 membros x 4 estados) para 3 níveis de vida. */
export function boneco(p) {
  const c = S(p).corpo, h = vida(p), f = h ? h.currentValue / Math.max(1, h.effectiveMax) : 1; let i = 0; ['bd', 'be', 'pd', 'pe'].forEach((m, k) => { i |= c[m][1] << (2 * k); });
  return String.fromCharCode(0xF000 + (f > .6 ? 0 : f > .25 ? 1 : 2) * 256 + i);
}
// com ferida aberta, barriga cheia não segura: só a faixa (ou uma cura de verdade) resolve
world.beforeEvents.entityHeal.subscribe(ev => { const p = ev.healedEntity; if (p?.typeId === 'minecraft:player' && R(p).sangrando && /Regeneration|SelfHeal/.test(ev.healSource.cause)) ev.cancel = true; });
