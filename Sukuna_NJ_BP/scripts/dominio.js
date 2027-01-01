// Trono de Ossos: o domínio. O céu sangra, o trono sobe do chão e quem está dentro é cortado até o fim.
import { world, system } from '@minecraft/server';
import { NS, MAX, DANO } from './config.js';
import { P, lamina, som, sobe, soma, sorte, volta, eixos, longe, vivo, dedos, depois, seVivo, titulo, treme, efeito, comando, criaturas, dano, empurra, quebra, modelo, some, FX, filma, incendeia } from './base.js';
import { st, pose } from './poderes.js';

const R = 42, NEVOA = `${NS}:trono`;
const nevoa = (o, liga) => comando(o, liga ? `fog @s push ${NEVOA} ${NS}_dominio` : `fog @s remove ${NS}_dominio`);
const rei = (e) => e.typeId === 'minecraft:player' && dedos(e) > 0;

export function abre(p, i) {
  const s = st(p), dim = p.dimension, c = { ...p.location }, r = p.getRotation(), e = eixos(r.y), dura = [240, 300, 360, 440][i] + (dedos(p) >= MAX ? 60 : 0);
  if (s.trono) return;
  // dois domínios no mesmo lugar: o de quem tem mais dedos engole o outro
  for (const o of world.getAllPlayers()) {
    const q = o.id !== p.id && st(o).trono;
    if (!q || q.dim.id !== dim.id || longe(q.c, c) > R * 1.6) continue;
    const ganha = dedos(p) > dedos(o) || (dedos(p) === dedos(o) && Math.random() < 0.5);
    som(dim, 'explosao_funda', c, 4, 1.2); treme(dim, c, 1.2, 1, 80); P(dim, 'clarao', sobe(c, 2), { radius: 12 });
    for (const x of [p, o]) titulo(x, '§4§lCHOQUE DE DOMÍNIOS', (x === p) === ganha ? '§6O seu trono ficou de pé' : '§7O seu trono quebrou', 40);
    if (!ganha) { s.queima = system.currentTick + 120; pose(p, 'solta_trono'); return; }
    fecha(o);
  }
  const cena = filma(p, 'trono');
  const t = s.trono = { c, dim, e, fim: system.currentTick + 36 + dura, dentro: new Set(), i, pecas: [] };
  pose(p, cena ? 'cena_trono' : 'solta_trono');
  efeito(p, 'resistance', 60, 2);
  som(dim, 'canto', c, 3, 0.75);
  titulo(p, '§4§lDOMÍNIO', '§c§oajoelhe-se', 28);
  for (let k = 0; k < 11; k++) depois(1 + k * 3, () => { P(dim, 'selo', sobe(c, 0.08), { size: 2 + k * 0.9, r: 0.8, g: 0.02, b: 0.08 }); P(dim, 'gota', c, { radius: 2 + k }); if (k % 3 === 0) { som(dim, 'batida', c, 2, 0.6 + k * 0.05); treme(dim, c, 0.15 + k * 0.03, 0.2, 30); } });
  depois(36, () => {
    if (s.trono !== t) return;
    if (!vivo(p)) { s.trono = null; return; }
    const atras = soma(c, e.f, -11);
    t.pecas.push(modelo(dim, 'ceu', c), modelo(dim, 'trono', atras, { giro: r.y }));
    som(dim, 'trono_abre', c, 6, 1); treme(dim, c, 1.1, 2, 70);
    P(dim, 'clarao', sobe(c, 1.5), { radius: 14 });
    for (let k = 1; k <= 12; k++) depois(k, () => P(dim, 'onda', sobe(c, 0.25), { radius: (R * k) / 12 }));
    for (let k = 0; k < 16; k++) depois(4 + k * 2, () => { const q = volta(c, 12 + Math.random() * 24, Math.random() * 6.28); P(dim, 'coluna_fina', sobe(q, 4)); P(dim, 'pedra', q, { radius: 1.5, power: 6 }); });
    for (const o of dim.getPlayers({ location: c, maxDistance: R + 10 })) { nevoa(o, true); t.dentro.add(o.id); comando(o, 'camera @s fade time 0 0.06 0.7 color 130 0 10'); titulo(o, '§4§lTRONO DE OSSOS', o.id === p.id ? '§c§oeste lugar é meu' : '§c§oninguém sai daqui', 40); }
  });
  FX.push({ tick: () => roda(p, s, t) });
}
function roda(p, s, t) {
  const now = system.currentTick, dim = t.dim, falta = t.fim - now;
  if (s.trono !== t) return false;
  if (!vivo(p) || p.dimension.id !== dim.id || longe(p.location, t.c) > R * 2) { fecha(p); return false; }
  if (t.dura === undefined) t.dura = falta;
  if (falta <= 0) { fecha(p); return false; }
  const ja = t.dura - falta;
  if (ja < 40) return true;
  if (now % 90 === 0) som(dim, 'trono_fundo', t.c, 3, 1);
  if (now % 7 === 0) P(dim, 'cinza', sobe(volta(t.c, Math.random() * 20, Math.random() * 6.28), 10), { radius: 9 });
  if (now % 9 === 0) P(dim, 'nevoa', volta(t.c, Math.random() * 24, Math.random() * 6.28), { radius: 6 });
  const l = criaturas(dim, { location: t.c, maxDistance: R }, p);
  // a borda devolve quem tenta fugir; quem escapa de uma vez (pérola, teleporte) é puxado de volta
  t.presos ??= new Map();
  for (const e of l) t.presos.set(e.id, e);
  for (const [id, e] of t.presos) {
    if (!vivo(e)) { t.presos.delete(id); continue; }
    if (e.dimension.id !== dim.id || longe(e.location, t.c) <= R) continue;
    const a = Math.atan2(e.location.z - t.c.z, e.location.x - t.c.x);
    try { e.teleport(volta(t.c, R * 0.6, a, 1)); } catch { }
    P(dim, 'rasgo', volta(t.c, R * 0.6, a, 2), { size: 5, roll: 70 });
  }
  for (const e of l) if (Math.hypot(e.location.x - t.c.x, e.location.z - t.c.z) > R - 5) { const a = Math.atan2(e.location.z - t.c.z, e.location.x - t.c.x); empurra(e, volta(t.c, R * 2, a), 1.8, 0.3); P(dim, 'racha', sobe(e.location, 0.06), { size: 2 }); }
  // cortes sem parar: um em cada alvo e outros soltos pelo cenário
  if (now % 11 === 0) for (const e of l) {
    const alto = sobe(e.location, 1), r0 = sorte(90);
    dano(p, e, DANO.trono * (1 + t.i * 0.3) * (rei(e) ? 0.6 : 1), 'trono');
    lamina(dim, alto, 3, r0); lamina(dim, alto, 2.4, r0 + 70, false);
    if (Math.random() < 0.4) P(dim, 'sangue', alto);
  }
  if (now % 2 === 0) { const q = volta(t.c, 5 + Math.random() * 26, Math.random() * 6.28, 0.5 + Math.random() * 6); lamina(dim, q, 3 + Math.random() * 5, sorte(90), false); if (now % 12 === 0) som(dim, ['corte_a', 'corte_b', 'corte_c'][now % 3], q, 1.3, 0.8 + Math.random() * 0.5); }
  // o terreno acima do chão do trono vai sendo fatiado
  if (now % 3 === 0) { const b = []; for (let k = 0; k < 7; k++) { const q = volta(t.c, 4 + Math.random() * 30, Math.random() * 6.28), h = Math.random() * 9; for (let j = -1; j < 2; j++) b.push({ x: q.x + j, y: t.c.y + h, z: q.z }); } quebra(dim, b); }
  // a cada 3 segundos o trono respira: cortes em cruz do tamanho do domínio
  if (ja % 60 === 0) { const a = Math.random() * 3.14; for (const g of [a, a + 1.57]) for (let k = -5; k <= 5; k++) { const q = volta(t.c, k * 6, g, 1.4); P(dim, 'rasgo', q, { size: 7, roll: sorte(12) }); } som(dim, 'corte_fim', t.c, 2, 1.3); treme(dim, t.c, 0.5, 0.4, 60); for (const e of l) { dano(p, e, DANO.trono * 2.2, 'trono'); empurra(e, t.c, 0.1, 0.45); } }
  return true;
}
export function fecha(p, final = true) {
  const s = st(p), t = s.trono;
  if (!t) return;
  s.trono = null;
  const dim = t.dim, c = t.c;
  if (final && vivo(p)) {  // o último corte
    for (const e of criaturas(dim, { location: c, maxDistance: R }, p)) { dano(p, e, DANO.trono * 6, 'trono'); for (const r of [-45, 45]) lamina(dim, sobe(e.location, 1), 5, r); }
    som(dim, 'corte_fim', c, 4, 0.8);
  }
  som(dim, 'trono_fecha', c, 4, 1); treme(dim, c, 0.7, 0.8, 60);
  for (const e of t.pecas) try { e?.setProperty(`${NS}:fim`, true); } catch { }
  depois(26, () => t.pecas.forEach(some));
  for (const o of world.getAllPlayers()) if (t.dentro.has(o.id)) { nevoa(o, false); comando(o, 'camera @s fade time 0.05 0.1 0.6 color 20 0 4'); }
  if (!p.isValid()) return;
  if (dedos(p) < MAX) { s.queima = system.currentTick + 160; p.sendMessage('§4Sukuna: §7o trono desceu e o seu poder queimou por 8 segundos.'); }
  titulo(p, '§r', '§7o trono desce...', 24);
}
// Flecha Infernal com o trono aberto: o domínio inteiro vira uma fornalha, sem abrir cratera
export function fornalha(p, i) {
  const t = st(p).trono, dim = t.dim, c = t.c;
  pose(p, 'solta_flecha');
  titulo(p, '§6§lFORNALHA', '§e§oqueime tudo', 40);
  som(dim, 'flecha_carga', c, 4, 0.6);
  for (let k = 0; k < 30; k += 2) depois(1 + k, () => { for (let j = 0; j < 4; j++) P(dim, 'brasa', volta(c, Math.random() * R * 0.8, Math.random() * 6.28, 0.3), { radius: 3 }); P(dim, 'suga', sobe(c, 2), { radius: 9, r: 1, g: 0.5, b: 0.1 }); });
  seVivo(p, 32, () => {
    for (const e of criaturas(dim, { location: c, maxDistance: R }, p)) { dano(p, e, DANO.flecha[i] * 1.1, 'flecha'); try { e.setOnFire(20, true); } catch { } empurra(e, c, 1.5, 1.1); }
    som(dim, 'explosao', c, 7, 0.9); som(dim, 'explosao_funda', c, 7, 1); treme(dim, c, 1.6, 2, 90);
    for (const o of dim.getPlayers({ location: c, maxDistance: R + 10 })) comando(o, 'camera @s fade time 0 0.1 0.7 color 255 150 60');
    P(dim, 'bola', sobe(c, 3), { size: 20 });
    for (let k = 1; k <= 14; k++) depois(k, () => { P(dim, 'onda_fogo', sobe(c, 0.4), { radius: (R * k) / 14 }); for (let j = 0; j < 4; j++) { const q = volta(c, (R * k) / 14, Math.random() * 6.28); P(dim, 'chama', q, { size: 3.5, power: 9 }); incendeia(dim, q); } });
    for (const y of [6, 20]) P(dim, 'coluna_fogo', sobe(c, y), { size: 3 });
    depois(18, () => fecha(p, false));
  });
}
world.afterEvents.playerSpawn.subscribe(({ player: p }) => { depois(5, () => { if (p.isValid() && !st(p).trono) nevoa(p, false); }); });
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { const s = st(p), t = s.trono; s.trono = null; if (t) system.run(() => t.pecas.forEach(some)); });
