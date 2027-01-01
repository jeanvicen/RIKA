// SUKUNA NJ: 20 Dedos. Criado por @0neajx.
import { world, system, ItemStack } from '@minecraft/server';
import { ActionFormData, MessageFormData } from '@minecraft/server-ui';
import { NS, MAX, PODERES, IDS, INSTA } from './config.js';
import { dedos, vivo, vida, naForma, ajuste, troca, ganchos, avisa, avisando, filma, filmando, corta, criaturas, area, incendeia, titulo, P, lamina, sobe, dano } from './base.js';
import { setDedos, veste, ehPoder } from './dedos.js';
import { st, pose, usa, solta, carregando, cheia, ACAO, VAR, golpe, corteSolto } from './poderes.js';
import * as dominio from './dominio.js';
import { abreRoda } from './roda.js';
import { setup, possessed, clock } from './controle.js';
import { gatilho } from './soco.js';
import { grava, sentenca } from './sentenca.js';
import './forma.js';
import './andar.js';
import './defesa.js';
import './entrada.js';

ganchos.acertou = (p, e, poder, n) => { grava(p, e, poder); ganchos.eco(p, e, poder, n); };
sentenca.fere = (e, n, p) => dano(p, e, n, 'sentenca');
sentenca.perto = (p, l, r) => criaturas(p.dimension, { location: l, maxDistance: r }, p);
gatilho.solta = corteSolto;
const rei = setup({
  st, pose, VAR: () => VAR, filma: (p) => filma(p, 'despertar', true), filmando, corta, criaturas, area, incendeia, fecha: dominio.fecha, golpe,
  ...Object.fromEntries(IDS.map((k) => [k, ACAO[k]])),
});

// ------------------------------------------------------------------ usar e soltar
const poderDe = (it) => (ehPoder(it?.typeId ?? '') ? it.typeId.slice(NS.length + 7) : undefined);
world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => { const k = poderDe(itemStack); if (k && p.typeId === 'minecraft:player' && !possessed(p)) usa(p, k); });
world.afterEvents.itemReleaseUse.subscribe(({ source: p }) => { if (st(p).carga) solta(p); });
// ------------------------------------------------------------------ a cada tick: carga, energia e painel
system.runInterval(() => {
  const t = system.currentTick;
  for (const p of world.getAllPlayers()) {
    try {
      const f = dedos(p);
      if (!f) continue;
      const s = st(p), mao = p.getComponent('minecraft:inventory').container.getItem(p.selectedSlotIndex)?.typeId ?? '';
      if (s.carga && (!vivo(p) || mao !== `${NS}:poder_${s.carga.id}`)) { s.carga = null; pose(p, 'fim'); }  // trocou de item no meio
      carregando(p);
      if (t % 10 === 0) s.energia = Math.min(cheia(p), s.energia + 3 + f * 0.4);
      if (t % 4 || s.carga || avisando(p)) continue;
      if (possessed(p)) p.onScreenDisplay.setActionBar(`§4§lSUKUNA NO CONTROLE §r§f${clock(p)}`);
      else if (mao.startsWith(`${NS}:`)) {
        const k = poderDe({ typeId: mao }), e = f >= MAX ? '§c§l∞' : `§c${Math.round(s.energia)}§8/${cheia(p)}`, q = k ? Math.max(s.queima, s.espera[k] ?? 0) - t : 0;
        p.onScreenDisplay.setActionBar(`${k ? `§${PODERES[k].cor}§l${PODERES[k].nome}§r ${q > 0 ? `§7${(q / 20).toFixed(1)} s` : '§apronto'}   ` : ''}§4Dedos §f${f}/${MAX}   §4Energia ${e}§r${s.trono ? `   §4Trono §f${Math.max(0, Math.ceil((s.trono.fim - t) / 20))} s` : ''}`);
      }
      if (naForma(p) && t % 8 === 0) P(p.dimension, 'furia', sobe(p.location, 0.1));
    } catch (e) { console.warn(`[Sukuna NJ] ${e}`); }
  }
}, 1);

