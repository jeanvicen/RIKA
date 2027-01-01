// Voo contínuo: pulo duplo liga e desliga quando a forma voa; os golpes de voo também ligam.
import { world, InputButton, ButtonState } from "@minecraft/server";
import { J, cada, agora, tenta, roda, jogadores, livre, aviso, ef } from "./base.js";
import { ativa } from "./dano.js";
import { part, som, gesto } from "./fx.js";
const PAIRA = 0.0335;        // anula a gravidade de um tick
const aperta = (p, b) => tenta(() => p.inputInfo.getButtonState(b) === ButtonState.Pressed, false);
/** v = { k, corre, cor, part } */
export function decola(p, v) {
  const j = J(p); if (j.voo || livre(p) || p.getComponent("minecraft:riding") || !ativa(p)) return false;
  j.voo = { x: 0, y: 0, z: 0, desde: agora(), v }; p.applyKnockback({ x: 0, z: 0 }, 0.5); gesto(p, "voo", 0.3); som(p.dimension, "mob.bat.takeoff", p.location, 0.6, 0.8); aviso(p, "§aVoando §7· pular sobe, agachar desce, pulo duplo pousa"); return true;
}
export function pousa(p) { const j = J(p); if (!j.voo) return; j.voo = null; j.semQueda = agora() + 100; ef(p, "slow_falling", 40); gesto(p, "nada", 0.2); }
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState: b }) => { if (button === InputButton.Jump && b === ButtonState.Pressed) roda("pulo", () => { const j = J(p), t = agora(), d = t - (j.pulo ?? -99); j.pulo = t; if (d > 0 && d <= 8) { j.pulo = -99; if (j.voo) pousa(p); else { const v = j.forma?.voa; if (v) decola(p, v); } } }); });
cada(1, "voo", () => {
  for (const p of jogadores()) {
    const j = J(p), w = j.voo; if (!w) continue; const t = agora() - w.desde, v = w.v; if (livre(p) || !ativa(p) || p.getComponent("minecraft:riding") || t > 12 && p.isOnGround) { pousa(p); continue; } if (t < 4) continue;
    const m = tenta(() => p.inputInfo.getMovementVector(), { x: 0, y: 0 }), g = p.getRotation(), a = g.y * Math.PI / 180, corre = p.isSprinting && m.y > 0.3, k = corre ? v.corre : v.k, cx = m.x * Math.cos(a) - m.y * Math.sin(a), cz = m.x * Math.sin(a) + m.y * Math.cos(a);
    w.x += (cx * k - w.x) * 0.22; w.z += (cz * k - w.z) * 0.22; let y = aperta(p, InputButton.Jump) || p.isJumping ? 0.45 : aperta(p, InputButton.Sneak) || p.isSneaking ? -0.5 : 0;
    if (!y && corre && Math.abs(g.x) > 14) y = -Math.sin(g.x * Math.PI / 180) * k * 0.55; if (!y && Math.hypot(w.x, w.z) < 0.08) y = Math.sin(t * 0.13) * 0.008; w.y += (y - w.y) * 0.3;
    p.applyKnockback({ x: Math.abs(w.x) < 0.004 ? 0 : w.x, z: Math.abs(w.z) < 0.004 ? 0 : w.z }, PAIRA + w.y);
    if (t % 6 === 0) part(p.dimension, v.part ?? "faisca", { x: p.location.x - w.x, y: p.location.y + 0.2, z: p.location.z - w.z }, v.cor, corre ? 4 : 2, 0.35); if (t % 40 === 0) gesto(p, "voo", 0.3);
  }
});
