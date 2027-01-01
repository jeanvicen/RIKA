// Jeito de andar do Sukuna: parado, andando, correndo, pulando, caindo e pousando. Só para quem absorveu dedo.
import { world, system } from '@minecraft/server';
import { P, dedos } from './base.js';

const NS = 'njsukuna', S = new Map(), BUSY = new Map();
const HARD = new Map();
export const ocupa = (p, ticks, punch = false) => {
  const t = system.currentTick + ticks;
  BUSY.set(p.id, Math.max(BUSY.get(p.id) ?? 0, t));
  if (!punch) HARD.set(p.id, Math.max(HARD.get(p.id) ?? 0, t));
};
export const casting = (p) => (HARD.get(p.id) ?? 0) > system.currentTick;  // técnica em andamento (soco não conta)
  // uma técnica está usando o corpo
const play = (p, id, blend) => { try { p.playAnimation(`animation.${NS}.anda_${id}`, { controller: `${NS}_move`, blendOutTime: blend }); } catch { } };

function want(p, s, now) {
  if ((BUSY.get(p.id) ?? 0) > now || p.isSneaking || p.isSwimming || p.isGliding || p.isFlying || p.isClimbing || p.isInWater || p.isSleeping) return 'none';
  try { if (p.getComponent('minecraft:riding')) return 'none'; } catch { }
  const v = p.getVelocity(), wild = (p.getDynamicProperty('poss') ?? 0) > 0;
  if (!p.isOnGround) {
    s.air++;
    s.down = Math.min(s.down, v.y);
    if (s.now === 'jump' || s.now === 'flip') return s.now;  // a mesma pose acompanha subida, topo e queda
    if (s.air <= 3 && v.y > 0.12) return p.isSprinting && Math.hypot(v.x, v.z) > 0.12 ? 'flip' : 'jump';
    return s.air > 4 && v.y < -0.3 ? 'jump' : s.now === 'none' ? 'idle' : s.now;
  }
  s.air = 0;
  const hit = s.down;
  s.down = 0;
  if (hit < -0.3) {
    const heavy = hit < -0.95;
    s.kind = heavy ? 'land' : 'pouso';
    s.land = now + (heavy ? 10 : 6);
    if (heavy) P(p.dimension, 'onda', { x: p.location.x, y: p.location.y + 0.15, z: p.location.z }, { radius: 4 });
  }
  if (s.land > now) return s.kind;
  const h = Math.hypot(v.x, v.z);
  if (h < 0.02) return wild ? 'idle_p' : 'idle';
  return p.isSprinting || (wild && h > 0.14) ? 'run' : wild ? 'walk_p' : 'walk';
}

system.runInterval(() => {
  const now = system.currentTick;
  for (const p of world.getAllPlayers()) {
    try {
      let s = S.get(p.id);
      if (dedos(p) < 1) { if (s) { play(p, 'none', 0.2); S.delete(p.id); } continue; }
      if (!s) S.set(p.id, s = { now: 'none', air: 0, down: 0, kind: 'pouso', land: 0, t: now, near: 1 });
      const k = want(p, s, now);
      if (now - s.t > 60) {  // chegou alguém perto: repete a pose atual para essa pessoa também ver
        const n = p.dimension.getPlayers({ location: p.location, maxDistance: 72 }).length;
        if (n > s.near && k === s.now && k !== 'land' && k !== 'pouso') s.now = '';
        s.near = n; s.t = now;
      }
      if (k !== s.now) { play(p, k, k === 'none' || k === 'jump' || k === 'flip' ? 0.12 : 0.2); s.now = k; }
      if (k === 'run' && now % 4 === 0) {
        const l = p.location, v = p.getVelocity();
        P(p.dimension, 'rastro', { x: l.x - v.x * 2, y: l.y + 0.9, z: l.z - v.z * 2 });
      }
    } catch { }
  }
}, 1);
world.afterEvents.playerLeave.subscribe(({ playerId }) => { S.delete(playerId); BUSY.delete(playerId); HARD.delete(playerId); });