// ------------------------------------------------------------------ menu, guia e comandos
const GUIA = [
  `§4§lSUKUNA NJ§r §7por §d${INSTA}`, '',
  '§fComece:§7 coma o §4Dedo do Sukuna§7. Cada um dá 2 corações, 15% de dano e libera poderes. O máximo é 20.',
  '§fRoda:§7 agache 2 vezes rápido e escolha o poder que fica na mão.', '',
  ...IDS.map((k) => `§4${PODERES[k].dedos}§8 dedos §${PODERES[k].cor}${PODERES[k].nome}§7: ${PODERES[k].desc}`), '',
  '§fAgachado:§7 Desmantelar vira rede, Fatiar gira, Soco do Eclipse vira rajada e Chute do Abismo vira pisão.',
  '§6Sentença:§7 acerte o mesmo alvo com 3 poderes diferentes em 10 segundos. O selo fecha, explode e prende.',
  '§6Fornalha:§7 use a Flecha Infernal com o trono aberto e o domínio inteiro explode.',
  '§fMão vazia:§7 cinco golpes em sequência. De 3 a 5 socos no mesmo alvo, um corte sai sozinho.',
  '§fQuatro braços:§7 com 20 dedos, use a Forma Verdadeira. A lança faz 3 golpes; agachado, uma tempestade de cortes.',
  '§4O Rei no controle:§7 com até 25% de vida ele pode acordar. Cura seu corpo e luta sozinho por 50 segundos.',
  '§fDefesa:§7 a vida volta 2% por vez, 5% de chance de desviar, 5% de o golpe virar cura. Fogo não machuca.',
].join('\n');
const sim = (v) => (v ? '§2LIGADO' : '§8DESLIGADO');
async function guia(p) { const r = await new MessageFormData().title('§4§lGuia do Sukuna').body(GUIA).button1('§4Abrir a roda').button2('Fechar').show(p); if (r.selection === 0 && p.isValid()) abreRoda(p); }
async function menu(p) {
  const pessoal = [['sem_camera', 'Câmera de cinema (só sua)'], ['sem_tremor', 'Tremor da tela (só seu)'], ['sem_roupa', 'Uniforme do Yuji']], mundo = [['terreno', 'Destruir o terreno'], ['itens', 'Blocos viram itens'], ['leve', 'Modo leve (celular fraco)']];
  const f = new ActionFormData().title(`§4§lSUKUNA §r§8por ${INSTA}`).body(`§7Dedos: §4${dedos(p)}§7/${MAX}\n§7Instagram: §d${INSTA}`).button('§4§lRoda dos poderes').button('§4§lGuia completo');
  for (const [k, n] of pessoal) f.button(`${n}\n${sim(!p.getDynamicProperty(k))}`);
  for (const [k, n] of mundo) f.button(`${n}\n${sim(ajuste(k))}`);
  const r = await f.show(p), i = r.selection;
  if (i === undefined || !p.isValid()) return;
  if (i === 0) return abreRoda(p);
  if (i === 1) return guia(p);
  if (i < 5) { const k = pessoal[i - 2][0]; p.setDynamicProperty(k, p.getDynamicProperty(k) ? undefined : true); veste(p); } else troca(mundo[i - 5][0]);
  menu(p);
}
const CMD = {
  menu, guia, roda: abreRoda,
  kit: (p) => { p.getComponent('minecraft:inventory').container.addItem(new ItemStack(`${NS}:dedo`, 20)); p.sendMessage('§4Sukuna: §720 dedos na mochila. Segure para comer.'); },
  dedos: (p, m) => setDedos(p, Number.isFinite(parseInt(m)) ? parseInt(m) : MAX),
  reset: (p) => { if (possessed(p)) rei.toggle(p); dominio.fecha(p, false); setDedos(p, 0); p.sendMessage('§4Sukuna: §7você voltou a ser uma pessoa comum.'); },
  controle: (p) => rei.toggle(p),
  roupa: (p) => { const sem = !p.getDynamicProperty('sem_roupa'); p.setDynamicProperty('sem_roupa', sem || undefined); veste(p); p.sendMessage(`§4Sukuna: §runiforme do Yuji ${sem ? '§7guardado' : '§avestido'}`); },
  terreno: (p) => p.sendMessage(`§4Sukuna: §r${troca('terreno') ? '§aos poderes destroem o terreno' : '§7o terreno fica protegido'}`),
  itens: (p) => p.sendMessage(`§4Sukuna: §r${troca('itens') ? '§ablocos quebrados viram itens' : '§7blocos quebrados somem'}`),
  leve: (p) => p.sendMessage(`§4Sukuna: §rmodo leve ${troca('leve') ? '§aligado' : '§7desligado'}`),
};
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceEntity: p }) => {
  if (!id.startsWith(`${NS}:`) || p?.typeId !== 'minecraft:player') return;
  Promise.resolve(CMD[id.slice(NS.length + 1)]?.(p, message)).catch((e) => console.warn(`[Sukuna NJ] ${e}`));
});
world.afterEvents.entityDie.subscribe(({ deadEntity: p }) => { try { if (p.typeId === 'minecraft:player') { st(p).carga = null; corta(p); dominio.fecha(p, false); p.setDynamicProperty('forma', undefined); } } catch { } });
world.afterEvents.playerSpawn.subscribe(({ player: p }) => { try { if (dedos(p)) setDedos(p, dedos(p), false); } catch { } });
