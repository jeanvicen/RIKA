// Conjuração longa: o jogador fica preso no lugar, exposto, e perde a magia se apanhar demais.
import { world } from "@minecraft/server";
import { tentar, cada, agora, est, jogadores, ef, tiraEf, aviso, dist } from "./base.js";
import { gesto, paraGesto, som } from "./efeitos.js";
import { vivo } from "./combate.js";

/** o = { ticks, nome, limite (dano que interrompe), passo(t 0..1, n), fim(), cancela() } */
export function canta(p, o) { est(p).canta = { ...o, desde: agora(), l: { ...p.location }, dim: p.dimension.id, dano: 0 }; gesto(p, "canaliza", 0.3, "nj7p_canto"); }
export function calaBoca(p, motivo) { const s = est(p), c = s.canta; if (!c) return; s.canta = undefined; tiraEf(p, "slowness"); paraGesto(p, "nj7p_canto"); tentar(() => c.cancela?.()); if (motivo) aviso(p, motivo); som(p.dimension, "random.fizz", p.location, 1, 0.7); }
world.afterEvents.entityHurt.subscribe(({ hurtEntity: v, damage }) => tentar(() => { if (v?.typeId !== "minecraft:player") return; const c = est(v).canta; if (!c) return; c.dano += damage; if (c.dano > (c.limite ?? 6)) calaBoca(v, `§c${c.nome} foi interrompido!`); }));
cada(2, () => {
  for (const p of jogadores()) {
    const s = est(p), c = s.canta; if (!c) continue;
    if (!vivo(p) || p.dimension.id !== c.dim) { calaBoca(p); continue; }
    const n = agora() - c.desde;
    if (n >= c.ticks) { s.canta = undefined; tiraEf(p, "slowness"); paraGesto(p, "nj7p_canto"); tentar(() => c.fim()); continue; }
    ef(p, "slowness", 6, 6); if (dist(p.location, c.l) > 0.5) tentar(() => p.teleport(c.l, { keepVelocity: false }));
    tentar(() => c.passo?.(n / c.ticks, n)); const k = Math.round(n / c.ticks * 20); aviso(p, `§d${c.nome} §5[§d${"|".repeat(k)}§8${"|".repeat(20 - k)}§5]`);
  }
});
