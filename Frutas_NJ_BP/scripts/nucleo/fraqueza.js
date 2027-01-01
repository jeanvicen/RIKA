// Fraquezas: água tira os poderes e afunda; Kairoseki por perto anula; chuva solidifica a areia.
import { world } from "@minecraft/server";
import { NS, J, cada, jogadores, tenta, agora, aviso, ef, chaoV, sobe, distH } from "./base.js";
import { pousa } from "./voo.js";
import { temp } from "./estrago.js";
import { part, som } from "./fx.js";
const KB = NS + "bloco_kairoseki", ANTI = new Set([NS + "kairoseki", NS + "algema", KB]); let chuva = false;
world.afterEvents.weatherChange.subscribe((e) => { if (e.dimension.includes("overworld")) chuva = String(e.newWeather) !== "Clear"; });
export const poeChuva = (v) => { chuva = v; };
cada(5, "fraquezas", (t) => {
  for (const p of jogadores()) {
    const j = J(p), f = j.d.f; if (!f) { j.agua = 0; j.kairo = false; continue; } const d = p.dimension, l = p.location, b = tenta(() => d.getBlock(sobe(l, 0.9))), molha = (b?.typeId === "minecraft:water" || b?.typeId === "minecraft:flowing_water" || b?.isWaterlogged && p.isInWater) && !p.getComponent("minecraft:riding"), antes = j.agua;
    j.agua = molha ? Math.min(1, j.agua + 0.5) : 0; if (j.agua >= 1) { if (antes < 1) { aviso(p, "§cO mar tirou seus poderes!"); som(d, "nega", l, 0.8, 0.7); part(d, "bolha", sobe(l, 1), "agua", 14, 0.7); } if (j.voo) pousa(p); ef(p, "slowness", 30, 2); ef(p, "weakness", 30, 1); ef(p, "mining_fatigue", 30, 0); p.applyKnockback({ x: 0, z: 0 }, -0.18); }
    if (t % 10 < 5) { const m = tenta(() => p.getComponent("minecraft:equippable").getEquipment("Mainhand")?.typeId), m2 = tenta(() => p.getComponent("minecraft:equippable").getEquipment("Offhand")?.typeId); let k = ANTI.has(m) || ANTI.has(m2); if (!k) for (const [x, y, z] of [[0, -1, 0], [0.8, 0, 0], [-0.8, 0, 0], [0, 0, 0.8], [0, 0, -0.8], [0.8, 1, 0], [-0.8, 1, 0], [0, 1, 0.8], [0, 1, -0.8]]) if (tenta(() => d.getBlock({ x: l.x + x, y: l.y + y, z: l.z + z })?.typeId) === KB) { k = true; break; } if (k && !j.kairo) { aviso(p, "§3Kairoseki! Sua fruta apagou"); som(d, "nega", l, 0.8, 0.6); } j.kairo = k; if (k) ef(p, "weakness", 30, 0); }
    if (t % 20 < 5) j.chuva = chuva && d.id.includes("overworld") && tenta(() => (d.getTopmostBlock({ x: l.x, z: l.z })?.y ?? 0) <= l.y, false);
    if (f === "hie" && !j.agua && !j.kairo && !p.isSneaking) { const c = chaoV(l); for (let x = -1; x <= 1; x++) for (let z = -1; z <= 1; z++) temp(d, { x: c.x + x, y: c.y - 1, z: c.z + z }, "minecraft:packed_ice", 6, (q) => q.typeId === "minecraft:water" || q.typeId === "minecraft:flowing_water"); }
  }
});
