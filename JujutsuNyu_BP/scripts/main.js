// Jujutsu Nyu · criado por @0neajx
import { world, system, ItemStack, InputButton, ButtonState, EquipmentSlot } from '@minecraft/server';
import { tenta, part, som, fx, depois, repetir, agora, acima, soma, vezes, plano, dist, vida, jogador, criativo, titulo, diz, COR, jogadores, efeito, tituloAte, tremer, um, sorte, solo, entre } from './util.js';
import { S, R, demo, maldito, M, carregarMundo, salvarMundo, salvarJ, esquecer, garantirOrbe, vidaMax, maxEner, naMao, gastar, dar, ganharXp } from './estado.js';
import { CLAS } from './dados.js';
import { locomover, mostrarPara, gesto, membros } from './animacao.js';
import { baterCorpo, boneco, semBracos, limites, curarTudo } from './corpo.js';
import { ligarCombate, alvos } from './combate.js';
import { PODER, GRUPO, usar, liberado, bloqueado, meusPoderes } from './motor.js';
import './poderes.js';
import { nomeArma } from './armas.js';
import { DIM, REINO, baterDominios, dominioEm, mandarVoltar, saiu, faxina } from './dominios.js';
import { baterDemo, baterRapido, baterPraga, beberSangue, jogarOvo, plantarCoracao, conferirNyu, curarInfeccao, desmontar } from './demo.js';
import { baterMaldicoes } from './maldicoes.js';
import { baterEstruturas } from './estruturas.js';
import { painel, painelArma, pergaminho, abertos } from './paineis.js';

system.beforeEvents.startup.subscribe(ev => { for (const d of [DIM, REINO]) ev.dimensionRegistry.registerCustomDimension(d); });
ligarCombate();

// ================================================================= entrar, morrer, sair
world.afterEvents.worldLoad.subscribe(() => { carregarMundo(); tenta(() => world.setDynamicProperty('nyu:abriu', (world.getDynamicProperty('nyu:abriu') ?? 0) + 1)); depois(60, faxina); });
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => depois(initialSpawn ? 30 : 4, () => {
  if (!p.isValid) return; const s = S(p), r = R(p); r.voando = false; r.montaria = null; r.sangrando = false; tenta(() => p.camera.clear()); if (p.dimension.id === DIM && !dominioEm(p)) mandarVoltar(p); if (initialSpawn) { p.removeTag('nyu_condenado'); tenta(() => p.runCommand('fog @s remove nyu')); r.tv = { lado: false, pulo: false, desmonta: false }; if (p.dimension.id === REINO) tenta(() => p.runCommand('fog @s push nyu:nevoa_reino nyu')); mostrarPara(p); }
  limites(p); r.locoT = 0; membros(p); vidaMax(p); garantirOrbe(p); if (r.recado) { diz(p, r.recado); r.recado = null; }
  if (!s.cla && initialSpawn) { const c = p.getComponent('minecraft:inventory')?.container; let tem = false; if (c) for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === 'nyu:pergaminho') tem = true; if (!tem) dar(p, 'pergaminho'); titulo(p, '§d§lJUJUTSU NYU', '§7por @0neajx', [14, 60, 20]); depois(90, () => p.isValid && diz(p, 'Use o §ePergaminho dos Clãs§f para escolher quem você é.')); }
}));
world.afterEvents.playerLeave.subscribe(({ playerId }) => { saiu(playerId); esquecer(playerId); tituloAte.delete(playerId); abertos.delete(playerId); });
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { salvarJ(p); const id = R(p).montId; if (id) system.run(() => tenta(() => world.getEntity(id)?.remove())); });

// ================================================================= agachar 2x = painel · segurar agachado = energia
const ehOrbe = p => naMao(p)?.typeId?.startsWith('nyu:orbe_');
function agachou(p) { // sinal de botão e estado de agachar chegam em dobro: juntos contam uma vez
  const r = R(p), t = agora(); if (t - (r.ag ?? -99) <= 3) return; const antes = r.ag ?? -99; r.ag = t; if (t - antes > 14) return; r.ag = -99; r.carregando = false; r.agIni = t + 9999; if (ehOrbe(p)) painel(p); else if (nomeArma(naMao(p))) painelArma(p);
}
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => { if (button !== InputButton.Sneak) return; if (newButtonState === ButtonState.Pressed) agachou(p); });
function verAgachado() { for (const p of jogadores()) { const r = R(p), a = p.isSneaking; if (a && !r.agachado) { agachou(p); if (r.ag > 0) r.agIni = agora(); } r.agachado = a; if (!a) { r.agIni = agora() + 9999; if (r.carregando) { r.carregando = false; r.locoT = 0; } } else if (!r.carregando && agora() - r.agIni > 12 && ehOrbe(p) && S(p).cla && !bloqueado(p) && !r.voando) { r.carregando = true; som(p.dimension, 'beacon.activate', p.location, .6, 1.6); } } }
function carregar() { // a cada 5 ticks
  for (const p of jogadores()) { const s = S(p), r = R(p); if (!s.cla) continue; const mx = maxEner(s), cor = CLAS[s.cla].cor; if (r.carregando) { if (!ehOrbe(p)) { r.carregando = false; continue; } s.ener = Math.min(mx, s.ener + mx * .035); part(p.dimension, 'aura', p.location, { cor, n: 10, tam: .4 }); part(p.dimension, 'suga', acima(p.location, 1), { cor, raio: 3, n: 8 }); if (agora() % 20 < 5) { som(p.dimension, 'beacon.ambient', p.location, .8, 1.4); tremer(p.dimension, p.location, 3, .08, .3); part(p.dimension, 'entulho', p.location, { cor: COR.terra, n: 3 }); } } else s.ener = Math.min(mx, s.ener + (s.cla === 'errante' ? 1.1 : .3) + mx * .0015); }
}

