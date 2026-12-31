// Movimento: corrida baixa, salto duplo com cambalhota e corrida na parede.
import { world, InputButton, ButtonState } from "@minecraft/server";
import { tentar, cada, jogadores, agora, est, ativo, opcao, ef, tiraEf, ladoDe, soma, podeAgir } from "./base.js";
import { part, som, gesto, paraGesto, peca, COR } from "./efeitos.js";
import { naFuria, noSopro, maos } from "./estados.js";

export const agil = (p) => ativo(p) && (opcao(p, "agil", false) || naFuria(p));
const solto = (p) => !p.isFlying && !p.isGliding && !p.isInWater && !p.isClimbing && !tentar(() => p.getComponent("minecraft:riding"));
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => tentar(() => {
  if (button !== InputButton.Jump || newButtonState !== ButtonState.Pressed || !agil(p) || !solto(p) || !podeAgir(p)) return; const s = est(p);
  if (p.isOnGround || agora() - (s.noChao ?? 0) < 4 || (s.saltos ?? 0) >= 2) return; s.saltos = (s.saltos ?? 0) + 1;
  const v = p.inputInfo.getMovementVector(), L = ladoDe(p), k = 1.35, h = { x: (L.fx * v.y - L.dx * v.x) * k, z: (L.fz * v.y - L.dz * v.x) * k };
  p.applyKnockback(h, s.saltos === 2 ? 0.72 : 0.64); gesto(p, v.y < -0.3 ? "mortal_tras" : s.saltos === 2 ? "salto_duplo" : "salto", 0.1); const c = maos(p);
  part(p.dimension, "anel", p.location, c, 1, 1.3); part(p.dimension, "brasa", p.location, c, 14, 0.4); peca(p.dimension, "sombra", p.location, { yaw: p.getRotation().y, vida: 0.35, cor: COR[c][0] }); som(p.dimension, "salto", p.location, 0.8, 0.95 + s.saltos * 0.12);
}));
cada(2, () => {
  for (const p of jogadores()) {
    if (!ativo(p)) continue; const s = est(p), t = agora(); if (p.isOnGround) { s.saltos = 0; s.noChao = t; s.parede = 0; }
    const v = tentar(() => p.inputInfo.getMovementVector(), { x: 0, y: 0 });
    // corrida: o laço fica tocando enquanto corre e solta sozinho
    const corre = p.isSprinting && p.isOnGround && solto(p); if (corre) s.corria = t;
    if (corre && (!s.correndo || t - s.correndo > 200)) { s.correndo = t; gesto(p, "corre", 0.2, "njsz_corre"); } else if (s.correndo && t - (s.corria ?? 0) > 5) { s.correndo = 0; paraGesto(p, "njsz_corre"); }
    if (corre && t % 4 === 0) { const c = maos(p); part(p.dimension, "brasa", p.location, c, 3, 0.25); if (agil(p)) { part(p.dimension, "fumaca", p.location, "fumaca", 1, 0.2); if (t % 8 === 0 && (naFuria(p) || noSopro(p))) peca(p.dimension, "sombra", p.location, { yaw: p.getRotation().y, vida: 0.3, cor: COR[c][0] }); } }
    // parede: olhando para ela no ar e andando para a frente, sobe correndo
    if (agil(p) && !p.isOnGround && v.y > 0.4 && solto(p) && (s.parede ?? 0) < 24) {
      const L = ladoDe(p), b = tentar(() => p.dimension.getBlockFromRay(soma(p.location, { x: 0, y: 0.6, z: 0 }), { x: L.fx, y: 0, z: L.fz }, { maxDistance: 0.85, includePassableBlocks: false, includeLiquidBlocks: false }));
      if (b) { s.parede = (s.parede ?? 0) + 1; s.saltos = 0; p.applyKnockback({ x: L.fx * 0.12, z: L.fz * 0.12 }, 0.44); if (!s.naParede) { s.naParede = true; gesto(p, "parede", 0.15, "njsz_corre"); } if (t % 4 === 0) { part(p.dimension, "fumaca", p.location, "fumaca", 2, 0.15); som(p.dimension, "passo", p.location, 0.6, 1.1); } continue; }
    }
    if (s.naParede) { s.naParede = false; paraGesto(p, "njsz_corre"); }
  }
});
cada(20, () => { for (const p of jogadores()) { const s = est(p), a = agil(p); if (a) { ef(p, "speed", 50, naFuria(p) ? 3 : 2); ef(p, "jump_boost", 50, 1); } else if (s.eraAgil) tiraEf(p, "speed", "jump_boost"); s.eraAgil = a; } });
