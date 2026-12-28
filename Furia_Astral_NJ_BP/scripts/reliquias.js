// Os 9 Estilhacos de Aurora, a bussola e a capsula.
import { world, ItemStack } from "@minecraft/server";
import { NS, V, rnd, tenta, som, part, forma } from "./base.js";
import { est, devolve, tiraItem, todos, naMao, agora } from "./estado.js";
import { faltam } from "./rivais.js";
import { chamaBaleia } from "./cenas.js";
import { pergunta } from "./desejos.js";
const le = (p) => tenta(() => JSON.parse(p.getDynamicProperty(NS + "rastro") ?? "null")), grava = (p, v) => p.setDynamicProperty(NS + "rastro", v ? JSON.stringify(v) : undefined);
export function usaBussola(p) {
  if (p.dimension.id !== "minecraft:overworld") return p.sendMessage("§7A agulha gira à toa. Os estilhaços só caem no mundo da superfície."); const f = faltam(p); if (!f.length) return p.sendMessage("§bVocê já tem os nove! §7Use a Cápsula das Auroras num lugar aberto."); let r = le(p);
  if (!r || !f.includes(r.n)) { const a = rnd(0, 6.3), q = rnd(110, 260); r = { n: f[Math.floor(Math.random() * f.length)], x: Math.round(p.location.x + Math.cos(a) * q), z: Math.round(p.location.z + Math.sin(a) * q) }; grava(p, r); }
  som(p.dimension, "estilhaco", p.location, 1); const v = { x: r.x - p.location.x, y: 0, z: r.z - p.location.z }, d = Math.round(Math.hypot(v.x, v.z)), u = V.norm(v); for (let i = 1; i < 9; i++) part(p.dimension, "brilho", V.add(V.add(p.location, { x: 0, y: 1.2, z: 0 }), u, i * 1.2), forma("aurora").a1, { n: 3, r: .1, v: .1 }); p.sendMessage(`§bEstilhaço ${r.n}/9: §f${d} blocos §7(${r.x}, ${r.z}). Segure a bússola para ver o caminho.`);
}
export function tickReliquias() { // a cada 10 ticks
  for (const p of todos()) {
    if (p.dimension.id !== "minecraft:overworld") continue; const r = le(p); if (!r) continue; const d = Math.hypot(r.x - p.location.x, r.z - p.location.z);
    if (naMao(p) === "nja:bussola" && !(est(p).ocupado > agora())) { const a = V.ang({ x: r.x - p.location.x, y: 0, z: r.z - p.location.z }).yaw - p.getRotation().y, k = ((Math.round(a / 45) % 8) + 8) % 8; tenta(() => p.onScreenDisplay.setActionBar(`§bEstilhaço ${r.n}  §f${["↑ em frente", "↗ à direita", "→ à direita", "↘ atrás", "↓ atrás", "↙ atrás", "← à esquerda", "↖ à esquerda"][k]}  §7${Math.round(d)} m`)); }
    if (d > 40) continue; const t = tenta(() => p.dimension.getTopmostBlock({ x: r.x, z: r.z })); if (!t) continue; const l = { x: r.x + .5, y: t.y + 1.2, z: r.z + .5 };
    let e = tenta(() => p.dimension.getEntities({ type: "nja:estilhaco", location: l, maxDistance: 5 })[0]); if (!e) { e = tenta(() => p.dimension.spawnEntity("nja:estilhaco", l)); tenta(() => e.setProperty("nja:num", r.n)); som(p.dimension, "sino", l, 1.4, 1.3); } if (!e) continue; part(p.dimension, "subida", l, forma("aurora").a1, { n: 10, r: .5, v: 9 }); part(p.dimension, "brilho", l, forma("aurora").a2, { n: 4, r: 1, v: .5 });
    if (V.dist(p.location, l) < 2.8) { tenta(() => e.remove()); grava(p, null); devolve(p, new ItemStack("nja:estilhaco" + r.n, 1)); som(p.dimension, "estilhaco", l, 1.4, 1.2); part(p.dimension, "fagulha", l, forma("aurora").a1, { n: 40, r: .4, v: 6 }); const q = faltam(p).length; tenta(() => p.onScreenDisplay.setTitle(`§b${9 - q}/9`, { subtitle: q ? "§7estilhaços de aurora" : "§fAbra a cápsula num lugar aberto", fadeInDuration: 2, stayDuration: 34, fadeOutDuration: 10 })); }
  }
}
export function usaCapsula(p) {
  const f = faltam(p); if (f.length) return p.sendMessage(`§bFaltam ${f.length}: §7estilhaços ${f.join(", ")}. A Bússola de Aurora mostra o caminho; rivais também carregam.`); const s = est(p); if (s.ocupado > agora()) return; const c = tenta(() => p.dimension.getBlockFromRay(p.getHeadLocation(), { x: 0, y: 1, z: 0 }, { maxDistance: 24, includePassableBlocks: false })); if (c) return p.sendMessage("§7Precisa de céu aberto. Cethyr é grande."); if (p.dimension.getEntities({ type: "nja:baleia" }).length) return p.sendMessage("§7Cethyr já está ouvindo outra pessoa.");
  for (let n = 1; n <= 9; n++) tiraUm(p, "nja:estilhaco" + n); s.voo = false; chamaBaleia(p, async () => { const r = await pergunta(p); if (!r) for (let n = 1; n <= 9; n++) devolve(p, new ItemStack("nja:estilhaco" + n, 1)); return r; });
}
function tiraUm(p, id) { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) { const t = c.getItem(i); if (t?.typeId === id) { c.setItem(i, undefined); return; } } void tiraItem; void world; }