// ================================================================= usar itens
const REC = new Map();
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: it }) => {
  if (!jogador(p) || !p.isValid) return; const id = it.typeId; if (!id.startsWith('nyu:')) return; const t = agora(); if (t - (REC.get(p.id) ?? -9) < 3) return; REC.set(p.id, t); const s = S(p), r = R(p);
  if (id === 'nyu:pergaminho') return pergaminho(p); if (abertos.has(p.id)) return; if (semBracos(p) && !id.endsWith('cadeira_rodas')) return diz(p, '§7Sem braços não dá para usar isso.');
  if (id.startsWith('nyu:orbe_')) { if (!s.cla) return; if (r.carregando) return; if (!s.sel || !PODER.has(s.sel) || (r.montaria && !GRUPO[r.montaria].includes(s.sel))) { s.sel = null; return painel(p); } return usar(p, s.sel); }
  const a = nomeArma(it); if (a) { if (!s.cla) return diz(p, '§7Escolha um clã antes. A lâmina não reconhece você.'); return usar(p, GRUPO['arma_' + a][s.arma[a] ?? 0], true); }
  const gasta = () => criativo(p) || gastar(p);
  switch (id) {
    case 'nyu:frasco_sangue': if (beberSangue(p)) gasta(); break;
    case 'nyu:brasa_ancestral': engolir(p, gasta); break;
    case 'nyu:ovo_larva': jogarOvo(p); gasta(); break;
    case 'nyu:coracao_vivo': if (plantarCoracao(p)) gasta(); break;
    case 'nyu:cadeira_rodas': { const l = solo(p.dimension, soma(p.location, vezes(plano(p.getViewDirection()), 1.4))); const e = tenta(() => p.dimension.spawnEntity('nyu:cadeira', l, { initialRotation: p.getRotation().y })); if (!e) break; gasta(); diz(p, 'Toque na cadeira para sentar. §7Bata nela para guardar.'); depois(4, () => { if (e.isValid && p.isValid && (s.corpo.pd[1] >= 2 || s.corpo.pe[1] >= 2)) tenta(() => e.getComponent('minecraft:rideable').addRider(p)); }); break; }
    case 'nyu:petala_eterna': for (const q of p.dimension.getPlayers({ location: p.location, maxDistance: 8 })) { efeito(q, 'regeneration', 200, 2); for (const m in S(q).corpo) if (S(q).corpo[m][1] === 2) S(q).corpo[m][2] = 1; part(q.dimension, 'petala_orbita', q.location, { n: 20 }); curarInfeccao(q); } gasta(); break;
  }
});
world.afterEvents.itemCompleteUse.subscribe(({ source: p, itemStack: it }) => { const s = S(p), mx = maxEner(s); switch (it.typeId) {
  case 'nyu:onigiri_energia': s.ener = Math.min(mx, s.ener + mx * .5); part(p.dimension, 'suga', acima(p.location, 1), { cor: COR.ciano, raio: 2, n: 14 }); break;
  case 'nyu:mochi_sakura': efeito(p, 'regeneration', 120, 1); curarInfeccao(p); break; case 'nyu:lamen_vermelho': efeito(p, 'strength', 900); efeito(p, 'fire_resistance', 900); break;
  case 'nyu:cha_petala': efeito(p, 'speed', 900); s.ener = Math.min(mx, s.ener + mx * .25); break; case 'nyu:espetinho': efeito(p, 'resistance', 600); efeito(p, 'absorption', 900, 1); break; } });
