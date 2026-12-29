import { world, system, Player } from '@minecraft/server';
import { KATANA, leve } from './config.js';
import { sub, norm, dist, rnd, depois, tente, avisar } from './util.js';
import { part, som, golpe } from './efeitos.js';
import { bravos, emRaio, ferir, corpo, vida, ehChefe } from './alvos.js';
import { est, agora, comKatana, naMao, imune, dizer } from './estado.js';
import { destino, ecos, mantoSegurou } from './poderes.js';
import { desfazerDisfarce } from './disfarce.js';

const AMBIENTE = new Set(['void', 'selfDestruct', 'override', 'none']);

function antesDoDano(ev) {
  const v = ev.hurtEntity;
  if (!(v instanceof Player)) return;
  const s = est(v), causa = String(ev.damageSource.cause), quem = ev.damageSource.damagingEntity;
  if (AMBIENTE.has(causa) && causa !== 'none') return;
  if (imune(v)) { ev.cancel = true; return; }
  if (causa === 'fall' && s.semQueda > agora()) { ev.cancel = true; return; }
  if (s.escudo) { ev.cancel = true; if (agora() - s.golpe > 6) { s.golpe = agora(); system.run(() => tente(() => mantoSegurou(v, quem))); } return; }
  if (s.disfarce?.tipo === 'casa') { ev.damage *= .2; if (causa === 'suffocation') ev.cancel = true; return; }
  if (!comKatana(v)) return;
  // teleporte defensivo: golpe forte ou vida baixa
  const h = vida(v);
  if (quem && s.defensivo < agora() && (ev.damage >= 7 || (h && h.currentValue - ev.damage < h.effectiveMax * .4))) {
    s.defensivo = agora() + 400; ev.cancel = true; system.run(() => tente(() => escapar(v, quem))); return;
  }
  ev.damage *= .6;
}
function escapar(p, quem) {
  const de = { ...p.location }, base = quem.isValid ? norm(sub(de, quem.location)) : { x: rnd(-1, 1), y: 0, z: rnd(-1, 1) };
  for (const a of [0, .8, -.8, 1.6, -1.6, 3.1]) {
    const d = norm({ x: base.x * Math.cos(a) - base.z * Math.sin(a), y: 0, z: base.x * Math.sin(a) + base.z * Math.cos(a) });
    const q = destino(p, d, 7);
    if (!q || dist(q, de) < 3) continue;
    ecos(p, de, q); p.teleport(q, { ...(quem.isValid ? { facingLocation: corpo(quem) } : {}) });
    est(p).semQueda = agora() + 60; som(p.dimension, 'passo', q); part(p.dimension, 'flash', corpo(p), { tam: 2 });
    dizer(p, '§dTeleporte defensivo'); return;
  }
}

export function iniciarPassivas() {
  world.beforeEvents.entityHurt.subscribe(ev => { try { antesDoDano(ev); } catch (e) { avisar(e); } });
  // quem te bate entra na lista negra
  world.afterEvents.entityHurt.subscribe(ev => {
    const q = ev.damageSource.damagingEntity;
    if (ev.hurtEntity instanceof Player && q && !(q instanceof Player) && q.isValid) { bravos.set(q.id, agora() + 600); }
  });
  world.afterEvents.entityHitEntity.subscribe(ev => tente(() => {
    const p = ev.damagingEntity, e = ev.hitEntity;
    if (!(p instanceof Player) || !e?.isValid || naMao(p)?.typeId !== KATANA) return;
    const dim = p.dimension, c = corpo(e), s = est(p);
    golpe(dim, c, 2.4); part(dim, 'impacto', c, { tam: .6 }); som(dim, 'corte', c, .9, rnd(.9, 1.2));
    if (s.disfarce) desfazerDisfarce(p, s.disfarce, true);
    if (s.bonus > agora()) { s.bonus = 0; depois(11, () => { if (e.isValid) { ferir(e, p, 40, .05); golpe(dim, corpo(e), 3.6); } }); }
    // o corte atravessa: respinga nos vizinhos
    for (const v of emRaio(dim, e.location, 2.8, p, 6)) if (v.id !== e.id) { ferir(v, p, 12, .01); golpe(dim, corpo(v), 1.5); }
  }));
  world.afterEvents.entityDie.subscribe(ev => tente(() => {
    const p = ev.damageSource.damagingEntity;
    bravos.delete(ev.deadEntity.id);
    if (!(p instanceof Player) || !p.isValid || !comKatana(p)) return;
    const h = vida(p); if (h && h.currentValue > 0) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 4));
    p.addEffect('regeneration', 80, { amplifier: 1, showParticles: false });
    part(p.dimension, 'convergir', corpo(p), { raio: 2 });
  }));
  let n = 0;
  system.runInterval(() => {
    n++;
    for (const [id, t] of bravos) if (t < agora()) bravos.delete(id);
    for (const p of world.getAllPlayers()) {
      try {
        if (!p.isValid || !comKatana(p)) continue;
        const s = est(p), dim = p.dimension, l = p.location;
        if (s.disfarce) continue;
        const v = p.getVelocity();
        if (Math.hypot(v.x, v.z) > .06) part(dim, 'rastro', l);
        if (n % (leve(p) ? 4 : 2) === 0) part(dim, 'aura', l);
        if (n % (leve(p) ? 6 : 3) === 0) part(dim, 'aura_negra', l);
        if (n % 3 === 0) for (const e of emRaio(dim, l, 6, p, 10)) if (!ehChefe(e)) { e.addEffect('slowness', 40, { amplifier: 1, showParticles: false }); part(dim, 'rastro', e.location); }
        if (n % 10 === 0) p.addEffect('resistance', 120, { amplifier: 0, showParticles: false });
      } catch (e) { avisar(e); }
    }
  }, 6);
}
