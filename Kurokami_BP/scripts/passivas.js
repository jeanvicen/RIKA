import { world, system, Player } from '@minecraft/server';
import { KATANA, leve } from './config.js';
import { rnd, tente, avisar } from './util.js';
import { part, som, golpe } from './efeitos.js';
import { bravos, emRaio, ferir, corpo } from './alvos.js';
import { est, agora, comKatana, naMao } from './estado.js';

/** Golpe normal da katana, aura e proteção de queda/recuo dos próprios poderes. */
export function iniciarPassivas() {
  world.beforeEvents.entityHurt.subscribe(ev => {
    try {
      const v = ev.hurtEntity;
      if (!(v instanceof Player)) return;
      const s = est(v), causa = String(ev.damageSource.cause);
      if (['void', 'selfDestruct', 'override'].includes(causa)) return;
      if (s.imune > agora() || (['fall', 'flyIntoWall'].includes(causa) && s.semQueda > agora())) ev.cancel = true;
    } catch (e) { avisar(e); }
  });
  // quem bate no jogador passa a ser alvo dos poderes
  world.afterEvents.entityHurt.subscribe(ev => {
    const q = ev.damageSource.damagingEntity;
    if (ev.hurtEntity instanceof Player && q && !(q instanceof Player) && q.isValid) bravos.set(q.id, agora() + 600);
  });
  world.afterEvents.entityDie.subscribe(ev => { bravos.delete(ev.deadEntity.id); });
  world.afterEvents.entityHitEntity.subscribe(ev => tente(() => {
    const p = ev.damagingEntity, e = ev.hitEntity;
    if (!(p instanceof Player) || !e?.isValid || naMao(p)?.typeId !== KATANA) return;
    const dim = p.dimension, c = corpo(e);
    golpe(dim, c, 2.4); part(dim, 'impacto', c, { tam: .6 }); som(dim, 'corte', c, .9, rnd(.9, 1.2));
    for (const v of emRaio(dim, e.location, 2.8, p, 6)) if (v.id !== e.id) { ferir(v, p, 12, .01); golpe(dim, corpo(v), 1.5); }
  }));
  let n = 0;
  system.runInterval(() => {
    n++;
    for (const [id, t] of bravos) if (t < agora()) bravos.delete(id);
    for (const p of world.getAllPlayers()) {
      try {
        if (!p.isValid || !comKatana(p)) continue;
        const dim = p.dimension, l = p.location, v = p.getVelocity();
        if (Math.hypot(v.x, v.z) > .06) part(dim, 'rastro', l);
        if (n % (leve(p) ? 4 : 2) === 0) part(dim, 'aura', l);
        if (n % (leve(p) ? 6 : 3) === 0) part(dim, 'aura_negra', l);
      } catch (e) { avisar(e); }
    }
  }, 6);
}
