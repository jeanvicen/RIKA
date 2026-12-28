// Rivais: encontros frequentes, golpes proprios e recompensa em estilhacos.
import { world, ItemStack } from "@minecraft/server";
import { V, rnd, tenta, vivo, forma, som, part, fx, estouro, cfgMundo, depois, centro, treme } from "./base.js";
import { est, todos, agora, temItem, RACA } from "./estado.js";
import { golpeia, aoApagarRival } from "./golpes.js";
export const FREQ = [["Nunca", 0], ["Raramente", 12000], ["Às vezes", 6000], ["Direto", 2400], ["Sem descanso", 900]];
const T = ["errante", "duelista", "colosso", "devorador"];
const PF = { "nja:errante": { f: "ferrugem", m: .8, g: [["rajada", { n: 3, d: 5 }], ["investida", { d: 7, c: 10 }]], c: .15, t: 70 }, "nja:duelista": { f: "cometa", m: .7, g: [["corte", { n: 3, d: 9 }], ["investida", { d: 12, c: 20 }], ["rajada", { n: 7, d: 7 }], ["raio", { d: 16, c: 28, l: .7 }]], c: .45, t: 48 }, "nja:colosso": { f: "basalto", m: .75, g: [["espinhos", { n: 11, d: 15 }], ["mao", { d: 20, r: 5 }], ["pulso", { d: 10, r: 9, n: 2 }]], c: .7, t: 64 }, "nja:devorador": { f: "buraconegro", m: 1.1, g: [["vortice", { d: 5, r: 13, t: 60, fim: 20 }], ["meteoro", { n: 5, d: 18, r: 3, s: 1.3 }], ["raio", { d: 32, c: 44, l: 1.6 }], ["nova", { d: 24, r: 10 }], ["corte", { n: 5, d: 12 }]], c: 1, t: 50 } };
export function surge(p, tipo) {
  const a = rnd(0, 6.3), q = 14, l = { x: p.location.x + Math.cos(a) * q, y: p.location.y, z: p.location.z + Math.sin(a) * q }, dim = p.dimension; let y; for (let k = 8; k > -14; k--) { const b = tenta(() => dim.getBlock({ x: l.x, y: l.y + k, z: l.z })), c = b && tenta(() => b.above()), d = c && tenta(() => c.above()); if (b && !b.isAir && !b.isLiquid && c?.isAir && d?.isAir) { y = b.y + 1; break; } }
  if (y === undefined) return false; l.y = y; const f = forma(PF["nja:" + tipo].f); som(dim, "carga", l, 1.4, 1.3); const pil = fx(dim, "pilar", f.cor, l, { tam: .5, giro: 260, vida: 34 }); pil.tam(tipo === "devorador" ? 5 : 2.4);
  depois(24, () => { const e = dim.spawnEntity("nja:" + tipo, l); estouro(dim, V.add(l, { x: 0, y: 1, z: 0 }), f, 5, true); som(dim, tipo === "devorador" ? "grito3" : "grito1", l, 1.6, tipo === "devorador" ? .7 : 1); treme(dim, l, 30, .6, .5); e.nameTag = { errante: "§6Errante de Ferrugem", duelista: "§cDuelista do Cometa", colosso: "§8Colosso de Basalto", devorador: "§5Nhar, o Devora-Auroras" }[tipo]; }); return true;
}
export function desafia(p, i) { if (!surge(p, T[i])) p.sendMessage("§7Sem espaço aqui para um duelo. Vá para um lugar mais aberto."); else tenta(() => p.onScreenDisplay.setTitle("§l§4DUELO", { subtitle: "§7Alguém respondeu ao chamado", fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 10 })); }
const visto = new Map();
export function tickEncontros() { // a cada 5 s
  const fr = FREQ[cfgMundo().rivais ?? 2]?.[1] ?? 0; if (!fr || world.getDifficulty() === "Peaceful") return;
  for (const p of todos()) { const s = est(p); if (!s.raca || !s.vestido || ["Creative", "Spectator"].includes(tenta(() => p.getGameMode(), ""))) continue; const t = visto.get(p.id); if (t === undefined) { visto.set(p.id, agora() + fr * rnd(.5, 1.1)); continue; } if (agora() < t) continue; visto.set(p.id, agora() + fr * rnd(.7, 1.3)); if (p.dimension.getEntities({ location: p.location, maxDistance: 64, families: ["nja_rival"] }).length >= 3) continue; const n = s.raca === "kharun" ? forma(s.forma).cor : 18, r = Math.random(); surge(p, n > 17 && r < .16 ? "devorador" : n > 9 && r < .42 ? "colosso" : n > 3 && r < .75 ? "duelista" : "errante"); }
}
const prox = new Map();
export function tickRivais() { // a cada 10 ticks
  const ja = new Set(); for (const p of todos()) for (const e of tenta(() => p.dimension.getEntities({ location: p.location, maxDistance: 48, families: ["nja_rival"] }), [])) {
    if (ja.has(e.id)) continue; ja.add(e.id); const P = PF[e.typeId]; if (!P) continue; const n = prox.get(e.id) ?? agora() + 30; if (!prox.has(e.id)) prox.set(e.id, n); if (agora() < n) continue; const a = tenta(() => e.target) ?? p; if (!vivo(a) || a.id === e.id || est(p).ocupado > agora()) continue; if (a.typeId === "minecraft:player" && ["Creative", "Spectator"].includes(a.getGameMode())) continue;
    const d = V.dist(a.location, e.location); if (d > 40) continue; prox.set(e.id, agora() + P.t * rnd(.8, 1.4)); const [arq, pr] = P.g[Math.floor(Math.random() * P.g.length)], f = forma(P.f); part(e.dimension, "sumir", centro(e), f.a1, { n: 14, r: 1.4, v: 4 }); som(e.dimension, "kiai", e.location, 1, e.typeId === "nja:colosso" || e.typeId === "nja:devorador" ? .65 : 1);
    depois(9, () => { if (vivo(e) && vivo(a)) golpeia({ e, f, g: { id: "r", arq, p: pr }, m: P.m, alvo: a, dirFixa: () => V.norm(V.sub(centro(a), centro(e))) }); });
  } if (prox.size > 80) for (const k of prox.keys()) if (!ja.has(k)) prox.delete(k);
}
export function premio(e, quem) { const P = PF[e.typeId]; if (!P) return; const l = e.location, dim = e.dimension, f = forma(P.f); prox.delete(e.id); estouro(dim, l, f, 5, true); som(dim, "explosao", l, 1.6, .9); const p = quem?.typeId === "minecraft:player" ? quem : todos().find((x) => x.dimension.id === dim.id && V.dist(x.location, l) < 48); for (let i = 0; i < (e.typeId === "nja:devorador" ? 3 : 1); i++) if (Math.random() < P.c) { const falta = p ? faltam(p) : [], n = falta.length ? falta[(Math.floor(Math.random() * falta.length) + i) % falta.length] : 1 + Math.floor(Math.random() * 9); tenta(() => dim.spawnItem(new ItemStack("nja:estilhaco" + n, 1), V.add(l, { x: 0, y: .6, z: 0 }))); } }
export const faltam = (p) => [1, 2, 3, 4, 5, 6, 7, 8, 9].filter((n) => temItem(p, "nja:estilhaco" + n) < 0);
aoApagarRival.f = premio; void RACA;
