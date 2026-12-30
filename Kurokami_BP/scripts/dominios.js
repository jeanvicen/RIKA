import { system } from '@minecraft/server';
import { cfg, leve } from './config.js';
import { add, sub, norm, distH, frente, rnd, depois, tente, pisoEm } from './util.js';
import { vfx, encerrar, part, som, golpe, impacto, tremer, anim, neblina, semNeblina, clarao, cinema, SEM_FIM } from './efeitos.js';
import { emRaio, ferir, corpo, empurrar, puxar, congelar, levitar, ehChefe } from './alvos.js';
import { est, agora, dizer } from './estado.js';
import { cratera } from './terreno.js';
import { lentidao } from './base.js';

/** @type {Set<any>} */
const ativos = new Set();
const PROJETEIS = ['minecraft:arrow', 'minecraft:small_fireball', 'minecraft:fireball', 'minecraft:shulker_bullet', 'minecraft:wither_skull', 'minecraft:wither_skull_dangerous', 'minecraft:snowball', 'minecraft:llama_spit', 'minecraft:splash_potion', 'minecraft:thrown_trident', 'minecraft:breeze_wind_charge_projectile'];

const TIPOS = {
  // ------------------------------------------------------------ Horizonte: tudo cai para o centro
  horizonte: {
    cor: 1, R: 20, titulo: '§9HORIZONTE', sub: '§bRoxo Vazio', luz: [.1, .3, .8],
    monta(D, poe) { D.nucleo = poe('nucleo', add(D.c, { x: 0, y: 9, z: 0 }), { cor: 1, escala: 2 }); for (const s of [-1, 1]) poe('portal', add(D.c, { x: s * 15, y: 8, z: 0 }), { cor: 1, escala: 1.1, yaw: s * 90 }); },
    pulso(D, alvos, n) {
      const { dim, c, p } = D, centro = add(c, { x: 0, y: 5, z: 0 });
      if (n % 4 === 0) part(dim, 'convergir', add(c, { x: 0, y: 9, z: 0 }), { raio: 7, cor: 1 });
      for (const e of alvos) {
        if (distH(e.location, c) > 2.5) puxar(e, centro, .9); else levitar(e, 12, 3);
        if (n % 3 === 0) { ferir(e, p, 11, .025); part(dim, 'convergir', corpo(e), { raio: 1.6, cor: 1 }); }
      }
    },
  },
  // ------------------------------------------------------------ Santuário: cortes sem parar
  santuario: {
    cor: 2, R: 24, titulo: '§4SANTUÁRIO CARMESIM', sub: '§cExpansão de Domínio', luz: [.8, .05, .05],
    monta(D, poe) { poe('santuario', add(D.c, D.f, -13), { cor: 2, yaw: D.yaw, escala: .9 }); D.rasgos = 0; },
    pulso(D, alvos, n, t) {
      const { dim, c, p } = D;
      if (n % 2 === 0) {
        let k = D.lv ? 5 : 9;
        for (const e of alvos.sort(() => Math.random() - .5)) {
          const v = D.vistos.get(e.id) ?? t; D.vistos.set(e.id, v);
          if (k-- > 0) golpe(dim, add(corpo(e), { x: rnd(-.5, .5), y: rnd(-.5, .8), z: rnd(-.5, .5) }), rnd(1.8, 3.4), 2);
          if (Math.random() < .4) som(dim, 'corte', e.location, .7, rnd(.9, 1.35));
          ferir(e, p, t - v > 100 && !ehChefe(e) ? 60 : 12, .025);
        }
      }
      // cortes que riscam o chão; os blocos voltam quando o domínio fecha
      if (n % 5 === 0) {
        const a = rnd(0, 6.283), r = rnd(5, D.R - 3), q = add(c, { x: Math.cos(a) * r, y: 0, z: Math.sin(a) * r }); q.y = pisoEm(dim, q.x, c.y, q.z, 8);
        part(dim, 'rachadura', add(q, { x: 0, y: .07, z: 0 }), { tam: rnd(2, 4), vida: 3, cor: 2 }); part(dim, 'estilhaco', q, { cor: 2 }); golpe(dim, add(q, { x: 0, y: 1, z: 0 }), 4, 2);
        if (D.rasgos < 14) { D.rasgos++; const o = cratera(dim, q, 1.8, D.emp ? { juntoDe: D.emp } : { volta: 1e9 }); D.emp ??= o; }
      }
    },
    fim(D) { D.emp?.liberar(30); },
  },
  // ------------------------------------------------------------ Domo de gelo: o tempo para
  gelo: {
    cor: 3, R: 20, titulo: '§bDOMO DE GELO', sub: '§fO tempo parou', luz: [.6, .9, 1],
    monta(D, poe) { const n = D.lv ? 5 : 8; for (let i = 0; i < n; i++) { const a = (i + .5) / n * 6.283, l = add(D.c, { x: Math.cos(a) * 15, y: 0, z: Math.sin(a) * 15 }); l.y = pisoEm(D.dim, l.x, D.c.y, l.z, 6); depois(1 + i * 2, () => { if (!D.fechando) { poe('cristais', l, { cor: 3, escala: rnd(1.6, 2.6), yaw: rnd(-180, 180) }); som(D.dim, 'gelo', l, .5, rnd(.8, 1.2)); } }); } },
    pulso(D, alvos, n) {
      const { dim, c, p } = D;
      if (n % 3 === 0) part(dim, 'flocos', add(c, { x: rnd(-9, 9), y: rnd(2, 8), z: rnd(-9, 9) }), { tam: 5, cor: 3 });
      for (const e of alvos) { congelar(e, 30); if (n % 4 === 0) ferir(e, p, 8, .02); }
      for (const t of PROJETEIS) tente(() => { for (const f of dim.getEntities({ type: t, location: c, maxDistance: D.R })) { part(dim, 'estilhaco', f.location, { cor: 3 }); som(dim, 'quebra', f.location, .4, 1.4); f.remove(); } });
    },
  },
};

