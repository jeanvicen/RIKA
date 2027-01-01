// SENTENÇA, mecânica própria da versão NJ (por @0neajx)
// Cada técnica diferente que acerta o mesmo alvo grava um corte no selo embaixo dele. Com 3 técnicas diferentes
// em 10 segundos o selo fecha: explode, prende o alvo por 3 segundos e corta quem estiver perto.
import { system } from '@minecraft/server';
import { P, lamina, som } from './base.js';
import { LIBERA, DANO } from './config.js';
const SELO = new Map(), PRAZO = 200, DESCANSO = 100;
export const sentenca = {};  // main.js põe aqui fere(alvo, dano, dono) e perto(dono, centro, raio)

export function grava(p, e, tech) {
  try {
    if (sentenca.mudo || !(tech in LIBERA) || p?.typeId !== 'minecraft:player') return;
    const t = system.currentTick, k = `${p.id}|${e.id}`;
    let s = SELO.get(k);
    if (s && t < s.livre) return;
    if (!s || t > s.fim) SELO.set(k, s = { usadas: new Set(), fim: 0, livre: 0 });
    if (s.usadas.has(tech)) return;
    s.usadas.add(tech);
    s.fim = t + PRAZO;
    const n = s.usadas.size, dim = e.dimension, l = { ...e.location };
    P(dim, 'selo', { x: l.x, y: l.y + 0.08, z: l.z }, { size: 0.7 + n * 0.5, r: 1, g: n * 0.24, b: 0.1 });
    som(dim, 'selo', l, 0.8, 0.8 + n * 0.2);
    if (n < 3) return;
    s.livre = t + DESCANSO;
    s.usadas.clear();
    system.runTimeout(() => fecha(p, e), 11);
  } catch { }
}

function fecha(p, e) {
  try {
    if (!p.isValid() || !e.isValid()) return;
    const dim = e.dimension, l = { ...e.location };
    P(dim, 'selo', { x: l.x, y: l.y + 0.1, z: l.z }, { size: 4, r: 1, g: 0.72, b: 0.2 });
    P(dim, 'impacto', { x: l.x, y: l.y + 1, z: l.z }, { size: 4 });
    for (let k = 0; k < 3; k++) lamina(dim, { x: l.x, y: l.y + 1, z: l.z }, 4.2, k * 60, true);
    som(dim, 'explosao', l, 1.6, 1.2);
    p.onScreenDisplay.setTitle('§r', { subtitle: '§6§lSENTENÇA', fadeInDuration: 0, stayDuration: 16, fadeOutDuration: 6 });
    sentenca.fere(e, DANO.sentenca, p);
    try { e.addEffect('slowness', 60, { amplifier: 6, showParticles: false }); } catch { }
    for (const o of sentenca.perto(p, l, 5)) if (o.id !== e.id) sentenca.fere(o, DANO.sentenca * 0.4, p);
  } catch { }
}
system.runInterval(() => { const t = system.currentTick; for (const [k, s] of SELO) if (t > s.fim && t > s.livre) SELO.delete(k); }, 200);
