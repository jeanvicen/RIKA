import { world, system } from '@minecraft/server';
import { NS } from './config.js';
import { avisar, tente } from './util.js';

/** Mundos que usaram a versão 1: ninguém fica preso na dimensão antiga nem atrás de um portão que sumiu. */
const ABISMO = NS + ':abismo', MUR = NS + ':muralhas';
const girar = (f, x, z) => (f === 0 ? [x, z] : f === 1 ? [-z, x] : f === 2 ? [-x, -z] : [z, -x]);
export function registrarLegado() {
  system.beforeEvents.startup.subscribe(ev => { try { ev.dimensionRegistry.registerCustomDimension(ABISMO); } catch (e) { avisar(e); } });
}
export function voltarDoAbismo(p) {
  if (!p.isValid || p.dimension.id !== ABISMO) return;
  let v; try { v = JSON.parse(String(p.getDynamicProperty(NS + ':volta'))); } catch { /* sem registro */ }
  const s = world.getDefaultSpawnLocation(), d = world.getDimension(v?.d ?? 'overworld');
  p.teleport(v ? { x: v.x, y: v.y, z: v.z } : { x: s.x, y: s.y > 319 ? 100 : s.y, z: s.z }, { dimension: d });
  if (!v) tente(() => p.addEffect('slow_falling', 400, { showParticles: false }));
}
export function iniciarLegado() {
  tente(() => { const T = world.tickingAreaManager; if (T.hasTickingArea('kurokami_abismo')) T.removeTickingArea('kurokami_abismo'); });
  let ms = /** @type {any[]} */ ([]);
  try { ms = JSON.parse(String(world.getDynamicProperty(MUR) ?? '[]')); } catch { /* vazio */ }
  if (!ms.length) return;
  const id = system.runInterval(() => {
    ms = ms.filter(m => {
      try {
        const dim = world.getDimension(m.d), pts = /** @type {any[]} */ ([]);
        for (let x = -2; x <= 2; x++) for (let y = 0; y <= 6; y++) { const [a, b] = girar(m.f, x, m.r); pts.push({ x: m.x + a, y: m.y + y, z: m.z + b }); }
        if (!pts.every(q => dim.isChunkLoaded(q))) return true;
        for (const q of pts) { const b = dim.getBlock(q); if (b?.typeId === 'minecraft:barrier') b.setType('minecraft:air'); }
        return false;
      } catch (e) { avisar(e); return true; }
    });
    world.setDynamicProperty(MUR, ms.length ? JSON.stringify(ms) : undefined);
    if (!ms.length) system.clearRun(id);
  }, 40);
}
