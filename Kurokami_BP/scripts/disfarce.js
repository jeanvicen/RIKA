import { world, system } from '@minecraft/server';
import { add, depois, tente, sub, norm } from './util.js';
import { vfx, encerrar, part, som, anim, impacto, SEM_FIM } from './efeitos.js';
import { emRaio, ferir, empurrar, corpo } from './alvos.js';
import { est, agora, dizer } from './estado.js';

/** Vira casa ou árvore. Usar de novo (ou atacar) desfaz. */
export function disfarcar(p, tipo) {
  const s = est(p);
  if (s.disfarce) { const era = s.disfarce.tipo; desfazerDisfarce(p); if (era === tipo) return true; }
  const dim = p.dimension, r = p.getRotation().y, yaw = tipo === 'casa' ? Math.round(r / 90) * 90 : 0;
  const e = vfx(dim, tipo, p.location, { yaw, dur: SEM_FIM, fixo: true });
  if (!e) return false;
  const d = s.disfarce = { tipo, e, dim, yaw, parado: 0, ult: { ...p.location }, ciclo: 0 };
  anim(p, 'sumir'); som(dim, 'disfarce', p.location); efeito(dim, tipo, p.location);
  tente(() => p.camera.setCamera("minecraft:follow_orbit", { entityOffset: { x: 0, y: 1.5, z: 0 }, viewOffset: { x: 0, y: 0 } }));
  dizer(p, tipo === 'casa' ? '§6Você é uma casa. §7Ninguém desconfia de uma casa.' : '§2Você é uma árvore. §7Fica paradinho que regenera mais.');
  let n = 0;
  d.ciclo = system.runInterval(() => tente(() => {
    if (!p.isValid || p.dimension.id !== dim.id || !e.isValid || s.disfarce !== d) return desfazerDisfarce(p, d);
    const v = p.getVelocity(), anda = Math.hypot(v.x, v.z) > .03 || Math.abs(v.y) > .1;
    if (anda || n % 20 === 0) e.teleport(add(p.location, v, 1.2));
    d.parado = anda ? 0 : d.parado + 1;
    if (anda && n % 6 === 0) { part(dim, tipo === 'casa' ? 'poeira' : 'folhas', p.location, { x: 2, z: 2 }); }
    if (n % 60 === 0) { p.addEffect('invisibility', 100, { showParticles: false }); if (n) anim(p, 'sumir'); }
    if (tipo === 'arvore' && n % 40 === 0) p.addEffect('regeneration', 60, { amplifier: d.parado > 40 ? 3 : 1, showParticles: false });
    n++;
  }), 1);
  return true;
}
function efeito(dim, tipo, l) {
  part(dim, 'flash', add(l, { x: 0, y: 2, z: 0 }), { tam: 4 }); part(dim, 'poeira', l, { x: 3, z: 3 }); part(dim, 'anel', add(l, { x: 0, y: .1, z: 0 }), { raio: 4.5, vida: .5 });
  if (tipo === 'arvore') { part(dim, 'folhas', add(l, { x: 0, y: 2, z: 0 })); part(dim, 'folhas', add(l, { x: 0, y: 3, z: 0 })); }
}
/** emboscada = saiu atacando: estoura quem está perto e fortalece o próximo golpe. */
export function desfazerDisfarce(p, d = est(p).disfarce, emboscada = false) {
  if (!d) return;
  system.clearRun(d.ciclo); encerrar(d.e, 5);
  const s = est(p); if (s.disfarce === d) s.disfarce = undefined;
  if (!p.isValid) return;
  tente(() => p.camera.clear()); tente(() => { p.removeEffect('invisibility'); });
  anim(p, 'passo'); som(p.dimension, 'disfarce', p.location, 1, 1.3); efeito(p.dimension, d.tipo, p.location);
  if (emboscada) {
    s.bonus = agora() + 60; impacto(p.dimension, corpo(p), 3);
    for (const e of emRaio(p.dimension, p.location, 5, p)) { ferir(e, p, 24, .03); const u = norm(sub(e.location, p.location)); empurrar(e, u.x, u.z, 1, .4); }
    dizer(p, '§dEMBOSCADA! §7Próximo golpe em dobro');
  }
}
/** Se o jogador saiu disfarçado na sessão passada, devolve a câmera ao normal. */
export function iniciarDisfarce() {
  world.afterEvents.playerSpawn.subscribe(ev => depois(10, () => { if (ev.player.isValid && !est(ev.player).disfarce) ev.player.camera.clear(); }));
}
