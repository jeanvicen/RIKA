// Os dez poderes. Tocar usa na hora; os de segurar têm quatro níveis de carga.
import { world, system } from '@minecraft/server';
import { NS, MAX, PODERES, CARGA, DANO, CRATERA } from './config.js';
import { P, lamina, liga, som, soma, sobe, sorte, volta, eixos, ponto, longe, vivo, vida, dedos, naForma, ajuste, depois, seVivo, avisa, titulo, treme, efeito, comando, criaturas, dano, area, mira, destino, empurra, quebra, incendeia, solido, voa, FX, filma, filmando, corta, plano, ganchos } from './base.js';
import { ocupa } from './andar.js';
import { DURACAO } from './duracoes.js';
import { cratera } from './cratera.js';
import { variacoes } from './variacoes.js';
import { sentenca } from './sentenca.js';
import * as dominio from './dominio.js';

const EST = new Map();
export const st = (p) => { let s = EST.get(p.id); if (!s) EST.set(p.id, s = { energia: 100, carga: null, espera: {}, queima: 0, trono: null, seq: 0, seqT: -999 }); return s; };
world.afterEvents.playerLeave.subscribe(({ playerId }) => EST.delete(playerId));
export const cheia = (p) => 100 + 15 * dedos(p);
export function pose(p, id, blend = 0.18) {
  const d = DURACAO[id] ?? 0;
  if (id !== 'fim') ocupa(p, d ? Math.min(140, Math.ceil(d * 20)) : 8);
  try { p.playAnimation(`animation.${NS}.${id}`, { controller: `${NS}_golpe`, blendOutTime: blend }); } catch { }
}
const recusa = (p, t) => { avisa(p, `§c${t}`, 30); som(p.dimension, 'random.fizz', p.location, 0.4, 1.6); return false; };
const SEGURA = { desmantelar: 'segura_desmantelar', teia: 'segura_teia', flecha: 'segura_flecha', trovao: 'segura_trovao', trono: 'mudra', corte: 'mudra' };

