// Voo com as asas de sakura: pule 2 vezes para voar ou parar, segure pular para subir, agache para descer. Parado no ar ele paira de verdade.
import { world, system, InputButton, ButtonState } from "@minecraft/server";
import { pet, est, tentar, som, aviso, desperto, veste, jogadores, fx, acima, defesa, cfg } from "./nucleo.js";
import { acao } from "./passos.js";

const PAIRA = 0.0335, donos = [];
export const podeVoarSe = (f) => donos.push(f);
export const temAsas = (p) => /_asas$|:asas$/.test(veste(p, "Chest")?.typeId ?? "");
export const deixaVoar = (p) => desperto(p) && !est(p).pose && (!est(p).fora || est(p).fora === "enxame") && (est(p).fora === "enxame" || temAsas(p) || donos.some((f) => tentar(() => f(p), "pode voar")));
const livre = (p) => est(p).fora !== "enxame" && ["Creative", "Spectator"].includes(String(p.getGameMode()));
export const voando = (p) => !!est(p).voo;
export const velocidadeDoVoo = (p) => { const v = p.getVelocity(); return Math.hypot(v.x, v.z); };
export function voar(p, sim = !voando(p)) {
  const s = est(p); if (!!s.voo === sim || (sim && livre(p))) return;
  s.voo = sim ? { x: 0, z: 0, desde: system.currentTick } : undefined;
  if (sim) { p.removeEffect("levitation"); p.removeEffect("slow_falling"); p.applyKnockback({ x: 0, z: 0 }, 0.55); if (temAsas(p)) acao(p, "abrir_asas"); som(p.dimension, "mob.enderdragon.flap", p.location, 1.4, 0.7); fx(p.dimension, "sopro_rosa", p.location); pet(p, "estouro", acima(p.location, 1)); aviso(p, "§dVoando §7• pular sobe, agachar desce, 2 pulos para parar"); }
  else tentar(() => p.addEffect("slow_falling", 30, { showParticles: false }), "queda leve");
}
export const apertando = (p, b) => p.inputInfo.getButtonState(b) === ButtonState.Pressed;
/** direção do controle no mundo, de -1 a 1 */
export function controle(p) { const { x, y } = p.inputInfo.getMovementVector(), a = (p.getRotation().y * Math.PI) / 180; return { x: x * Math.cos(a) - y * Math.sin(a), y: 0, z: x * Math.sin(a) + y * Math.cos(a) }; }
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => tentar(() => {
  if (button !== InputButton.Jump || newButtonState !== ButtonState.Pressed || livre(p) || p.getComponent("minecraft:riding") || !deixaVoar(p) || est(p).fora) return;
  const s = est(p), t = system.currentTick; if (t - (s.puloVoo ?? -99) <= 8) { s.puloVoo = -99; voar(p); } else s.puloVoo = t;
}, "voo"));
system.runInterval(() => {
  for (const p of jogadores()) { const s = est(p), w = s.voo; if (!w) continue; tentar(() => {
    if (!deixaVoar(p) || livre(p) || p.isGliding || !(p.getComponent("minecraft:health")?.currentValue > 0) || p.getComponent("minecraft:riding")) { s.voo = undefined; return; }
    if (s.fora !== "enxame" && p.isOnGround && system.currentTick - w.desde > 12) return voar(p, false);
    const sobe = apertando(p, InputButton.Jump), desce = apertando(p, InputButton.Sneak) || p.isSneaking, c = controle(p), k = Number(cfg(p, "vel_voo", 1)) * (s.velForma ?? 1) * (s.fora === "enxame" ? (p.isSprinting ? 2.1 : 1.15) : p.isSprinting ? 1.7 : 0.8);
    w.x += (c.x * k - w.x) * 0.22; w.z += (c.z * k - w.z) * 0.22; w.y = (w.y ?? 0) + ((sobe && !desce ? 0.45 : desce && !sobe ? -0.5 : 0) - (w.y ?? 0)) * 0.3; const parado = Math.hypot(w.x, w.z) < 0.03;
    p.applyKnockback({ x: parado ? 0 : w.x, z: parado ? 0 : w.z }, PAIRA + (Math.abs(w.y) > 0.02 ? w.y : parado ? Math.sin(system.currentTick * 0.1) * 0.02 : 0));
    if (p.isSprinting && !w.corre && system.currentTick > (s.acaoAte ?? 0)) { acao(p, "pirueta"); fx(p.dimension, "sopro_rosa", p.location); som(p.dimension, "mob.enderdragon.flap", p.location, 1.7, 0.6); } w.corre = p.isSprinting;
    if (temAsas(p) && system.currentTick % (parado ? 22 : 34) === 0) som(p.dimension, "mob.enderdragon.flap", p.location, 1.6, 0.25);
  }, "voar"); }
}, 1);
defesa(5, (p, ev) => { if (ev.damageSource.cause === "fall" || ev.damageSource.cause === "flyIntoWall") { ev.cancel = !est(p).forma || !!est(p).voo; return ev.cancel; } });
