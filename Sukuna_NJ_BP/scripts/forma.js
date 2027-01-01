// Forma Verdadeira: quatro braços, boca na barriga e a Lança Rasga-Céu.
import { world, system } from '@minecraft/server';
import { NS, MAX } from './config.js';
import { P, lamina, som, soma, sobe, sorte, volta, eixos, ponto, vivo, dedos, naForma, depois, seVivo, avisa, titulo, treme, comando, area, criaturas, dano, empurra, quebra, filma, modelo, some, FX } from './base.js';
import { pose } from './poderes.js';
import { veste, entrega, tira } from './dedos.js';

const ITEM = `${NS}:forma`, LANCA = `${NS}:lanca`, ESPERA = new Map(), SEQ = new Map(), mudando = new Set();
const livre = (p, k, t) => { const id = `${k}${p.id}`, now = system.currentTick, f = (ESPERA.get(id) ?? 0) - now; if (f > 0) return f; ESPERA.set(id, now + t); return 0; };

export function transforma(p) {
  const dim = p.dimension, c = { ...p.location }, peito = sobe(c, 1);
  if (naForma(p)) {
    p.setDynamicProperty('forma', undefined);
    veste(p); tira(p, (t) => t === LANCA);
    P(dim, 'fumaca', peito, { radius: 1, size: 2 }); P(dim, 'suga', peito, { radius: 2.5, r: 0.7, g: 0.02, b: 0.04 });
    return avisa(p, '§7Os braços voltam para dentro');
  }
  if (mudando.has(p.id)) return;
  mudando.add(p.id);
  const cena = filma(p, 'forma');
  pose(p, 'cena_forma');
  // o coração acelera e o chão racha embaixo
  [3, 11, 18, 23].forEach((t, k) => depois(t, () => { som(dim, 'batida', c, 2 + k * 0.4, 0.55 + k * 0.12); treme(dim, c, 0.15 + k * 0.12, 0.25, 24); P(dim, 'suga', peito, { radius: 2 + k * 1.2, r: 0.9, g: 0.02, b: 0.05 }); P(dim, 'racha', sobe(c, 0.06), { size: 1.5 + k * 1.3 }); }));
  depois(28, () => {
    mudando.delete(p.id);
    if (!vivo(p) || dedos(p) < MAX) return;
    p.setDynamicProperty('forma', true);
    veste(p); entrega(p, LANCA);
    titulo(p, '§4§lQUATRO BRAÇOS', '§c§oesta é a minha forma', 40);
    som(dim, 'risada', c, 2.5, 0.8); som(dim, 'explosao_funda', c, 3, 1.1); som(dim, 'rugido', c, 2, 0.9);
    comando(p, 'camera @s fade time 0 0.05 0.35 color 150 0 10'); treme(dim, c, 1, 1, 40);
    P(dim, 'clarao', peito, { radius: 7 }); P(dim, 'coluna', sobe(c, 8)); P(dim, 'gota', c, { radius: 5 }); P(dim, 'pedra', c, { radius: 2.5, power: 9 }); P(dim, 'sangue', peito);
    for (let k = 0; k < 30; k++) depois(1 + k, () => { for (const g of [0, 3.14]) lamina(dim, volta(c, 2.2 + k * 0.1, k * 0.55 + g, 0.3 + k * 0.17), 1.6 + k * 0.05, k * 37, k % 6 === 0); if (k % 5 === 0) P(dim, 'onda', sobe(c, 0.2), { radius: 3 + k / 2 }); });
    area(p, c, 8, 40, 'forma', 2.4);
  });
  if (cena) depois(59, () => {  // desce do alto e o chão quebra
    if (!vivo(p) || !naForma(p)) return;
    const l = { ...p.location }, b = [];
    for (let k = 0; k < 10; k++) { lamina(dim, volta(l, 3.2, k * 0.628, 0.8), 2, 90, false); b.push(volta(l, 2 + (k % 3), k * 0.628, -0.6)); }
    for (let k = 1; k <= 5; k++) depois(k, () => P(dim, 'onda', sobe(l, 0.2), { radius: k * 2.4 }));
    quebra(dim, b); P(dim, 'racha', sobe(l, 0.07), { size: 7 }); P(dim, 'pedra', l, { radius: 2, power: 7 }); P(dim, 'fumaca', sobe(l, 0.3), { radius: 3, size: 2 });
    som(dim, 'explosao', l, 2, 1.1); treme(dim, l, 0.9, 0.5, 30);
  });
}
// três golpes: estocada que atravessa, giro em volta e queda que racha o chão
const GOLPE = [
  (p, v) => {
    const dim = p.dimension, h = sobe(p.getHeadLocation(), -0.3), fora = new Set();
    try { p.applyKnockback(v.x, v.z, 2.8, 0.25); } catch { }
    som(dim, 'lanca', p.location, 2, 1.1);
    for (let d = 2; d <= 18; d += 2) seVivo(p, 1 + d / 4, () => { const at = soma(h, v, d); lamina(dim, at, 1.6 + d * 0.13, d % 4 ? 35 : -35, d % 6 === 0); P(dim, 'raio', at, { size: 1.4 }); area(p, sobe(at, -1), 2.8, 52, 'lanca', 0.7, fora); });
  },
  (p) => {
    const dim = p.dimension, fora = new Set();
    som(dim, 'lanca', p.location, 2, 0.9);
    for (let k = 0; k < 14; k++) seVivo(p, 2 + k * 0.5, () => { const q = volta(p.location, 3.8, k * 0.45, 1.1); lamina(dim, q, 2.6, 5, false); if (k % 4 === 0) P(dim, 'fagulha', q); });
    seVivo(p, 4, () => { P(dim, 'onda', sobe(p.location, 1), { radius: 7 }); area(p, p.location, 7, 42, 'lanca', 1.4, fora); });
  },
  (p, v) => {
    const dim = p.dimension;
    try { p.applyKnockback(v.x, v.z, 0.9, 0.6); } catch { }
    som(dim, 'lanca', p.location, 2, 0.7);
    seVivo(p, 10, () => {
      const c = soma(p.location, { x: v.x, y: 0, z: v.z }, 2.5), b = [];
      area(p, c, 9, 66, 'lanca', 1);
      for (let k = 0; k < 8; k++) for (let d = 1; d < 6; d++) b.push(volta(c, d, k * 0.785, -0.6));
      quebra(dim, b);
      for (let k = 1; k <= 4; k++) depois(k, () => P(dim, 'onda', sobe(c, 0.2), { radius: k * 2.4 }));
      P(dim, 'racha', sobe(c, 0.07), { size: 8 }); P(dim, 'pedra', c, { radius: 2, power: 8 }); P(dim, 'raio_ceu', sobe(c, 6), { size: 1.4 }); P(dim, 'clarao', sobe(c, 0.5), { radius: 4 });
      som(dim, 'explosao', c, 2, 1.2); treme(dim, c, 0.7, 0.4, 26);
    });
  },
];
// agachado: os quatro braços cortam tudo em volta
function tempestade(p) {
  const f = livre(p, 'tempestade', 200), dim = p.dimension;
  if (f) return avisa(p, `§7Tempestade de cortes: §f${Math.ceil(f / 20)} s`);
  ESPERA.set(`lanca${p.id}`, system.currentTick + 40);
  pose(p, 'forma_tempestade');
  som(dim, 'sussurro', p.location, 2, 0.7); P(dim, 'suga', sobe(p.location, 1), { radius: 6, r: 1, g: 0.05, b: 0.08 });
  for (let k = 0; k < 28; k++) seVivo(p, 5 + k, () => {
    const l = p.location;
    for (let j = 0; j < 4; j++) lamina(dim, volta(l, 2.5 + (k % 14) * 0.9, j * 1.571 + k * 0.42, 0.5 + ((k + j * 3) % 7) * 0.45), 2.8, (k * 41 + j * 60) % 180, false);
    if (k % 4 === 0) som(dim, k % 8 ? 'corte_a' : 'corte_b', l, 1.3, 0.9 + Math.random() * 0.4);
    if (k % 11 === 2) { area(p, l, 14, 40, 'lanca', 0.3); P(dim, 'onda', sobe(l, 0.5), { radius: 13 }); treme(dim, l, 0.3, 0.3, 20); }
  });
}
function lanca(p) {
  if (p.isSneaking) return tempestade(p);
  if (livre(p, 'lanca', 15)) return;
  const t = system.currentTick, a = SEQ.get(p.id), n = a && t - a.t <= 40 ? (a.n + 1) % 3 : 0;
  SEQ.set(p.id, { n, t });
  pose(p, ['lanca_estocada', 'lanca_giro', 'lanca_queda'][n], n === 1 ? 0 : 0.2);
  GOLPE[n](p, p.getViewDirection());
}
world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => {
  if (itemStack?.typeId === LANCA) { if (naForma(p)) lanca(p); return; }
  if (itemStack?.typeId !== ITEM) return;
  if (dedos(p) < MAX) return avisa(p, `§cA forma verdadeira precisa dos ${MAX} dedos.`, 40);
  if (!livre(p, 'forma', 110)) transforma(p);
});
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => {
  try { if (p.typeId === 'minecraft:player' && p.getComponent('minecraft:equippable').getEquipment('Mainhand')?.typeId === LANCA) { lamina(e.dimension, sobe(e.location, 1), 2.6, sorte(60)); som(e.dimension, 'corte_b', e.location, 1, 1.2); } } catch { }
});
system.runInterval(() => { for (const p of world.getAllPlayers()) try { if (dedos(p) >= MAX) { entrega(p, ITEM); if (naForma(p)) entrega(p, LANCA); } else if (dedos(p)) tira(p, (t) => t === ITEM || t === LANCA); } catch { } }, 20);
world.afterEvents.playerLeave.subscribe(({ playerId }) => { SEQ.delete(playerId); mudando.delete(playerId); for (const k of ['forma', 'lanca', 'tempestade']) ESPERA.delete(k + playerId); });
