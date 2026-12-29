import { system, LiquidType } from '@minecraft/server';

export const D = Math.PI / 180;
export const add = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const v3 = (x, y, z) => ({ x, y, z });
export const len = a => Math.hypot(a.x, a.y, a.z);
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const distH = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const norm = a => { const l = len(a) || 1; return { x: a.x / l, y: a.y / l, z: a.z / l }; };
export const chao = a => ({ x: Math.floor(a.x), y: Math.floor(a.y), z: Math.floor(a.z) });
export const rnd = (a, b) => a + Math.random() * (b - a);
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
/** direção horizontal de um yaw do jogo */
export const frente = yaw => ({ x: -Math.sin(yaw * D), y: 0, z: Math.cos(yaw * D) });
export const yawDe = d => Math.atan2(-d.x, d.z) / D;
export const pitchDe = d => -Math.asin(clamp(d.y / (len(d) || 1), -1, 1)) / D;
export const yaw180 = y => ((y + 180) % 360 + 360) % 360 - 180;

export function tente(fn, padrao) {
  try { return fn(); } catch (e) { avisar(e); return padrao; }
}
/** Erros esperados (chunk descarregado, entidade que sumiu) ficam quietos; o resto vai para o log. */
export function avisar(e) {
  const m = String(e?.name ?? '') + ' ' + String(e?.message ?? e);
  if (/Unloaded|LocationOutOf|InvalidEntity|EntityIsInvalid|not loaded|outside|invalid entity/i.test(m)) return;
  console.warn('[Kurokami] ' + m + '\n' + (e?.stack ?? ''));
}
export function depois(ticks, fn) { return system.runTimeout(() => tente(fn), Math.max(1, Math.round(ticks))); }
/** Executa fn(i) a cada `passo` ticks, n vezes. Se fn devolver false, para. */
export function repetir(n, passo, fn, fim) {
  let i = 0;
  const id = system.runInterval(() => {
    let r;
    try { r = fn(i); } catch (e) { avisar(e); r = /Unloaded|LocationOut/.test(String(e?.name)) ? undefined : false; }
    if (r === false || ++i >= n) { system.clearRun(id); if (fim) tente(fim); }
  }, passo);
  return id;
}
/** Primeiro chão sólido perto de y (sobe/desce até `alc`). Devolve o y dos pés. */
export function pisoEm(dim, x, y, z, alc = 12) {
  x = Math.floor(x); z = Math.floor(z); y = Math.floor(y);
  try {
    const b = dim.getBlockBelow({ x: x + .5, y: y + Math.min(alc, 6) + .5, z: z + .5 }, { maxDistance: alc * 2, includePassableBlocks: false, includeLiquidBlocks: true });
    return b ? b.y + 1 : y;
  } catch { return y; }
}
/** Bloco que ocupa espaço (parede, laje, folha...). A API estável não tem isSolid; o que barra água é um bom retrato disso. */
export const solido = b => !b.isAir && !b.isLiquid && b.isLiquidBlocking(LiquidType.Water);
