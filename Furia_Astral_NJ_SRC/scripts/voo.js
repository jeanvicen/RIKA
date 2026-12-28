// Voo: pular no ar liga; agachar desce; encostar no chao agachado pousa.
import { system, InputButton, ButtonState } from "@minecraft/server";
import { tenta, som, part, forma, V } from "./base.js";
import { est, agora } from "./estado.js";
import { anima } from "./golpes.js";
const CTL = { controller: "nja_voo", blendOutTime: .25, stopExpression: "false" };
export function alternaVoo(p, v = !est(p).voo) {
  const s = est(p); if (v && (!s.raca || !s.vestido)) return; s.voo = v; s.vooAnim = "";
  if (v) { s.vooIni = agora(); s.vooY = undefined; som(p.dimension, "vento", p.location, .8, 1.5); part(p.dimension, "onda", V.add(p.location, { x: 0, y: .1, z: 0 }), forma(s.forma).a1, { r: 2.4 }); if (p.isOnGround) tenta(() => p.applyKnockback({ x: 0, z: 0 }, .62)); }
  else { anima(p, "parado", { ...CTL, blendOutTime: 0 }); tenta(() => p.addEffect("slow_falling", 50, { showParticles: false })); }
}
export function aoPular(p) { // chamado quando o botao de pular e apertado
  const s = est(p); if (!s.raca || !s.vestido || s.ocupado > agora() || tenta(() => p.getGameMode(), "") === "Creative") return; if (s.voo) { if (agora() - (s.pulo ?? 0) < 6) alternaVoo(p, false); s.pulo = agora(); return; } if (!p.isOnGround && !p.isInWater && !p.isClimbing && !p.isGliding && !p.getComponent("minecraft:riding")) { alternaVoo(p, true); s.pulo = 0; }
}
// O sinal do eixo lateral do controle e aprendido andando no chao: + e esquerda por padrao.
let lateral = 1, votos = 0;
export function aprendeLado(p) {
  if (Math.abs(votos) >= 6 || !p.isOnGround) return; const x = tenta(() => p.inputInfo.getMovementVector().x, 0); if (Math.abs(x) < .6) return;
  const v = p.getVelocity(), r = p.getRotation().y * Math.PI / 180, e = (v.x * Math.cos(r) + v.z * Math.sin(r)) * x; if (Math.abs(e) > .04) { votos += Math.sign(e); lateral = votos < 0 ? -1 : 1; }
}
export function tickVoo(p) {
  const s = est(p); if (!s.voo) return; if (s.ocupado > agora()) { tenta(() => p.applyKnockback({ x: 0, z: 0 }, .02)); return; }
  if (!s.vestido || p.getComponent("minecraft:riding") || p.isGliding || p.isSleeping) return alternaVoo(p, false);
  const i = p.inputInfo, mv = tenta(() => i.getMovementVector(), { x: 0, y: 0 }), pula = tenta(() => i.getButtonState(InputButton.Jump) === ButtonState.Pressed, false), v = p.getViewDirection(), r = p.getRotation().y * Math.PI / 180;
  if (p.isOnGround && agora() - s.vooIni > 12) return alternaVoo(p, false);
  const anda = Math.abs(mv.x) + Math.abs(mv.y) > .08, corre = p.isSprinting && mv.y > .5, vel = (corre ? 1.5 : .62) + (corre ? .03 : .008) * forma(s.forma).cor, lado = { x: Math.cos(r) * lateral, z: Math.sin(r) * lateral }, plano = Math.hypot(v.x, v.z) || 1, sobe = anda && Math.abs(v.y) > .22 ? v.y * mv.y : 0, h = Math.sqrt(1 - Math.min(.98, sobe * sobe));
  const dx = (v.x / plano * mv.y * h + lado.x * mv.x) * vel, dz = (v.z / plano * mv.y * h + lado.z * mv.x) * vel; let vy = sobe * vel + (pula && agora() - s.vooIni > 6 ? .5 : 0) - (p.isSneaking ? .5 : 0);
  // parado: segura a altura com uma mola leve, sem afundar nem subir
  if (Math.abs(vy) < .02) { s.vooY ??= p.location.y; vy = Math.max(-.2, Math.min(.2, (s.vooY - p.location.y) * .25)); } else s.vooY = undefined;
  tenta(() => p.applyKnockback({ x: dx, z: dz }, vy)); if (agora() % 40 === 0) tenta(() => p.addEffect("slow_falling", 60, { showParticles: false }));
  const an = corre ? "voo_rapido" : "voo"; if (an !== s.vooAnim) { s.vooAnim = an; anima(p, an, CTL); if (corre) { som(p.dimension, "passo", p.location, .8, .8); part(p.dimension, "onda", V.add(p.location, { x: 0, y: 1, z: 0 }), forma(s.forma).a1, { r: 4 }); } }
  if (anda && agora() % (corre ? 2 : 5) === 0) part(p.dimension, "fagulha", V.add(p.location, { x: -dx, y: .5, z: -dz }), forma(s.forma).a1, { n: corre ? 6 : 2, r: .4, v: .8 }); void system;
}
