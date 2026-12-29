// Jujutsu Nyu · ferramentas gerais (vetores, tempo, partículas, efeitos 3D, alvos)
import { world, system, MolangVariableMap, BlockVolume, GameMode } from '@minecraft/server';

export const soma = (a, b) => ({ x: a.x + b.x, y: a.y + b.y, z: a.z + b.z });
export const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const vezes = (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k });
export const tam = a => Math.hypot(a.x, a.y, a.z);
export const norm = a => { const l = tam(a) || 1; return vezes(a, 1 / l); };
export const dist = (a, b) => tam(sub(a, b));
export const distXZ = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const acima = (a, y) => ({ x: a.x, y: a.y + y, z: a.z });
export const chao = a => ({ x: Math.floor(a.x), y: Math.floor(a.y), z: Math.floor(a.z) });
export const lado = d => norm({ x: -d.z, y: 0, z: d.x });
export const plano = d => norm({ x: d.x, y: 0, z: d.z });
export const ang = (a, r, y = 0) => ({ x: Math.cos(a) * r, y, z: Math.sin(a) * r });
export const sorte = c => Math.random() < c;
export const entre = (a, b) => a + Math.random() * (b - a);
export const um = l => l[Math.floor(Math.random() * l.length)];
export const lim = (v, a, b) => Math.min(b, Math.max(a, v));
export const agora = () => system.currentTick;

const visto = new Map();
export function erro(e, onde = '') {
  const m = `${onde} ${e?.message ?? e}`; const n = visto.get(m) ?? 0; visto.set(m, n + 1);
  if (n < 3) console.error(`[Nyu] ${m}\n${e?.stack ?? ''}`);
}
/** Erros esperados: mob que sumiu ou chunk que descarregou no meio do efeito. */
const esperado = e => /unloaded|LocationInUnloaded|invalid|InvalidEntity|out of bounds|OutOfWorld|LocationOutOfWorld/i.test(`${e?.name} ${e?.message} ${e}`);
export function tenta(fn, padrao) { try { return fn(); } catch (e) { if (!esperado(e)) erro(e); return padrao; } }
export const depois = (t, fn) => system.runTimeout(() => tenta(fn), Math.max(1, t));
/** Repete fn(i) n vezes a cada "cada" ticks; se fn devolver false, para. */
export function repetir(n, cada, fn, fim) {
  let i = 0; const id = system.runInterval(() => {
    let r; try { r = fn(i++); } catch (e) { if (!esperado(e)) erro(e); r = false; }
    if (r === false || i >= n) { system.clearRun(id); if (fim) tenta(fim); }
  }, cada);
  return () => system.clearRun(id);
}
export const jogadores = () => world.getAllPlayers().filter(p => p?.isValid);
export const vida = e => tenta(() => e.getComponent('minecraft:health'));
export const criativo = p => { const g = p.getGameMode(); return g === GameMode.Creative || g === GameMode.Spectator; };
export const jogador = e => e?.typeId === 'minecraft:player';

// ---------------------------------------------------------------- cores e partículas
export const COR = { branco: [1, 1, 1], rosa: [1, .55, .75], rubro: [1, .1, .16], sangue: [.75, .02, .06], azul: [.4, .65, 1], astral: [.55, .7, 1], ciano: [.35, .95, 1], ouro: [1, .8, .35], fogo: [1, .5, .12], roxo: [.7, .35, 1], tinta: [.2, .25, .45], verde: [.45, .9, .55], gelo: [.75, .92, 1], lua: [.8, .88, 1], osso: [.95, .88, .7], preto: [.12, .05, .16], bronze: [.75, .7, .4], fumo: [.45, .42, .5], terra: [.5, .4, .3] };
export function part(dim, nome, pos, o) {
  let m;
  if (o) {
    m = new MolangVariableMap();
    if (o.cor) m.setColorRGB('variable.cor', { red: o.cor[0], green: o.cor[1], blue: o.cor[2] });
    if (o.dir) m.setVector3('variable.dir', o.dir);
    for (const k of ['n', 'raio', 'tam', 'vel', 'vida']) if (o[k] !== undefined) m.setFloat('variable.' + k, o[k]);
  }
  try { dim.spawnParticle(nome.includes(':') ? nome : 'nyu:' + nome, pos, m); } catch { /* chunk fora do alcance */ }
}
export function som(dim, id, pos, volume = 1, pitch = 1) { try { dim.playSound(id, pos, { volume, pitch }); } catch { /* idem */ } }
export function linha(dim, nome, a, b, passo, o) {
  const d = sub(b, a), l = tam(d), n = Math.max(1, Math.ceil(l / passo));
  for (let i = 0; i <= n; i++) part(dim, nome, soma(a, vezes(d, i / n)), o);
}
export function roda(dim, nome, c, r, n, o, ini = 0) { for (let i = 0; i < n; i++) part(dim, nome, soma(c, ang(ini + i / n * 6.283, r)), o); }