export function podeUsar(p, id) {
  const d = PODERES[id], s = st(p), t = system.currentTick, f = dedos(p);
  if (!f) return recusa(p, 'Coma um dedo do Sukuna primeiro.');
  if (f < d.dedos) return recusa(p, `${d.nome} precisa de ${d.dedos} dedos. Você tem ${f}.`);
  if (s.queima > t && id !== 'sangue') return recusa(p, `Seu poder queimou. Volta em ${Math.ceil((s.queima - t) / 20)} s.`);
  if ((s.espera[id] ?? 0) > t) return recusa(p, `${d.nome}: ${((s.espera[id] - t) / 20).toFixed(1)} s`);
  if (f < MAX && s.energia < d.custo) return recusa(p, 'Falta energia.');
  return true;
}
function paga(p, id) {
  const d = PODERES[id], s = st(p), f = dedos(p);
  if (f < MAX) s.energia = Math.max(0, s.energia - d.custo);
  s.espera[id] = system.currentTick + Math.round(d.espera * 20 * (1 - 0.02 * f));
}
export function usa(p, id) {
  const s = st(p);
  if (s.carga || filmando(p) || !podeUsar(p, id)) return;
  if (PODERES[id].segura) { s.carga = { id, t0: system.currentTick, n: 0 }; pose(p, SEGURA[id]); som(p.dimension, id === 'flecha' ? 'flecha_carga' : 'carga', p.location, 1, 0.9); return; }
  if (p.isSneaking && VAR[id]) { paga(p, id); return VAR[id](p); }
  if (ACAO[id](p) !== false) paga(p, id);
}
export const nivel = (t) => CARGA.filter((c) => t >= c).length - 1;
export function solta(p) {
  const s = st(p), c = s.carga;
  if (!c) return;
  s.carga = null;
  if (!vivo(p)) return;
  const i = nivel(system.currentTick - c.t0);
  paga(p, c.id);
  if (c.id === 'desmantelar' && p.isSneaking) return VAR.rede(p, i);
  ACAO[c.id](p, i);
}
// enquanto segura: a energia junta, o nível sobe e cada poder mostra o seu jeito
const CANTO = ['§f§lSILÊNCIO', '§d§lRUPTURA', '§5§lFIM'];
export function carregando(p) {
  const s = st(p), c = s.carga;
  if (!c) return;
  const t = system.currentTick - c.t0, i = nivel(t), dim = p.dimension, h = p.getHeadLocation(), v = p.getViewDirection(), d = PODERES[c.id];
  if (t > 600) { s.carga = null; pose(p, 'fim'); return; }
  if (i > c.n) {
    c.n = i;
    som(dim, 'nivel', p.location, 1, 0.8 + i * 0.2); treme(dim, p.location, 0.06 + i * 0.06, 0.25, 10);
    P(dim, 'onda', sobe(p.location, 0.1), { radius: 1.5 + i });
    if (c.id === 'corte') titulo(p, CANTO[i - 1], '', 12);
  }
  avisa(p, `§${d.cor}§l${d.nome} §r${'§c▮'.repeat(i + 1)}${'§8▮'.repeat(3 - i)}${i === 3 ? ' §6§lMÁXIMO' : ''}`, 4);
  if (t % 3) return;
  const mao = soma(sobe(h, -0.35), v, 0.9);
  if (c.id === 'flecha') { P(dim, 'chama', mao, { size: 0.35 + i * 0.14, power: 1.2 }); for (let k = 0; k < 2; k++) P(dim, 'brasa', volta(p.location, 1.2 + Math.random() * 1.6, Math.random() * 6.28, 0.1), { radius: 0.5 }); if (t % 12 === 0) P(dim, 'suga', mao, { radius: 2 + i, r: 1, g: 0.45, b: 0.08 }); }
  else if (c.id === 'trovao') { P(dim, 'raio', soma(h, { x: sorte(1), y: 0.9 + Math.random(), z: sorte(1) }), { size: 0.8 + i * 0.3 }); if (t % 12 === 0) P(dim, 'nuvem', sobe(h, 7), { radius: 3 + i * 1.5 }); }
  else if (c.id === 'teia') { P(dim, 'racha', sobe(p.location, 0.06), { size: 1 + i * 0.7 }); P(dim, 'pedrinha', p.location, { radius: 1 + i * 0.5 }); }
  else if (c.id === 'trono') { if (t % 9 === 0) P(dim, 'selo', sobe(p.location, 0.08), { size: 2 + i, r: 0.9, g: 0.05, b: 0.1 }); P(dim, 'gota', p.location, { radius: 2 + i }); }
  else if (c.id === 'corte') { lamina(dim, soma(h, v, 2.2), 1 + i * 0.8, t * 23, false); if (t % 12 === 0) P(dim, 'suga', h, { radius: 3 + i, r: 0.6, g: 0.3, b: 1 }); }
  else { lamina(dim, volta(h, 1.4, t * 0.5, sorte(0.7)), 0.8 + i * 0.35, t * 31, false); if (t % 12 === 0) P(dim, 'suga', mao, { radius: 1.6 + i * 0.5, r: 1, g: 0.3, b: 0.3 }); }
}