/** Brasa Ancestral: soma força; quanto mais, maior a (pequena) chance do Rei Oco assumir o corpo. */
function engolir(p, gasta) {
  const s = S(p); if (!s.cla) return diz(p, '§7Escolha um clã antes.'); if (s.brasas >= 20) return diz(p, '§7Você já carrega as vinte.'); gasta(); s.brasas++; const c = [1, .35, .1]; gesto(p, 'beber', { t: 22 }); som(p.dimension, 'random.drink', p.location, 1, .5); depois(18, () => { if (!p.isValid) return; vidaMax(p); part(p.dimension, 'chama', acima(p.location, 1), { cor: c, n: 40, tam: .5 }); fx(p.dimension, 'onda', acima(p.location, .2), { cor: c, esc: 2 + s.brasas * .12 }); som(p.dimension, 'mob.wither.shoot', p.location, .8, .5); titulo(p, `§6Brasa Ancestral ${s.brasas}/20`, s.brasas % 5 === 0 ? `§eNova técnica: ${PODER.get(GRUPO.brasa[s.brasas / 5 - 1]).n}` : '§7Você fica mais forte', [3, 44, 12]); salvarJ(p); if (!demo(p) && sorte(.03 + s.brasas * .004)) possuir(p); });
}
function possuir(p) { titulo(p, '§4Rei Oco', '§cEu dirijo agora.', [4, 60, 20]); som(p.dimension, 'mob.wither.spawn', p.location, 1, 1.2); const r = R(p); gesto(p, 'grito', { t: 34 }); efeito(p, 'nausea', 60); repetir(9, 16, () => { if (!p.isValid || vida(p)?.currentValue <= 0) return false; const a = um(tenta(() => p.dimension.getEntities({ location: p.location, maxDistance: 14, excludeTypes: ['minecraft:item'], excludeFamilies: ['inanimate', 'nyu_fx', 'nyu_cenario'] }), []).filter(e => e.id !== p.id && vida(e))); if (a) tenta(() => p.teleport(p.location, { facingLocation: acima(a.location, 1) })); part(p.dimension, 'aura', p.location, { cor: [1, .2, .05], n: 14, tam: .5 }); usar(p, 'brasa.corteoco', true); }, () => p.isValid && diz(p, '§7Você retomou o controle.')); r.preso = Math.max(r.preso, 0); }
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => { if (jogador(p) && e?.isValid && e.typeId === 'nyu:cadeira') { e.remove(); if (!criativo(p)) dar(p, 'cadeira_rodas'); } });
world.afterEvents.playerSwingStart.subscribe(({ player: p }) => { const r = R(p); if (r.montaria && !abertos.has(p.id)) usar(p, GRUPO[r.montaria][0]); });

// ================================================================= barra na tela
const seco = t => t.replace(/§./g, '');
function barra() { // a cada 4 ticks
  const t = agora(); for (const p of jogadores()) {
    const s = S(p), r = R(p); if (!s.cla) continue; const b = boneco(p); if (s.cfg.corpoHud === 1 && (tituloAte.get(p.id) ?? 0) < t && (r.hudB !== b || t - (r.hudT ?? 0) > 100)) { r.hudB = b; r.hudT = t; tenta(() => p.onScreenDisplay.setTitle('nyu:' + b, { fadeInDuration: 0, stayDuration: 120, fadeOutDuration: 0 })); } else if ((tituloAte.get(p.id) ?? 0) >= t) r.hudB = null;
    if ((r.barraAte ?? 0) > t) continue; const boneq = s.cfg.corpoHud === 1 ? '' : b + ' '; const orbe = ehOrbe(p), a = nomeArma(naMao(p)), k = orbe || r.montaria ? s.sel : a ? GRUPO['arma_' + a][s.arma[a] ?? 0] : null, d = k && PODER.get(k); const mx = maxEner(s), n = Math.round(s.ener / mx * 12), c = CLAS[s.cla].c; let x = boneq;
    if (orbe || a || r.montaria) { x += demo(p) ? '§d∞ ' : `${c}${'|'.repeat(n)}§8${'|'.repeat(12 - n)} `; if (d) { const f = (r.cd[k] ?? 0) - t; x += f > 0 ? `§7${seco(d.n)} §c${(f / 20).toFixed(1)}s` : `§f${seco(d.n)}`; } else x += '§8agache 2x'; } else if (s.cfg.corpoHud === 1) continue; p.onScreenDisplay.setActionBar(x);
  }
}

// ================================================================= laços do mod
const laco = (cada, fn, fase = 0) => { let n = 0; system.runTimeout(() => system.runInterval(() => tenta(() => fn(n++)), cada), 1 + fase); };
laco(1, () => { baterDominios(); baterRapido(); verAgachado(); });
laco(3, locomover, 1); laco(4, barra, 2); laco(5, n => { baterDemo(n); carregar(); }, 3); laco(10, () => { baterCorpo(); baterMaldicoes(); }, 4);
laco(20, n => { for (const p of jogadores()) tenta(() => { conferirNyu(p); garantirOrbe(p); if (n % 10 === 0) vidaMax(p); if (n % 30 === 0) salvarJ(p); }); baterPraga(n); }, 7); laco(100, baterEstruturas, 11); laco(1200, salvarMundo, 13);

// comandos de quem administra o mundo: /scriptevent nyu:soltar_rei
system.afterEvents.scriptEventReceive.subscribe(ev => { if (ev.id === 'nyu:soltar_rei') { M.rei = null; delete M.donos.demo; salvarMundo(); world.sendMessage('§d✿ §fO trono está vazio.'); } }, { namespaces: ['nyu'] });