// ---------------------------------------------------------------- efeitos 3D (entidades de vida curta)
let vivos = 0;
export function fx(dim, tipo, pos, { cor = COR.branco, esc = 1, dura, rot = 0 } = {}) {
  if (vivos > 70) return;
  const e = tenta(() => dim.spawnEntity('nyu:fx_' + tipo, pos, { initialRotation: rot })); if (!e) return;
  vivos++; tenta(() => { e.setProperty('nyu:r', cor[0]); e.setProperty('nyu:g', cor[1]); e.setProperty('nyu:b', cor[2]); e.setProperty('nyu:escala', lim(esc, .05, 12)); });
  system.runTimeout(() => { vivos--; try { if (e.isValid) e.remove(); } catch { /* já saiu */ } }, dura ?? { corte: 9, esfera: 16, onda: 13, pilar: 21 }[tipo] ?? 12);
  return e;
}
export const giroDe = d => Math.atan2(-d.x, d.z) * 57.2958;
export function tremer(dim, c, raio, i = .4, t = .5) {
  for (const p of tenta(() => dim.getPlayers({ location: c, maxDistance: raio }), [])) tenta(() => p.runCommand(`camerashake add @s ${lim(i * (1 - dist(p.location, c) / raio * .6), .02, 3).toFixed(2)} ${t} positional`));
}
export const efeito = (e, id, t, amp = 0, v = false) => tenta(() => e.addEffect(id, Math.max(1, Math.round(t)), { amplifier: amp, showParticles: v }));
export const tituloAte = new Map();
export function titulo(p, a, b = '', t = [5, 40, 12]) {
  tituloAte.set(p.id, agora() + t[0] + t[1] + t[2] + 5);
  tenta(() => p.onScreenDisplay.setTitle(a, { subtitle: b, fadeInDuration: t[0], stayDuration: t[1], fadeOutDuration: t[2] }));
}
export const diz = (p, t) => tenta(() => p.sendMessage('§d✿ §f' + t));

// ---------------------------------------------------------------- blocos
export const mundo = { destruir: true };
const DURO = /bedrock|barrier|command|structure|end_portal|portal|nyu:espelho|nyu:piso|reinforced|obsidian|^minecraft:(air|water|flowing_water|lava|flowing_lava)$/;
/** Quebra blocos em esfera, com limite por chamada. Devolve quantos quebrou. */
export function quebrar(dim, c, raio, max = 160, sempre = false) {
  if ((!mundo.destruir && !sempre) || dim.id.startsWith('nyu:')) return 0;
  let n = 0; const r = Math.ceil(raio), b0 = chao(c);
  for (let y = r; y >= -r && n < max; y--) for (let x = -r; x <= r && n < max; x++) for (let z = -r; z <= r && n < max; z++) {
    if (x * x + y * y + z * z > raio * raio + entre(-1, 1)) continue;
    let b; try { b = dim.getBlock({ x: b0.x + x, y: b0.y + y, z: b0.z + z }); } catch { continue; }
    if (!b || b.isAir || DURO.test(b.typeId) || b.getComponent('minecraft:inventory')) continue;
    try { b.setType('minecraft:air'); n++; } catch { /* protegido */ }
  }
  if (n > 3) part(dim, 'entulho', c, { cor: COR.terra, n: Math.min(24, 6 + n / 4) });
  return n;
}
export const caixa = (a, b) => new BlockVolume(a, b);
export function solo(dim, p, alt = 12) { // acha o chão perto da altura de p
  const b = tenta(() => dim.getBlockBelow(acima(p, 2), { maxDistance: alt + 2, includeLiquidBlocks: true })); return b ? { x: p.x, y: b.y + 1, z: p.z } : { ...p };
}
export const oculto = { excludeFamilies: ['inanimate', 'nyu_cenario', 'nyu_fx', 'nyu_clone'] };
