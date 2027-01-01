// Voo com as asas de sakura: pule 2 vezes para voar ou parar, segure pular para subir, agache para descer. Parado no ar ele paira de verdade.
import { world, system, InputButton, ButtonState } from "@minecraft/server";
import { pet, est, tentar, som, aviso, desperto, veste, jogadores, fx, acima, defesa, cfg, bloco, vazio } from "./nucleo.js";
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
  // alto: a altura que ele segura quando ninguém manda subir nem descer
  s.voo = sim ? { x: 0, y: 0.46, z: 0, desde: system.currentTick, alto: p.location.y + 2.2, chao: 0, preso: 0 } : undefined;
  if (sim) { p.removeEffect("levitation"); if (temAsas(p)) acao(p, "abrir_asas"); som(p.dimension, "mob.enderdragon.flap", p.location, 1.4, 0.7); fx(p.dimension, "sopro_rosa", p.location); pet(p, "estouro", acima(p.location, 1)); aviso(p, "§dVoando §7• pular sobe, agachar desce, 2 toques rápidos no pulo param"); }
  else tentar(() => p.addEffect("slow_falling", 30, { showParticles: false }), "queda leve");
}
export const apertando = (p, b) => p.inputInfo.getButtonState(b) === ButtonState.Pressed;
/** direção do controle no mundo, de -1 a 1 */
export function controle(p) { const { x, y } = p.inputInfo.getMovementVector(), a = (p.getRotation().y * Math.PI) / 180; return { x: x * Math.cos(a) - y * Math.sin(a), y: 0, z: x * Math.sin(a) + y * Math.cos(a) }; }
/** no ar, 2 toques curtos param o voo; segurar ou tocar devagar é só subir */
export function toquePulo(p, desceu) {
  const s = est(p), t = system.currentTick, w = s.voo; if (livre(p) || p.getComponent("minecraft:riding") || !deixaVoar(p) || s.fora) return;
  if (!desceu) { s.puloCurto = t - (s.puloVoo ?? -99) <= 4; return; }
  const dois = w ? s.puloCurto && t - (s.puloVoo ?? -99) <= 6 && t - w.desde > 16 : t - (s.puloVoo ?? -99) <= 10; s.puloCurto = false;
  if (dois) { s.puloVoo = -99; voar(p); } else s.puloVoo = t;
}
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => tentar(() => { if (button === InputButton.Jump) toquePulo(p, newButtonState === ButtonState.Pressed); }, "voo"));
const cheio = (d, x, y, z) => { const b = bloco(d, { x, y, z }); return !!b && !b.isAir && !b.isLiquid && !vazio(b); };
system.runInterval(() => {
  for (const p of jogadores()) { const s = est(p), w = s.voo; if (!w) continue; tentar(() => {
    if (!deixaVoar(p) || livre(p) || p.isGliding || !(p.getComponent("minecraft:health")?.currentValue > 0) || p.getComponent("minecraft:riding")) { s.voo = undefined; return; }
    const t = system.currentTick, d = p.dimension, l = p.location, enx = s.fora === "enxame", corre = p.isSprinting, sobe = apertando(p, InputButton.Jump), desce = apertando(p, InputButton.Sneak) || p.isSneaking, c = controle(p), k = Number(cfg(p, "vel_voo", 1)) * (s.velForma ?? 1) * (enx ? (corre ? 2.1 : 1.15) : corre ? 1.7 : 0.8);
    w.x += (c.x * k - w.x) * 0.2; w.z += (c.z * k - w.z) * 0.2; const h = Math.hypot(w.x, w.z), parado = h < 0.03;
    // correndo no ar ele vai para onde olha: olhar para cima sobe, para baixo mergulha
    const olha = p.getRotation().x, frente_ = Math.abs(olha) > 14 && corre && h > 0.3 ? -Math.sin(((olha - Math.sign(olha) * 14) * Math.PI) / 180) * h * 0.95 : 0, manda = t - w.desde < 8 ? 0.42 : sobe && !desce ? 0.46 : desce && !sobe ? -0.52 : frente_;
    // só pousa de propósito: descendo, ou parado encostado no chão. Voando baixo ele desliza por cima
    if (!enx && p.isOnGround && t - w.desde > 12) { w.chao++; if (desce || (w.chao > 5 && h < 0.25 && !sobe)) return voar(p, false); if (!desce && h >= 0.25) w.alto = Math.max(w.alto, l.y + 0.6); } else w.chao = 0;
    let y; if (manda) { w.y += (manda - w.y) * 0.3; y = w.y; w.alto = l.y + w.y * 2; }
    else { w.y *= 0.6; const falta = w.alto - l.y; if (Math.abs(falta) > 5) w.alto = l.y; y = Math.max(-0.4, Math.min(0.4, falta * 0.26)) + (parado ? Math.sin(t * 0.09) * 0.012 : 0); }
    // bateu em algo: degrau baixo ele passa por cima, parede de verdade segura sem tremer
    const andou = w.l ? Math.hypot(l.x - w.l.x, l.z - w.l.z) : h; w.l = { x: l.x, z: l.z }; w.preso = h > 0.15 && andou < h * 0.3 && t - w.desde > 6 ? w.preso + 1 : 0;
    if (w.preso > 1) { const X = l.x + (w.x / h) * 0.75, Z = l.z + (w.z / h) * 0.75; let v = 0; while (v < 4 && cheio(d, X, l.y + v, Z)) v++; if (!desce && v > 0 && v < 4 && !cheio(d, l.x, l.y + 2.2, l.z)) { w.alto = Math.floor(l.y + v) + 0.35; y = Math.max(y, 0.34); } else if (w.preso > 3) { w.x *= 0.5; w.z *= 0.5; } }
    if ((t - w.desde) % 10 === 0) p.addEffect("slow_falling", 24, { showParticles: false });   // se um pacote atrasa no celular ele plana em vez de despencar
    p.applyKnockback({ x: parado ? 0 : w.x, z: parado ? 0 : w.z }, PAIRA + y);
    if (corre && !w.corre && t > (s.acaoAte ?? 0)) { acao(p, "pirueta"); fx(d, "sopro_rosa", l); som(d, "mob.enderdragon.flap", l, 1.7, 0.6); } w.corre = corre;
    if (temAsas(p) && t % (parado ? 22 : 34) === 0) som(d, "mob.enderdragon.flap", l, 1.6, 0.25);
    if (temAsas(p) && t % (corre ? 3 : 9) === 0) { const g = (p.getRotation().y * Math.PI) / 180, a = t % 2 ? 1 : -1; fx(d, "petalas", { x: l.x + Math.cos(g) * 2.4 * a + Math.sin(g) * 0.8, y: l.y + 1.6, z: l.z + Math.sin(g) * 2.4 * a - Math.cos(g) * 0.8 }); }
  }, "voar"); }
}, 1);
defesa(5, (p, ev) => { if (ev.damageSource.cause === "fall" || ev.damageSource.cause === "flyIntoWall") { ev.cancel = !est(p).forma || !!est(p).voo; return ev.cancel; } });
