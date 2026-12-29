import { system } from '@minecraft/server';
import { cfg, leve } from './config.js';
import { add, sub, norm, distH, frente, rnd, depois, tente } from './util.js';
import { vfx, encerrar, part, som, golpe, impacto, tremer, anim, neblina, semNeblina, clarao, cinema, SEM_FIM } from './efeitos.js';
import { emRaio, ferir, desintegrar, corpo, empurrar, ehChefe } from './alvos.js';
import { est, agora, dizer } from './estado.js';

const R = 24, ESC = 2.4;
/** @type {Set<any>} */
const ativos = new Set();

/** Abre o Trono do Vazio Absoluto; usar de novo fecha. Sem recarga e sem limite de tempo (a menos que o jogador configure). */
export function alternarDominio(p) {
  const s = est(p);
  if (s.dominio) { fechar(s.dominio); return false; }
  const dim = p.dimension, c = { ...p.location }, yaw = p.getRotation().y, f = frente(yaw), lv = leve(p);
  for (const d of ativos) if (d.dim.id === dim.id && distH(d.c, c) < R * 2) { dizer(p, '§5Já existe um domínio aberto aqui'); return false; }
  const D = { p, id: p.id, dim, c, t0: agora(), ents: /** @type {any[]} */ ([]), vistos: new Map(), dentro: new Map(), aberto: false, fechando: false, lv, limite: cfg(p).tempoDominio * 20 };
  s.dominio = D; ativos.add(D);
  const poe = (tipo, pos, o) => { const e = vfx(dim, tipo, pos, { dur: SEM_FIM, fixo: true, ...o }); if (e) D.ents.push(e); return e; };
  const vivo = fn => () => { if (!D.fechando && p.isValid) fn(); };

  anim(p, 'dominio'); som(dim, 'dominio_abre', c, 1);
  tente(() => p.addEffect('slowness', 62, { amplifier: 9, showParticles: false }));
  const olho = add(c, { x: 0, y: 1.6, z: 0 }), lado = { x: f.z, y: 0, z: -f.x };
  cinema(p, [
    { t: 0, de: add(add(olho, f, 3.2), { x: 0, y: -.7, z: 0 }), para: olho },
    { t: 1, de: add(add(add(olho, f, 5), lado, 3), { x: 0, y: .4, z: 0 }), para: add(olho, { x: 0, y: 1, z: 0 }), seg: 1.5 },
    { t: 32, de: add(add(olho, f, 13), { x: 0, y: 8, z: 0 }), para: add(c, { x: 0, y: 5, z: 0 }), seg: 1.2 },
  ], 66);
  part(dim, 'vento', c, { raio: 5 });
  for (const t of [6, 12, 18, 24, 30, 36, 42]) depois(t, vivo(() => { part(dim, 'convergir', add(p.location, { x: 0, y: 2.6, z: 0 }), { raio: 5 }); part(dim, 'vento', c, { raio: 4 + t / 4 }); }));
  depois(14, vivo(() => { poe('circulo', add(c, { x: 0, y: .05, z: 0 }), { escala: ESC }); tremer(dim, c, 40, .2, 1.8); }));
  depois(26, vivo(() => { poe('cupula', c, { escala: ESC, yaw }); for (const q of dim.getPlayers({ location: c, maxDistance: R })) entrou(D, q); }));
  // a lâmina desce: tudo nasce de uma vez
  depois(50, vivo(() => {
    D.aberto = true; impacto(dim, olho, 6); part(dim, 'anel', add(c, { x: 0, y: .15, z: 0 }), { raio: R, vida: 1.2 }); part(dim, 'rachadura', add(c, { x: 0, y: .16, z: 0 }), { tam: 9, vida: 6 });
    tremer(dim, c, 50, .9, .8);
    const n = lv ? 6 : 8;
    for (let i = 0; i < n; i++) { const a = (i + .5) / n * Math.PI * 2; depois(1 + i * 2, vivo(() => { const l = add(c, { x: Math.cos(a) * 19, y: 0, z: Math.sin(a) * 19 }); poe('pilar', l, { escala: 1 }); part(dim, 'poeira', l, { x: 1, z: 1 }); })); }
    poe('trono', add(c, f, -15), { yaw, escala: .85 });
    poe('fragmentos', c, { escala: 1 });
  }));
  dizer(p, '§5§l領域展開 §d— TRONO DO VAZIO ABSOLUTO');
  for (const q of dim.getPlayers({ location: c, maxDistance: 48 })) tente(() => q.onScreenDisplay.setTitle('§5TRONO DO VAZIO ABSOLUTO', { subtitle: '§dExpansão de Domínio', fadeInDuration: 8, stayDuration: 36, fadeOutDuration: 14 }));
  D.ciclo = system.runInterval(() => tente(() => pulso(D)), 5);
  return true;
}
function entrou(D, q) { if (D.dentro.has(q.id)) return; D.dentro.set(q.id, q); neblina(q, 'dominio'); }
function saiu(D, q) { D.dentro.delete(q.id); semNeblina(q, 'dominio'); }

