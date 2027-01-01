// Mapa do tesouro: cada mapa guarda o próprio destino; segure na mão e siga a seta.
import { world } from "@minecraft/server";
import { NS, J, roda, tenta, cada, jogadores, aviso, conta, mao, r, sobe } from "../nucleo/base.js";
import { bau } from "../nucleo/mundo.js";
import { part, som, tira } from "../nucleo/fx.js";
import { capanga } from "./chefes.js";
const ID = NS + "mapa_tesouro", ALVO = NS + "alvo", SETAS = ["↑", "↗", "→", "↘", "↓", "↙", "←", "↖"], marcas = new Map();
const poe = (p, i) => p.getComponent("minecraft:equippable").setEquipment("Mainhand", i);
export function le(p, i) {
  if (!p.dimension.id.includes("overworld")) return aviso(p, "§cA bússola do mapa só funciona na superfície do mundo"); if (i.getDynamicProperty(ALVO)) return aviso(p, "§eSegure o mapa e siga a seta");
  const a = r(Math.PI * 2), d = r(140, 320), x = Math.floor(p.location.x + Math.cos(a) * d), z = Math.floor(p.location.z + Math.sin(a) * d); i.setDynamicProperty(ALVO, JSON.stringify([x, z])); i.setLore([`§7O X fica perto de ${x}, ${z}`]); poe(p, i); som(p.dimension, "pirata_mapa", p.location, 0.9); conta(p, `O X está a §e${Math.round(d)} blocos§r daqui, perto de §e${x}, ${z}§r.`);
}
cada(10, "mapa", (t) => {
  for (const p of jogadores()) {
    const i = mao(p); if (i?.typeId !== ID) continue; const s = tenta(() => i.getDynamicProperty(ALVO)); if (!s) { aviso(p, "§eToque para ler o mapa"); continue; } if (!p.dimension.id.includes("overworld")) continue; const [x, z, y] = JSON.parse(s), l = p.location, d = Math.hypot(x - l.x, z - l.z);
    const g = (Math.atan2(-(x - l.x), z - l.z) * 180 / Math.PI - p.getRotation().y + 720) % 360; aviso(p, d < 7 ? "§6X marca o lugar! §eCave aqui" : `§6Tesouro ${SETAS[Math.round(g / 45) % 8]} §f${Math.round(d)} blocos`); if (d > 40 || !tenta(() => p.dimension.isChunkLoaded({ x, y: 64, z }), false)) continue;
    if (y === undefined) { let q = null, k = 0; for (; k < 24 && !q; k++) q = bau(p.dimension, x + (k ? Math.round(r(-12, 12)) : 0), z + (k ? Math.round(r(-12, 12)) : 0), true); if (!q) { i.setDynamicProperty(ALVO, undefined); i.setLore([]); poe(p, i); conta(p, "O mar levou esse tesouro. Leia o mapa de novo: aparece outro lugar."); continue; } i.setDynamicProperty(ALVO, JSON.stringify([q.x, q.z, q.y])); poe(p, i); for (let n = 0; n < 3; n++) capanga(p.dimension, { x: q.x + r(-5, 5), y: q.y + 4, z: q.z + r(-5, 5) }); continue; }
    const m = marcas.get(p.id); if (!m?.isValid && d < 32) marcas.set(p.id, xis(p.dimension, { x: x + 0.5, y: y + 3.02, z: z + 0.5 })); if (t % 20 < 10) part(p.dimension, "sobe", { x: x + 0.5, y: y + 3, z: z + 0.5 }, "ouro", 5, 0.5);
    if (d < 5 && tenta(() => p.dimension.getBlock({ x, y, z })?.typeId) !== "minecraft:chest") { poe(p, undefined); tira(m); marcas.delete(p.id); }
  }
});
const xs = new Map(); function xis(dim, pos) { const e = dim.spawnEntity(NS + "xis", pos, { initialPersistence: false }); e.setProperty(NS + "vida", 99999); xs.set(e.id, e); return e; }
cada(40, "xis", () => { const uso = new Set([...marcas.values()].map((e) => e?.id)), on = jogadores(); for (const [id] of marcas) if (!on.some((p) => p.id === id && mao(p)?.typeId === ID)) { tenta(() => marcas.get(id).remove()); marcas.delete(id); } for (const [id, e] of xs) if (!uso.has(id) || !e.isValid) { tenta(() => e.remove()); xs.delete(id); } });
world.afterEvents.entityLoad.subscribe(({ entity: e }) => tenta(() => { if (e.typeId === NS + "xis" && !xs.has(e.id)) e.remove(); }));
// achar o baú: som, brilho e recompensa de quem cavou
export function abriu(b, p) { if (b.typeId !== "minecraft:chest") return; const i = p.getComponent("minecraft:inventory").container; for (let k = 0; k < i.size; k++) { const it = i.getItem(k); if (it?.typeId !== ID) continue; const a = JSON.parse(it.getDynamicProperty(ALVO) ?? "[]"); if (a[0] !== b.x || a[1] !== b.z || a[2] !== b.y) continue; i.setItem(k, undefined); som(p.dimension, "pirata_bau", p.location, 1); part(p.dimension, "sobe", sobe(b.center(), 0.5), "ouro", 20, 0.8); p.onScreenDisplay.setTitle("§6Tesouro!", { fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 10 }); J(p).d.b += 300; J(p).sujo = true; return; } }
world.afterEvents.playerInteractWithBlock.subscribe(({ block: b, player: p }) => roda("abrir tesouro", () => abriu(b, p)));
world.afterEvents.itemUse.subscribe(({ itemStack: i, source: p }) => { if (i?.typeId === ID) roda("ler mapa", () => le(p, i)); });