// -------------------------------------------------------------------- 1. Desmantelar
function desmantelar(p, i) {
  const ondas = [1, 2, 3, 5][i], W = [2.4, 3.4, 4.8, 6.6][i];
  pose(p, 'solta_desmantelar');
  som(p.dimension, 'sussurro', p.location, 1.4, 0.9);
  for (let k = 0; k < ondas; k++) seVivo(p, 3 + k * 4, () => {
    const r = p.getRotation(), e = eixos(r.y, r.x), rolo = [-18, 32, -58, 84, 6][k] + sorte(5), a = (rolo * Math.PI) / 180, fora = new Set();
    som(p.dimension, k % 2 ? 'corte_b' : 'corte_a', p.location, 1.6, 0.85 + k * 0.08);
    voa(p, { tipo: 'lamina', o: ponto(p.getHeadLocation(), e, 0, -0.3, 1.5), d: e.f, vel: 2.6, alcance: [20, 28, 36, 46][i], props: { rolo, tam: W / 3 }, passo(at, t) {
      for (const o of criaturas(p.dimension, { location: sobe(at, -1), maxDistance: W + 0.8 }, p)) {
        if (fora.has(o.id)) continue;
        fora.add(o.id);
        dano(p, o, DANO.desmantelar[i], 'desmantelar'); lamina(p.dimension, sobe(o.location, 1), 2.6, rolo); P(p.dimension, 'sangue', sobe(o.location, 1));
      }
      const linha = [];
      for (let j = -W; j <= W; j++) linha.push(soma(soma(at, e.l, Math.cos(a) * j), e.u, Math.sin(a) * j));
      quebra(p.dimension, linha);
      if (t % 7.8 < 2.6) P(p.dimension, 'rastro', at, { size: W });
    } });
  });
}
// -------------------------------------------------------------------- 2. Fatiar
function fatiar(p, alvo) {
  const e = alvo?.isValid?.() ? alvo : mira(p, 16);
  if (!e) return recusa(p, 'Ninguém na mira.');
  const dim = p.dimension, c = () => sobe(e.location, 1);
  pose(p, 'fatiar');
  som(dim, 'corte_c', e.location, 1.8, 1);
  // o corte se ajusta a quem apanha: uma parte vem da vida máxima do alvo
  let extra = 0;
  try { extra = Math.min(60, vida(e).effectiveMax * 0.05); } catch { }
  seVivo(p, 4, () => { if (!vivo(e)) return; dano(p, e, DANO.fatiar[0] + extra, 'fatiar'); for (const r of [-45, 0, 45, 90]) lamina(dim, c(), 3.2, r + sorte(8), r === 0); P(dim, 'sangue', c()); P(dim, 'impacto', c(), { size: 2 }); });
  seVivo(p, 15, () => {
    if (!e.isValid()) return;
    const l = { ...e.location };
    for (let k = 0; k < 7; k++) depois(1 + k, () => lamina(dim, soma(sobe(l, 1), { x: sorte(1.2), y: sorte(0.9), z: sorte(1.2) }), 2 + Math.random() * 2, sorte(90), k % 3 === 0));
    dano(p, e, DANO.fatiar[1], 'fatiar');
    area(p, l, 4.5, DANO.fatiar[0] * 0.4, 'fatiar', 0.5, new Set([e.id]));
    som(dim, 'corte_b', l, 1.4, 1.2);
  });
  return true;
}
// -------------------------------------------------------------------- 3 e 4. Chute do Abismo e Soco do Eclipse
export function golpe(p, e, chute) {
  const dim = p.dimension, s = st(p), t = system.currentTick, id = chute ? 'chute' : 'eclipse';
  pose(p, id);
  seVivo(p, chute ? 7 : 6, () => {
    if (!vivo(e) || longe(p.location, e.location) > 7) return;
    const at = sobe(e.location, 1);
    if (chute) {
      dano(p, e, DANO.chute, id);
      area(p, e.location, 5, DANO.chute * 0.4, id, 0.6, new Set([e.id]));
      empurra(e, p.location, 0.5, 1.2);
      P(dim, 'impacto', at, { size: 2.6 }); P(dim, 'onda', sobe(e.location, 0.1), { radius: 5 }); P(dim, 'pedrinha', e.location, { radius: 2 }); P(dim, 'coluna_fina', sobe(e.location, 3));
      som(dim, 'chute', at, 1.8, 1); treme(dim, at, 0.35, 0.25, 14);
      [11, 22, 33].forEach((q, k) => seVivo(p, q, () => {  // três cortes esperam lá em cima
        if (!vivo(e)) return;
        sentenca.mudo = true; dano(p, e, DANO.chute * 0.35, 'desmantelar'); sentenca.mudo = false;
        lamina(dim, sobe(e.location, 1), 3.4, [50, -50, 5][k]); som(dim, 'corte_a', e.location, 1.2, 1.1 + k * 0.15);
      }));
      return;
    }
    s.seq = t - s.seqT <= 100 ? Math.min(4, s.seq + 1) : 1; s.seqT = t;
    const n = s.seq, v = DANO.eclipse * (0.7 + 0.3 * n);
    dano(p, e, v, id);
    area(p, e.location, 5 + n * 0.5, v * 0.4, id, 1.4, new Set([e.id]));
    empurra(e, p.location, 2.6 + n * 0.3, 0.5);
    // o eclipse: um disco negro com coroa vermelha engole a luz e estoura
    P(dim, 'eclipse', at, { size: 2 + n * 0.5 }); P(dim, 'impacto', at, { size: 3 + n * 0.5 }); P(dim, 'suga', at, { radius: 3, r: 0.8, g: 0, b: 0.05 });
    for (let k = 0; k < 2 + n; k++) P(dim, 'raio_negro', soma(at, { x: sorte(1.4), y: sorte(1), z: sorte(1.4) }), { size: 1.4 + n * 0.2 });
    depois(4, () => { P(dim, 'clarao', at, { radius: 3 + n }); P(dim, 'onda', sobe(at, -0.8), { radius: 5 + n }); });
    som(dim, 'eclipse', at, 2, 1.08 - n * 0.06); treme(dim, at, 0.35 + n * 0.08, 0.3, 18);
    titulo(p, '§r', `§4§lECLIPSE${n > 1 ? ` §fx${n}` : ''}`, 12);
  });
}
const perto = (chute) => (p) => { const e = mira(p, 4.5, 3.5); if (!e) return recusa(p, 'Ninguém ao alcance do golpe.'); golpe(p, e, chute); return true; };
// -------------------------------------------------------------------- 5. Teia da Ruína
function teia(p, i) {
  const dim = p.dimension, l = { ...p.location }, R = [7, 10, 14, 19][i], giro = Math.random() * 6.28, fora = new Set(), N = 8;
  if (i > 1) filmaCurto(p); pose(p, 'solta_teia');
  seVivo(p, 7, () => {
    som(dim, 'teia', l, 2.2, 1 - i * 0.06); treme(dim, l, 0.5 + i * 0.12, 0.9, R * 2.5);
    P(dim, 'racha', sobe(l, 0.07), { size: R }); P(dim, 'clarao', sobe(l, 0.4), { radius: 3 });
    for (let r = 1; r <= R; r++) depois(1 + r * 0.6, () => {
      const b = [], z = r % 3 === 0;
      for (let k = 0; k < N; k++) {
        const a = giro + (k * 6.283) / N + Math.sin(r * 0.9 + k) * 0.13, q = volta(l, r, a), fundo = Math.max(1, Math.round((R - r) * 0.28));
        for (let y = 1; y <= fundo; y++) b.push(sobe(q, -y + 0.3));
        if (z) { for (let j = 1; j < 6; j++) b.push(sobe(volta(l, r - Math.sin((j / 6) * 3.14) * 0.8, a + (j * 6.283) / N / 6), -0.7)); P(dim, 'pedrinha', q, { radius: 1 }); P(dim, 'fagulha', sobe(q, 0.3)); }
      }
      quebra(dim, b);
      for (const e of criaturas(dim, { location: l, maxDistance: r + 1 }, p)) if (!fora.has(e.id)) { fora.add(e.id); dano(p, e, DANO.teia[i], 'teia'); empurra(e, l, 0.3, 0.75); lamina(dim, sobe(e.location, 1), 2.4, 90); }
    });
    depois(8 + R * 0.6, () => {  // o miolo cede e cospe pedra
      const b = [], m = R * 0.34;
      for (let x = -m; x <= m; x++) for (let z = -m; z <= m; z++) if (x * x + z * z < m * m) for (let y = 1; y <= 2 + i; y++) b.push({ x: l.x + x, y: l.y - y + 0.3, z: l.z + z });
      quebra(dim, b);
      P(dim, 'pedra', l, { radius: R * 0.4, power: 7 + i * 2 }); P(dim, 'fumaca', sobe(l, 0.5), { radius: R * 0.5, size: 2.5 });
      for (let k = 1; k < 4; k++) depois(k * 2, () => P(dim, 'onda', sobe(l, 0.2), { radius: (R * k) / 3 }));
      area(p, l, R, DANO.teia[i] * 0.6, 'teia', 0.9); som(dim, 'explosao', l, 1.4, 0.9);
      efeito(p, 'slow_falling', 30);
    });
  });
}
const filmaCurto = (p) => { if (!p.getDynamicProperty('sem_camera')) comando(p, 'camera @s fade time 0 0.02 0.25 color 60 0 8'); };
// -------------------------------------------------------------------- 6. Sangue Renascido
function sangue(p) {
  const dim = p.dimension;
  pose(p, 'sangue');
  som(dim, 'sangue', p.location, 1.5, 1);
  P(dim, 'suga', sobe(p.location, 1), { radius: 3, r: 0.3, g: 1, b: 0.6 });
  for (let k = 0; k < 10; k++) seVivo(p, 2 + k * 10, () => {
    const h = vida(p);
    h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + h.effectiveMax * 0.033));
    P(dim, 'cura', sobe(p.location, 0.2), { radius: 1 }); P(dim, 'onda_verde', sobe(p.location, 0.1), { radius: 1.6 });
  });
  for (const e of ['poison', 'wither', 'slowness', 'weakness', 'blindness', 'darkness', 'nausea', 'mining_fatigue']) try { p.removeEffect(e); } catch { }
  avisa(p, '§a§lSangue Renascido');
  return true;
}
// -------------------------------------------------------------------- 7. Flecha Infernal
function flecha(p, i) {
  if (st(p).trono) return dominio.fornalha(p, i);
  const dim = p.dimension, cena = i > 0 && filma(p, 'flecha'), espera = cena ? 26 : 9;
  pose(p, cena ? 'cena_flecha' : 'solta_flecha');
  efeito(p, 'resistance', 130, 4);  // quem atira não morre na própria explosão
  som(dim, 'flecha_carga', p.location, 2, 0.8);
  titulo(p, '§6§lFLECHA INFERNAL', ['§eQueime.', '§eVire cinza.', '§cNada vai sobrar.', '§4§lO MUNDO VAI ARDER'][i], 26);
  for (let k = 0; k < espera; k += 2) seVivo(p, k + 1, () => { const o = soma(p.getHeadLocation(), p.getViewDirection(), 1.1); P(dim, 'chama', o, { size: 0.5 + k * 0.03, power: 1.5 }); P(dim, 'suga', o, { radius: 3.5, r: 1, g: 0.5, b: 0.1 }); });
  seVivo(p, espera, () => {
    const d = p.getViewDirection(), o = soma(p.getHeadLocation(), d, 1.5), fogo = new Set();
    som(dim, 'flecha_solta', o, 3, 1 - i * 0.07); treme(dim, o, 0.7, 0.4, 30);
    P(dim, 'clarao', o, { radius: 5, r: 1, g: 0.6, b: 0.2 }); P(dim, 'onda', o, { radius: 5 });
    try { p.applyKnockback(-d.x, -d.z, 0.9, 0.15); } catch { }
    voa(p, { tipo: 'flecha', o, d, vel: 3, alcance: 110, props: { tam: 1 + i * 0.45 }, passo(at, t) {
      P(dim, 'chama', at, { size: 1 + i * 0.35, power: 2 }); P(dim, 'brasa', at, { radius: 1 + i * 0.5 });
      if (t % 9 < 3) { P(dim, 'onda', at, { radius: 2 + i }); P(dim, 'fumaca', at, { radius: 0.8, size: 1.6 }); }
      for (const e of criaturas(dim, { location: at, maxDistance: 6 + i * 2 }, p)) if (!fogo.has(e.id)) { fogo.add(e.id); try { e.setOnFire(12, true); } catch { } }
      for (let k = 0; k < 2 + i; k++) incendeia(dim, soma(at, { x: sorte(4 + i), y: 0, z: sorte(4 + i) }), 3, 12);
      if (t > 4 && (solido(dim, at) || criaturas(dim, { location: sobe(at, -1), maxDistance: 2.6 }, p).length)) return false;
    }, fim: (at) => impacto(p, at, i, o, d) });
  });
}
function impacto(p, at, i, o, d) {
  const dim = p.dimension, leve = ajuste('leve'), R = Math.min(leve ? 14 : 99, CRATERA[i]), raio = CRATERA[i] + 5, c = chaoDe(at);
  for (const e of criaturas(dim, { location: at, maxDistance: raio }, p)) { dano(p, e, DANO.flecha[i], 'flecha'); empurra(e, at, 2.5, 0.9); try { e.setOnFire(20, true); } catch { } }
  const de = { x: o.x + d.z * 14 - d.x * 4, y: Math.max(at.y, o.y) + R * 0.5 + 10, z: o.z - d.x * 14 - d.z * 4 };
  plano(p, de, sobe(at, R * 0.35), 0.25);
  som(dim, 'explosao', at, 8, 0.85); som(dim, 'explosao_funda', at, 8, 1 - i * 0.08);
  for (const j of dim.getPlayers({ location: at, maxDistance: 160 })) { comando(j, 'camera @s fade time 0 0.08 0.6 color 255 170 90'); try { j.playSound(`${NS}.explosao_funda`, { volume: 1.2, pitch: 0.8 }); } catch { } }
  treme(dim, at, 1.6, 2.2 + i * 0.4, 120);
  P(dim, 'clarao', at, { radius: R * 0.9, r: 1, g: 0.75, b: 0.4 }); P(dim, 'bola', at, { size: R * 0.55 });
  for (let k = 0; k < 8 + i * 4; k++) depois(1 + k, () => {
    P(dim, 'onda_fogo', sobe(at, 0.5), { radius: ((k + 1) * (R + 10)) / (8 + i * 4) });
    const q = volta(at, R * (0.2 + Math.random() * 0.7), Math.random() * 6.28);
    P(dim, 'chama', q, { size: 2 + i, power: 6 + i * 2 }); P(dim, 'pedra', q, { radius: R * 0.2, power: 9 + i * 3 });
  });
  for (let k = 0; k < 10; k++) depois(4 + k * 3, () => P(dim, 'cogumelo', sobe(at, R * 0.25 * k * 0.55), { size: R * 0.22 + k * 0.35, radius: 1 + R * 0.05 * k }));
  for (const y of [6, 20]) P(dim, 'coluna_fogo', sobe(at, y), { size: 1 + R * 0.07 });
  for (let k = 0; k < 20; k++) depois(30 + k * 6, () => { P(dim, 'cinza', sobe(volta(at, R * Math.random(), Math.random() * 6.28), 9), { radius: 6 }); });
  if (ajuste('terreno')) depois(3, () => cratera(dim, c, R, FX, incendeia, solido));
  if (longe(p.location, at) < R + 12) efeito(p, 'slow_falling', 160);
  const fim = 95 + i * 12;
  depois(fim, () => { if (p.isValid()) { corta(p); pose(p, 'fim', 0.4); } });
}
const chaoDe = (l) => ({ x: Math.floor(l.x), y: Math.floor(l.y), z: Math.floor(l.z) });
// -------------------------------------------------------------------- 8. Ira do Trovão
function trovao(p, i) {
  const dim = p.dimension, alvo = mira(p, 40), c = alvo ? { ...alvo.location } : destino(p, 34), n = [3, 5, 8, 13][i], R = 7 + i * 3;
  pose(p, 'solta_trovao');
  P(dim, 'nuvem', sobe(c, 16), { radius: R }); som(dim, 'trovao', c, 2, 1.3);
  const alvos = criaturas(dim, { location: c, maxDistance: R + 4 }, p).sort((a, b) => longe(a.location, c) - longe(b.location, c));
  for (let k = 0; k < n; k++) seVivo(p, 6 + k * 3, () => {
    const a = alvos[k % Math.max(1, Math.min(alvos.length, n))], l = a && vivo(a) ? { ...a.location } : chaoPerto(dim, volta(c, R * Math.sqrt(Math.random()), Math.random() * 6.28));
    for (const y of [5, 14]) P(dim, 'raio_ceu', sobe(l, y), { size: 1.2 + i * 0.25 });
    P(dim, 'clarao', sobe(l, 0.6), { radius: 2.5, r: 0.5, g: 0.8, b: 1 }); P(dim, 'onda_azul', sobe(l, 0.15), { radius: 4 }); P(dim, 'fagulha', sobe(l, 0.4), { size: 1 });
    som(dim, 'trovao', l, 2.2, 0.8 + Math.random() * 0.5); treme(dim, l, 0.3, 0.2, 22);
    const fora = new Set();
    area(p, l, 3.6, DANO.trovao[i], 'trovao', 0.4, fora);
    quebra(dim, [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].map(([x, z]) => ({ x: l.x + x, y: l.y - 0.6, z: l.z + z })));
    let de = l;  // o raio pula para mais três
    for (const e of criaturas(dim, { location: l, maxDistance: 11 }, p).filter((x) => !fora.has(x.id)).slice(0, 3)) { const q = { ...e.location }, x = de; depois(2, () => liga(dim, sobe(x, 1), sobe(q, 1))); dano(p, e, DANO.trovao[i] * 0.5, 'trovao'); de = q; }
  });
}
function chaoPerto(dim, l) { for (let y = 6; y > -14; y--) if (solido(dim, sobe(l, y - 1))) return sobe(l, y); return l; }
// -------------------------------------------------------------------- 10. Corte do Fim
function corteDoFim(p, i) {
  const dim = p.dimension, cena = i > 0 && filma(p, 'corte'), r = p.getRotation(), e = eixos(r.y, Math.max(-25, Math.min(12, r.x))), o = ponto(p.getHeadLocation(), e, 0, -0.2, 2), W = [8, 12, 18, 26][i], L = [30, 42, 56, 72][i], rolo = -7, a = (rolo * Math.PI) / 180, h1 = new Set(), h2 = new Set();
  pose(p, cena ? 'cena_corte' : 'solta_corte');
  som(dim, 'canto', p.location, 2, 0.9); titulo(p, '§f§lCORTE DO FIM', '§d§oo horizonte se parte', 24);
  seVivo(p, 12, () => {
    som(dim, 'corte_fim', o, 4, 1 - i * 0.06); treme(dim, o, 0.9, 0.6, 50);
    for (const j of dim.getPlayers({ location: o, maxDistance: 60 })) comando(j, 'camera @s fade time 0 0.03 0.3 color 255 255 255');
    P(dim, 'clarao', o, { radius: 7, r: 0.9, g: 0.8, b: 1 });
    voa(p, { tipo: 'lamina', o, d: e.f, vel: 3, alcance: L, props: { rolo, tam: W / 3, vazio: true }, passo(at, t) {
      for (const q of criaturas(dim, { location: at, maxDistance: W + 2 }, p)) {
        const x = soma(q.location, at, -1), fr = x.x * e.f.x + x.z * e.f.z;
        if (h1.has(q.id) || Math.abs(fr) > 3.2 || Math.abs(x.y) > 5 + i) continue;
        h1.add(q.id); dano(p, q, DANO.corte[i], 'corte'); lamina(dim, sobe(q.location, 1), 4, rolo); P(dim, 'raio_negro', sobe(q.location, 1), { size: 2 });
      }
      const b = [];
      for (let z = 0; z < 3; z++) { const m = soma(at, e.f, -z); for (let j = -W; j <= W; j++) b.push(soma(soma(m, e.l, Math.cos(a) * j), e.u, Math.sin(a) * j)); for (let y = 1; y < 5; y++) b.push(sobe(m, -y)); }
      quebra(dim, b);
      P(dim, 'rasgo', at, { size: W * 0.9, roll: rolo }); if (t % 6 < 3) P(dim, 'onda', at, { radius: 4 });
    } });
    // a realidade demora a perceber: o rasgo acende e corta de novo
    depois(12 + L / 3, () => {
      som(dim, 'explosao_funda', soma(o, e.f, L / 2), 4, 1.3); treme(dim, soma(o, e.f, L / 2), 0.8, 0.8, 70);
      for (let t = 2; t < L; t += 4) { const m = soma(o, e.f, t); P(dim, 'rasgo', m, { size: W * 1.1, roll: rolo + sorte(5) }); P(dim, 'raio_negro', soma(m, e.l, sorte(W)), { size: 2.4 }); for (const q of criaturas(dim, { location: m, maxDistance: W * 0.8 }, p)) if (!h2.has(q.id)) { h2.add(q.id); dano(p, q, DANO.corte[i] * 0.55, 'corte'); } }
    });
  });
  if (cena) depois(72, () => { if (p.isValid()) pose(p, 'fim', 0.3); });
}
const jeito = (p, k) => treme(p.dimension, p.location, k === 'quake' ? 0.7 : 0.35, 0.3, 4);
export const VAR = variacoes({ pose, area, quebra, ponto, eixos, criaturas, dano, som, jeito });
export const ACAO = { desmantelar, fatiar: (p) => fatiar(p), chute: perto(true), eclipse: perto(false), teia, sangue, flecha, trovao, trono: (p, i) => dominio.abre(p, i), corte: corteDoFim };
export const fatiaAlvo = fatiar;

