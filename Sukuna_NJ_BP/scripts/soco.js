// Luta de mão vazia: cada acerto encadeia um golpe (direto, gancho, joelhada, chute giratório, palma dupla).
// Quem está em volta leva um impacto mais fraco. Só para quem absorveu dedo.
import { world, system } from '@minecraft/server';
import { P, lamina, som, dedos, forca } from './base.js';
import { ocupa, casting } from './andar.js';

export const gatilho = {};  // main.js põe aqui o Fatiar e o Desmantelar
const NS = 'njsukuna', COMBO = new Map(), LEN = [9, 9, 10, 13, 15];
const spared = (e) => { try { return !!e.getComponent('minecraft:is_tamed') || /creative|spectator/i.test(e.getGameMode?.() ?? ''); } catch { return false; } };

world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => {
  try {
    if (p.typeId !== 'minecraft:player' || dedos(p) < 1 || casting(p) || (p.getDynamicProperty('poss') ?? 0) > 0) return;
    const id = p.getComponent('minecraft:equippable').getEquipment('Mainhand')?.typeId;
    if (id && !(id.startsWith(`${NS}:`) && id !== `${NS}:lanca`)) return;  // com arma ou ferramenta vale o golpe normal do jogo
    const now = system.currentTick, last = COMBO.get(p.id);
    if (last && now - last.t < 4) return;
    const n = last && now - last.t <= 32 ? (last.n + 1) % 5 : 0;
    const same = last?.alvo === e.id && now - last.t <= 60, hits = same ? last.hits + 1 : 1, goal = same ? last.goal : 3 + Math.floor(Math.random() * 3);
    const solta = !id && hits >= goal;
    COMBO.set(p.id, { n, t: now, alvo: e.id, hits: solta ? 0 : hits, goal: solta ? 3 + Math.floor(Math.random() * 3) : goal });
    ocupa(p, LEN[n], true);
    p.playAnimation(`animation.${NS}.soco_${n + 1}`, { controller: `${NS}_tap`, blendOutTime: 0.12 });
    const dim = p.dimension, at = { x: e.location.x, y: e.location.y + 1, z: e.location.z }, end = n === 4, pw = forca(p);
    P(dim, 'impacto', at, { size: end ? 2.6 : 1.3 });
    if (n === 3 || end) P(dim, 'onda', { x: at.x, y: at.y - 0.85, z: at.z }, { radius: end ? 5 : 3 });
    lamina(dim, at, end ? 3.4 : 2.2, [25, -30, 80, -10, 50][n], false);  // a mão corta
    { const h = p.getHeadLocation(), v = p.getViewDirection(); P(dim, 'arco', { x: h.x + v.x * 1.5, y: h.y - 0.25 + v.y * 1.5, z: h.z + v.z * 1.5 }, { size: end ? 1.7 : 1.2, roll: [25, -30, 80, -10, 50][n] }); }
    if (solta) system.runTimeout(() => { try { if (p.isValid() && e.isValid()) gatilho.solta?.(p, e); } catch (x) { console.warn(`[Sukuna NJ] ${x}`); } }, 5);
    som(dim, 'soco', at, 1.4, [1.2, 1.05, 0.95, 0.85, 0.7][n]);
    if (end) { som(dim, 'explosao', at, 0.8, 1.5); P(dim, 'fagulha', at); }
    for (const o of dim.getEntities({ location: at, maxDistance: end ? 5 : 2.8, excludeTypes: ['minecraft:item', 'minecraft:xp_orb', 'minecraft:arrow'], excludeFamilies: [NS, 'inanimate'] })) {
      if (o.id === p.id || o.id === e.id || spared(o)) continue;
      o.applyDamage((end ? 6 : 1.5) * pw, { cause: 'entityAttack', damagingEntity: p });
      const x = o.location.x - at.x, z = o.location.z - at.z, d = Math.hypot(x, z) || 1;
      o.applyKnockback(x / d, z / d, end ? 1.4 : 0.4, end ? 0.4 : 0.1);
    }
    // a força amaldiçoada chega depois do soco (fora do tempo de invencibilidade do jogo)
    system.runTimeout(() => { try {
      if (!p.isValid() || !e.isValid() || spared(e)) return;
      e.applyDamage((end ? 8 : 2) * pw, { cause: 'entityAttack', damagingEntity: p });
      const v = p.getViewDirection();
      if (n === 2) e.applyKnockback(0, 0, 0, 0.55); else if (n > 2) e.applyKnockback(v.x, v.z, end ? 2.6 : 1.3, 0.35);
    } catch { } }, 11);
  } catch { }
});
world.afterEvents.playerLeave.subscribe(({ playerId }) => COMBO.delete(playerId));