/** Abre o domínio; usar de novo fecha. Sem recarga e sem limite de tempo (a não ser que o jogador configure). */
export function dominio(p, tipo) {
  const s = est(p), T = TIPOS[tipo];
  if (s.dominio) { const mesmo = s.dominio.tipo === tipo; fechar(s.dominio); if (!mesmo) dizer(p, '§7Domínio fechado. Use de novo para abrir o outro'); return false; }
  const dim = p.dimension, c = { ...p.location }, yaw = p.getRotation().y, f = frente(yaw), lv = leve(p);
  for (const d of ativos) if (d.dim.id === dim.id && distH(d.c, c) < d.R + T.R) { dizer(p, '§5Já existe um domínio aberto aqui'); return false; }
  const D = { p, id: p.id, tipo, T, R: T.R, dim, c, f, yaw, t0: agora(), ents: /** @type {any[]} */ ([]), vistos: new Map(), dentro: new Map(), aberto: false, fechando: false, lv, limite: cfg(p).tempoDominio * 20, emp: /** @type {any} */ (undefined) };
  s.dominio = D; ativos.add(D);
  const poe = (n, pos, o) => { const e = vfx(dim, n, pos, { dur: SEM_FIM, fixo: true, ...o }); if (e) D.ents.push(e); return e; };
  const vivo = fn => () => { if (!D.fechando && p.isValid) fn(); };
  const ESC = T.R / 10;
  anim(p, 'dominio'); som(dim, 'dominio_abre', c); lentidao(p, 34, 9);
  const olho = add(c, { x: 0, y: 1.6, z: 0 }), lado = { x: f.z, y: 0, z: -f.x };
  cinema(p, [
    { t: 0, de: add(add(olho, f, 3.2), { x: 0, y: -.6, z: 0 }), para: olho },
    { t: 1, de: add(add(add(olho, f, 6), lado, 3), { x: 0, y: .8, z: 0 }), para: add(olho, { x: 0, y: 1, z: 0 }), seg: 1.2 },
    { t: 26, de: add(add(olho, f, 12), { x: 0, y: 6, z: 0 }), para: add(c, { x: 0, y: 4, z: 0 }), seg: .8 },
  ], 48);
  for (const t of [4, 10, 16, 22]) depois(t, vivo(() => part(dim, 'convergir', olho, { raio: 5, cor: T.cor })));
  depois(8, vivo(() => { poe('circulo', add(c, { x: 0, y: .05, z: 0 }), { cor: T.cor, escala: ESC }); tremer(dim, c, 40, .2, 1); }));
  depois(18, vivo(() => { poe('cupula', c, { cor: T.cor, escala: ESC, yaw }); for (const q of dim.getPlayers({ location: c, maxDistance: T.R })) entrou(D, q); }));
  depois(32, vivo(() => {
    D.aberto = true; impacto(dim, olho, 5, T.cor); part(dim, 'anel', add(c, { x: 0, y: .15, z: 0 }), { raio: T.R, vida: 1.2, cor: T.cor }); tremer(dim, c, 50, .8, .8);
    T.monta(D, poe);
  }));
  for (const q of dim.getPlayers({ location: c, maxDistance: 48 })) tente(() => q.onScreenDisplay.setTitle(T.titulo, { subtitle: T.sub, fadeInDuration: 6, stayDuration: 30, fadeOutDuration: 12 }));
  D.ciclo = system.runInterval(() => tente(() => pulso(D)), 5);
  return true;
}
const FOG = { horizonte: 'horizonte', santuario: 'santuario', gelo: 'gelo' };
function entrou(D, q) { if (D.dentro.has(q.id)) return; D.dentro.set(q.id, q); neblina(q, FOG[D.tipo]); }
function saiu(D, q) { D.dentro.delete(q.id); semNeblina(q, FOG[D.tipo]); }