// o corte que sai sozinho depois de 3 a 5 socos de mão vazia
export function corteSolto(p, e) {
  const fat = Math.random() < 0.5, dim = p.dimension, l = sobe(e.location, 1);
  titulo(p, '§r', fat ? '§c§lFATIAR' : '§f§lDESMANTELAR', 10);
  som(dim, fat ? 'corte_c' : 'corte_a', l, 1.8, 1.1);
  for (const r of fat ? [-45, 0, 45, 90] : [-20, -10, 0, 10]) lamina(dim, l, 3.4, r, r === 0);
  P(dim, 'impacto', l, { size: 2.4 });
  dano(p, e, fat ? 30 : 22, fat ? 'fatiar' : 'desmantelar');
  area(p, e.location, fat ? 3 : 5, fat ? 9 : 14, fat ? 'fatiar' : 'desmantelar', 0.4, new Set([e.id]));
}
// os braços de baixo repetem os golpes de perto com metade do dano
let eco = false;
ganchos.eco = (p, e, poder, n) => {
  if (eco || !naForma(p) || !['fatiar', 'eclipse', 'chute'].includes(poder)) return;
  seVivo(p, 6, () => { if (!vivo(e)) return; eco = true; try { dano(p, e, n * 0.5, poder); } finally { eco = false; } lamina(p.dimension, sobe(e.location, 0.7), 2, sorte(90), false); });
};
