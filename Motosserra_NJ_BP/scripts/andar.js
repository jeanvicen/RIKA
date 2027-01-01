// Jeito de andar do Besouro-Serra: parado, andando, correndo, patinando, pulando, planando e pousando.
import { world, system, InputButton, ButtonState } from "@minecraft/server";
import { N, st, ocupado, agora, P, som, tenta, treme, criativo, olhar } from "./base.js";
const M = new Map();
const toca = (p, n, blend = .2) => { try { p.playAnimation(`animation.${N}.${n}`, { controller: `${N}_anda`, blendOutTime: blend }); } catch { } };
function pose(p, s, m) {
  if (ocupado(p) || p.isSneaking || p.isSwimming || p.isGliding || p.isFlying || p.isClimbing || p.isInWater || p.isSleeping || p.hasComponent("minecraft:riding")) { m.ar = 0; m.plana = false; return "nada"; }
  const v = p.getVelocity(), h = Math.hypot(v.x, v.z), t = agora();
  if (!p.isOnGround) {
    m.ar++; m.queda = Math.min(m.queda, v.y);
    if (s.forma >= 3 && m.ar > 6 && v.y < -.1 && p.inputInfo.getButtonState(InputButton.Jump) === ButtonState.Pressed && !criativo(p)) { m.plana = true; if (t % 4 === 0) p.addEffect("slow_falling", 8, { showParticles: false }); const d = olhar(p); if (h < .75) p.applyImpulse({ x: d.x * .05, y: 0, z: d.z * .05 }); return "plana"; }
    m.plana = false; return m.ar > 2 || v.y > .15 ? "pula" : m.pose;
  }
  if (m.ar > 4 && m.queda < -.45) { m.pouso = t + 7; if (m.queda < -.9) { P(p.dimension, "onda", p.location, "brasa", 1, 2.6); som(p.dimension, "placa", p.location, .7); treme(p, .25, .2); } }
  m.ar = 0; m.queda = 0; m.plana = false; m.duplo = false;
  if (m.pouso > t && h < .12) return "pousa";
  if (h < .03) return "parado";
  if (s.forma === 4) return "andac";
  return p.isSprinting ? (s.forma === 2 ? "patina" : "corre") : "anda";
}
export function andar(p) {
  const s = st(p); let m = M.get(p.id);
  if (!s.forma) { if (m) { toca(p, "nada"); M.delete(p.id); } return; }
  if (!m) M.set(p.id, m = { pose: "nada", ar: 0, queda: 0, pouso: 0, t: agora(), perto: 1 });
  const q = pose(p, s, m), t = agora();
  if (t - m.t > 60) { const n = p.dimension.getPlayers({ location: p.location, maxDistance: 64 }).length; if (n > m.perto && q !== "pousa") m.pose = ""; m.perto = n; m.t = t; }   // quem chegou perto agora também vê a pose
  if (q !== m.pose) { toca(p, q, q === "pula" ? .1 : .2); m.pose = q; }
  if (q === "patina" && t % 3 === 0) P(p.dimension, "fagulha", { x: p.location.x, y: p.location.y + .1, z: p.location.z }, "brasa", 4, .25);
  if (q === "corre" && t % 6 === 0) P(p.dimension, "fumo", { x: p.location.x, y: p.location.y + .1, z: p.location.z }, "poeira", 2, .2);
}
// pulo duplo da Carapaça em diante
world.afterEvents.playerButtonInput.subscribe(({ player: p }) => tenta(() => {
  const s = st(p), m = M.get(p.id); if (s.forma < 3 || !m || m.duplo || p.isOnGround || m.ar < 3 || ocupado(p) || criativo(p) || p.isInWater) return;
  m.duplo = true; const v = p.getVelocity(); p.applyKnockback({ x: v.x * 1.8, z: v.z * 1.8 }, .72); m.pose = ""; P(p.dimension, "onda", p.location, "vento", 1, 1.6); P(p.dimension, "fumo", p.location, "vento", 5, .4); som(p.dimension, "acelera", p.location, .6, 1.3);
}), { buttons: [InputButton.Jump], state: ButtonState.Pressed });
system.runInterval(() => { for (const p of world.getAllPlayers()) tenta(() => andar(p)); }, 1);
world.afterEvents.playerLeave.subscribe(({ playerId }) => M.delete(playerId));
