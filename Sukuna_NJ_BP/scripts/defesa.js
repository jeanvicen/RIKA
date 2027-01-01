// Reflexos do Rei, só quando é o jogador que está no controle:
// 5% de chance de desviar de um ataque, 5% de chance de o golpe virar cura e, em todo dano sofrido, 5% dele volta na hora.
import { world } from '@minecraft/server';
import { P, lamina, som, dedos } from './base.js';

export const ESQUIVA = 0.05, REVERSO = 0.05, DEVOLVE = 0.05;
const NATURAL = /fall|void|starve|drown|suffocat|suicide|override|fire|lava|magma|temperature|selfDestruct/i;  // não dá para desviar do chão

world.afterEvents.entityHurt.subscribe(({ hurtEntity: p, damage, damageSource: src }) => {
  try {
    if (p.typeId !== 'minecraft:player' || !(damage > 0) || dedos(p) < 1 || (p.getDynamicProperty('poss') ?? 0) > 0) return;
    const h = p.getComponent('minecraft:health');
    if (h.currentValue <= 0) return;
    const back = (v) => h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + v)), dim = p.dimension, l = p.location, r = Math.random();
    if (r < ESQUIVA && !NATURAL.test(String(src?.cause))) {
      back(damage);
      const v = p.getViewDirection(), n = Math.hypot(v.x, v.z) || 1, s = Math.random() < 0.5 ? 1 : -1;
      try { p.applyKnockback((-v.z / n) * s, (v.x / n) * s, 1.1, 0.12); } catch { }
      for (let k = 0; k < 3; k++) P(dim, 'rastro', { x: l.x, y: l.y + 0.5 + k * 0.5, z: l.z });
      som(dim, 'esquiva', l, 1, 1.1);
      p.playAnimation('animation.njsukuna.esquiva', { controller: 'njsukuna_golpe', blendOutTime: 0.15 });
      p.onScreenDisplay.setActionBar('§f§lDESVIOU');
    } else if (r < ESQUIVA + REVERSO) {
      back(damage * (1 + DEVOLVE));
      P(dim, 'cura', { x: l.x, y: l.y + 0.2, z: l.z });
      lamina(dim, { x: l.x, y: l.y + 1, z: l.z }, 1.4, 90, false);
      som(dim, 'sangue', l, 0.7, 1.5);
      p.onScreenDisplay.setActionBar('§a§lO golpe virou cura');
    } else back(damage * DEVOLVE);
  } catch { }
});
