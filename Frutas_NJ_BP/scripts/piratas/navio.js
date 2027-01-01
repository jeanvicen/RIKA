// Navio: 4 lugares, quem senta primeiro dirige (direcional vira e anda), pular atira os canhões dos lados.
import { world, system, InputButton, ButtonState, ItemStack } from "@minecraft/server";
import { NS, J, roda, tenta, cada, jogadores, soma, sobe, aviso, agora, deGiro, entrega, lim, mao } from "../nucleo/base.js";
import { extra, resta } from "../nucleo/golpes.js";
import { part, som } from "../nucleo/fx.js";
const NAV = NS + "navio", TIPO = (b) => /water$/.test(b?.typeId ?? "");
const frotas = new Map();
export function lanca(p) {
  const h = p.getBlockFromViewDirection({ maxDistance: 9, includeLiquidBlocks: true }); if (!TIPO(h?.block)) return aviso(p, "§cMire na água para lançar o navio"); let b = h.block; while (TIPO(b.above())) b = b.above(); const pos = { x: b.x + 0.5, y: b.y + 0.9, z: b.z + 0.5 };
  const e = p.dimension.spawnEntity(NAV, pos, { initialRotation: p.getRotation().y }); e.setRotation({ x: 0, y: p.getRotation().y }); part(p.dimension, "bolha", pos, "agua", 20, 2); som(p.dimension, "pirata_navio", pos, 1); gasta(p); aviso(p, "§aToque no navio para subir"); return e;
}
export const gasta = (p) => { if (String(p.getGameMode()) === "Creative") return; const e = p.getComponent("minecraft:equippable"), i = e.getEquipment("Mainhand"); if (!i) return; if (i.amount > 1) { i.amount--; e.setEquipment("Mainhand", i); } else e.setEquipment("Mainhand", undefined); };
/** um tick de leme: m.y acelera, m.x vira */
export function navega(n, m) {
  const s = frotas.get(n.id) ?? { v: 0, g: 0 }; frotas.set(n.id, s); const nagua = n.isInWater || TIPO(tenta(() => n.dimension.getBlock(sobe(n.location, -0.6)))), max = nagua ? 0.62 : 0.05;
  s.v += (lim(m.y, -0.35, 1) * max - s.v) * 0.045; s.g += (-m.x * 2.6 * (0.35 + Math.min(1, Math.abs(s.v) * 3)) - s.g) * 0.12; const yaw = n.getRotation().y + s.g; n.setRotation({ x: 0, y: yaw });
  const d = deGiro(yaw), v = n.getVelocity(); n.applyImpulse({ x: (d.x * s.v - v.x) * 0.5, y: 0, z: (d.z * s.v - v.z) * 0.5 }); return { s, d, nagua };
}
cada(1, "navio", (t) => {
  const vistos = new Set(); for (const p of jogadores()) {
    const n = tenta(() => p.getComponent("minecraft:riding")?.entityRidingOn); if (!n?.isValid || n.typeId !== NAV || vistos.has(n.id)) continue; vistos.add(n.id); const cap = n.getComponent("minecraft:rideable").getRiders()[0]; if (!cap?.isValid || cap.typeId !== "minecraft:player") continue;
    const { s, d, nagua } = navega(n, tenta(() => cap.inputInfo.getMovementVector(), { x: 0, y: 0 }));
    if (t % 6 === 0 && Math.abs(s.v) > 0.12) part(n.dimension, "bolha", soma(n.location, d, -2.6), "agua", 6, 0.9); if (t % 90 === 0 && nagua) som(n.dimension, "mar", n.location, 0.3); if (t % 60 === 0 && Math.abs(s.v) < 0.03) aviso(cap, "§7Direcional navega · §fpular §7atira os canhões");
  }
  if (t % 600 === 0) for (const id of frotas.keys()) if (!tenta(() => world.getEntity(id)?.isValid, false)) frotas.delete(id);
});
export function canhoes(p, n) {
  if (resta(p, "canhao") > 0) return; J(p).cd.canhao = agora() + 50; extra(p, "pirata_canhao", 1, "pedra", (_, c) => { const y = n.getRotation().y; for (const l of [90, -90]) for (const k of [-1.3, 1.3]) { const d = deGiro(y + l, -9), o = soma(soma(sobe(n.location, 1.5), d, 2.2), deGiro(y), k); c.part("fumaca", o, 8, 0.5); tiro(c, o, d, 20); } });
}
/** bala de canhão em arco */
export function tiro(c, o, d, dano) { const b = tenta(() => c.dim.spawnEntity(NS + "bala", o, { initialPersistence: false })); let q = { ...o }, vy = d.y * 1.5; c.durante(60, 1, (i) => { const n = { x: q.x + d.x * 1.5, y: q.y + vy, z: q.z + d.z * 1.5 }; vy -= 0.04; const bl = tenta(() => c.dim.getBlock(n)), bate = !bl || !bl.isAir && i > 1, al = c.perto(n, 1.6); q = n; if (b?.isValid) b.teleport(q); if (i % 3 === 0) c.part("fumaca", q, 2, 0.2); if (!bate && !al.length) return; c.estouro(q, 3, "fogo"); c.area(q, 3.4, dano, { joga: 1.2, sobe: 0.5, causa: "entityExplosion" }); c.som("random.explode", q, 0.8, 1); c.treme(q, 0.5, 0.3); c.buraco(q, 2.1); return false; }, () => { if (b?.isValid) b.remove(); }); }
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState: b }) => { if (button !== InputButton.Jump || b !== ButtonState.Pressed) return; roda("canhões", () => { const n = p.getComponent("minecraft:riding")?.entityRidingOn; if (n?.typeId === NAV) canhoes(p, n); }); });
// agachado + toque no navio vazio: guarda de volta
world.beforeEvents.playerInteractWithEntity.subscribe((e) => { if (e.target.typeId !== NAV || !e.player.isSneaking) return; e.cancel = true; const n = e.target, p = e.player; system.run(() => roda("guardar navio", () => guarda(n, p))); });
export function guarda(n, p) { if (!n.isValid || n.getComponent("minecraft:rideable").getRiders().length) return; n.remove(); entrega(p, new ItemStack(NAV, 1)); aviso(p, "§aNavio guardado"); }
world.afterEvents.itemUse.subscribe(({ itemStack: i, source: p }) => { if (i?.typeId === NAV) roda("lançar navio", () => lanca(p)); if (i?.typeId === NS + "bandeira") roda("bandeira", () => { const h = p.getBlockFromViewDirection({ maxDistance: 7, includePassableBlocks: false }); if (!h) return aviso(p, "§cMire num bloco para fincar"); const e = p.dimension.spawnEntity(NS + "bandeira", { x: h.block.x + 0.5, y: h.block.y + 1, z: h.block.z + 0.5 }); e.setRotation({ x: 0, y: p.getRotation().y + 180 }); som(p.dimension, "dig.wood", e.location, 1); gasta(p); }); });
world.afterEvents.entityLoad.subscribe(({ entity: e }) => tenta(() => { if (e.typeId === NS + "bala") e.remove(); }));