function pulso(D) {
  const { p, dim, c } = D, t = agora() - D.t0;
  if (!p.isValid || p.dimension.id !== dim.id || distH(p.location, c) > R + 5 || p.location.y < c.y - 20) return fechar(D);
  if (D.limite && t > D.limite) return fechar(D);
  const n = Math.round(t / 5);
  if (t > 30) {
    for (const q of dim.getPlayers({ location: c, maxDistance: R + 1 })) entrou(D, q);
    for (const q of [...D.dentro.values()]) if (!q.isValid) D.dentro.delete(q.id); else if (q.dimension.id !== dim.id || distH(q.location, c) > R + 2) saiu(D, q);
  }
  if (!D.aberto) return;
  if (n % 3 === 0) part(dim, 'brasas', add(c, { x: rnd(-8, 8), y: 0, z: rnd(-8, 8) }), { raio: 13 });
  if (n % 4 === 0 && !D.lv) part(dim, 'cinzas', add(c, { x: rnd(-8, 8), y: 0, z: rnd(-8, 8) }), { raio: 13 });
  if ((t - 50) % 160 < 5) som(dim, 'dominio_loop', add(c, { x: 0, y: 4, z: 0 }), .55);
  if (t % 40 < 5) tente(() => p.addEffect('regeneration', 60, { amplifier: 1, showParticles: false }));
  const alvos = emRaio(dim, c, R + 1, p, 60);
  // ninguém foge: a barreira devolve para dentro
  for (const e of alvos) { const d = sub(e.location, c), h = Math.hypot(d.x, d.z); if (h > R - 2) { empurrar(e, -d.x / h, -d.z / h, .9, .25); part(dim, 'anel', corpo(e), { raio: 1.6, vida: .3 }); } }
  if (n % 2) return;
  let cortes = D.lv ? 5 : 9;
  for (const e of alvos.sort(() => Math.random() - .5)) {
    const v = D.vistos.get(e.id) ?? t; D.vistos.set(e.id, v);
    if (t - v >= 100 && !ehChefe(e) && e.typeId !== 'minecraft:player') { desintegrar(e, p); continue; }
    if (cortes-- <= 0) continue;
    golpe(dim, add(corpo(e), { x: rnd(-.5, .5), y: rnd(-.5, .8), z: rnd(-.5, .5) }), rnd(1.6, 3.2));
    if (Math.random() < .4) som(dim, 'corte', e.location, .7, rnd(.9, 1.35));
    ferir(e, p, 9, .022);
    if (Math.random() < .3) tente(() => e.addEffect('slowness', 40, { amplifier: 3, showParticles: false }));
  }
}

export function fechar(D) {
  if (D.fechando) return;
  D.fechando = true; system.clearRun(D.ciclo);
  const { p, dim, c } = D;
  som(dim, 'dominio_fim', add(c, { x: 0, y: 3, z: 0 }));
  for (const e of D.ents) encerrar(e, 34);
  tremer(dim, c, 46, .5, .7); impacto(dim, add(c, { x: 0, y: 2, z: 0 }), 5); part(dim, 'anel', add(c, { x: 0, y: .2, z: 0 }), { raio: R * 1.2, vida: 1.1 });
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; part(dim, 'estilhaco', add(c, { x: Math.cos(a) * 12, y: 6, z: Math.sin(a) * 12 })); }
  if (p.isValid && p.dimension.id === dim.id) for (const e of emRaio(dim, c, R, p, 30)) { ferir(e, p, 30, .05); const d = norm(sub(e.location, c)); empurrar(e, d.x, d.z, 1.1, .5); }
  for (const q of D.dentro.values()) if (q.isValid) { clarao(q, [.55, .3, .9], .05, .05, .5); depois(4, () => semNeblina(q, 'dominio')); }
  ativos.delete(D);
  // segura a imunidade até o fim da animação
  depois(20, () => { if (p.isValid && est(p).dominio === D) est(p).dominio = undefined; });
}
export function fecharDe(id) { for (const d of [...ativos]) if (d.id === id) fechar(d); }
export function dominioDe(p) { return est(p).dominio; }