function pulso(D) {
  const { p, dim, c, R } = D, t = agora() - D.t0;
  if (!p.isValid || p.dimension.id !== dim.id || distH(p.location, c) > R + 5 || p.location.y < c.y - 20) return fechar(D);
  if (D.limite && t > D.limite) return fechar(D);
  const n = Math.round(t / 5);
  if (t > 20) {
    for (const q of dim.getPlayers({ location: c, maxDistance: R + 1 })) entrou(D, q);
    for (const q of [...D.dentro.values()]) if (!q.isValid) D.dentro.delete(q.id); else if (q.dimension.id !== dim.id || distH(q.location, c) > R + 2) saiu(D, q);
  }
  if (!D.aberto) return;
  if (n % 3 === 0) part(dim, 'brasas', add(c, { x: rnd(-7, 7), y: 0, z: rnd(-7, 7) }), { raio: 11, cor: D.T.cor });
  if ((t - 32) % 160 < 5) som(dim, 'dominio_loop', add(c, { x: 0, y: 4, z: 0 }), .55);
  const alvos = emRaio(dim, c, R + 1, p, 50);
  // ninguém foge: a barreira devolve para dentro
  for (const e of alvos) { const d = sub(e.location, c), h = Math.hypot(d.x, d.z); if (h > R - 2) { empurrar(e, -d.x / h, -d.z / h, .9, .25); part(dim, 'anel', corpo(e), { raio: 1.6, vida: .3, cor: D.T.cor }); } }
  D.T.pulso(D, alvos, n, t);
}
export function fechar(D) {
  if (D.fechando) return;
  D.fechando = true; system.clearRun(D.ciclo); tente(() => D.T.fim?.(D));
  const { p, dim, c, R } = D, cor = D.T.cor;
  som(dim, 'dominio_fim', add(c, { x: 0, y: 3, z: 0 }));
  for (const e of D.ents) encerrar(e, 34);
  tremer(dim, c, 46, .5, .7); impacto(dim, add(c, { x: 0, y: 2, z: 0 }), 5, cor); part(dim, 'anel', add(c, { x: 0, y: .2, z: 0 }), { raio: R * 1.2, vida: 1.1, cor });
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; part(dim, 'estilhaco', add(c, { x: Math.cos(a) * 12, y: 6, z: Math.sin(a) * 12 }), { cor }); }
  if (D.aberto && p.isValid && p.dimension.id === dim.id) for (const e of emRaio(dim, c, R, p, 30)) { ferir(e, p, 30, .05); const d = norm(sub(e.location, c)); empurrar(e, d.x, d.z, 1.1, .5); }
  for (const q of D.dentro.values()) if (q.isValid) { clarao(q, D.T.luz, .05, .05, .4); depois(4, () => semNeblina(q, FOG[D.tipo])); }
  ativos.delete(D);
  if (p.isValid && est(p).dominio === D) est(p).dominio = undefined;
}
export function fecharDe(id) { for (const d of [...ativos]) if (d.id === id) fechar(d); }
