// LEVANTE-SE: junta os corpos, espera a calma e ergue as sombras.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { N, tentar, agora, jogadores, dist, alto, vivo, part, som, somDe, treme, peca, gesto, espera, aviso } from "./base.js";
import { dados, guarda, nome, mobDe, salva } from "./arsenal.js";
import { SOMBRAS } from "./dados.js";
import { campo, nasce, afunda, abate, quem } from "./sombras.js";
import { coroado } from "./coroados.js";
import { ganhaXp } from "./sistema.js";
const corpos = new Map(), briga = new Map(), janela = new Set(); export const credito = new Map();   // alvo arremessado -> dono
export const naBriga = (p) => agora() - (briga.get(p.id) ?? -999) < 60;
const IGUAL = { villager: "villager_v2", zombie_villager: "zombie_villager_v2", evoker: "evocation_illager", zombified_piglin: "zombie_pigman" };
const FORA = ["inanimate", "monarca_sombra", "monarca_visual", "boat", "minecart"], SEM = new Set(["minecraft:armor_stand", "minecraft:npc", "minecraft:item", "minecraft:xp_orb", "minecraft:ender_crystal", "minecraft:arrow", "minecraft:painting", "minecraft:agent"]);
export function chaveDe(e) {
  const t = e.typeId; if (t === "minecraft:player") return "soldado|" + limpa(e.name); if (SEM.has(t)) return undefined;
  if (t.startsWith("minecraft:")) { const i = t.slice(10), k = IGUAL[i] ?? i; if (SOMBRAS[k]) return k; }
  const f = e.getComponent("minecraft:type_family"); if (f && FORA.some((x) => f.hasTypeFamily(x))) return undefined;
  return "soldado|" + limpa(e.nameTag || t.split(":")[1].replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase()));
}
const limpa = (s) => s.replace(/§./g, "").replace(/[|#\n\r]/g, " ").trim().slice(0, 24) || "Sem nome";
world.afterEvents.entityHurt.subscribe((ev) => { const t = agora(), a = ev.damageSource.damagingEntity; if (ev.hurtEntity.typeId === "minecraft:player" && a) briga.set(ev.hurtEntity.id, t); if (a?.typeId === "minecraft:player") briga.set(a.id, t); });
world.afterEvents.entityDie.subscribe((ev) => {
  const m = ev.deadEntity; if (campo.has(m.id)) return; const a = quem(ev.damageSource), s = a && campo.get(a.id); if (s) { if (s.e.isValid) abate(s, m); return; }
  const c = credito.get(m.id), p = a?.typeId === "minecraft:player" ? a : c && c.ate > agora() ? world.getEntity(c.id) : undefined; credito.delete(m.id);
  if (!p?.isValid || p.id === m.id || !coroado(p)) return; const chave = chaveDe(m); if (!chave) return;
  ganhaXp(p, 5 + Math.ceil((m.getComponent("minecraft:health")?.effectiveMax ?? 20) / 4)); dados(p).k++; salva(p); const l = corpos.get(p.id) ?? [];
  l.push({ chave, loc: { ...m.location }, dim: m.dimension.id, t: agora() }); if (l.length > 64) l.shift(); corpos.set(p.id, l); briga.set(p.id, agora());
});
const RITMO = 7;
export function levanta(p, l) {
  if (!l.length) return; for (const c of l) guarda(p, c.chave); gesto(p, "ergue"); somDe(p, "levante"); treme(p, 0.16, 1);
  const perto = l.filter((c) => c.dim === p.dimension.id && dist(c.loc, p.location) < 48).slice(0, 8);
  perto.forEach((c, i) => espera(4 + i * RITMO, () => {
    if (!p.isValid || p.dimension.id !== c.dim) return; const d = p.dimension, e = Math.max(1.1, SOMBRAS[mobDe(c.chave)][5] * 1.3);
    peca(d, "fx_fenda", c.loc, { escala: e, vida: 4.4 }); peca(d, "fx_maos", c.loc, { escala: e, vida: 2.2 }); part(d, "nuvem", c.loc, { n: 9, raio: e }); part(d, "anel", c.loc, { raio: 4 }); part(d, "alma", c.loc, { n: 6, raio: e * 0.7 });
    espera(14, () => { if (!p.isValid || p.dimension.id !== c.dim) return; const s = nasce(p, c.chave, 0, c.loc, { cena: true }); treme(p, 0.5, 0.45); part(d, "clarao", alto(c.loc, 1), { raio: 2.4 }); part(d, "estilhaco", alto(c.loc, 0.6), { n: 18, raio: 1.2 }); if (!s) return;
      espera(44, () => tentar(() => { if (s.e.isValid) { s.e.playAnimation(`animation.monarca.${mobDe(c.chave)}.ruge`, { controller: "monarca_golpe", blendOutTime: 0.2 }); part(d, "runa", c.loc, { n: 8, raio: 1 }); } })); espera(84, () => afunda(s)); });
  }));
  const r = new Map(); for (const c of l) r.set(c.chave, (r.get(c.chave) ?? 0) + 1); p.sendMessage("§5◆ §dNo Arsenal: §f" + [...r].map(([c, n]) => `${nome(c)}${n > 1 ? " x" + n : ""}`).join("§7, §f"));
}
async function abre(p) {
  const l = corpos.get(p.id) ?? []; if (!l.length || janela.has(p.id)) return; janela.add(p.id); const n = l.length, r = new Map(); for (const c of l) r.set(c.chave, (r.get(c.chave) ?? 0) + 1);
  try {
    const f = new ActionFormData().title("§5LEVANTE-SE").body("§7Os caídos ouvem a sua voz.\n\n" + [...r].slice(0, 14).map(([c, q]) => `§5◆ §f${nome(c)}${q > 1 ? ` §dx${q}` : ""}`).join("\n") + (r.size > 14 ? `\n§7e mais ${r.size - 14} tipos` : "") + "\n").button(n > 1 ? `§lLevantar todos (${n})` : "§lLEVANTE-SE", "textures/monarca/menu/levante").button("Deixar partir", "textures/monarca/menu/voltar");
    const q = await f.show(p); if (q.canceled && q.cancelationReason === "UserBusy") return; corpos.set(p.id, (corpos.get(p.id) ?? []).slice(n)); if (q.selection === 0 && p.isValid && coroado(p)) levanta(p, l.slice(0, n));
  } catch (x) { if (p.isValid) console.warn("[Monarca] levante: " + x); } finally { system.runTimeout(() => janela.delete(p.id), 20); }
}
system.runInterval(() => {
  for (const p of jogadores()) {
    const l = corpos.get(p.id); if (!l?.length) continue; if (!coroado(p)) { corpos.delete(p.id); continue; } if (!vivo(p)) continue; const modo = dados(p).cfg.modo;
    for (const c of l.slice(-12)) if (c.dim === p.dimension.id) tentar(() => { p.spawnParticle(N + "corpo", c.loc); });
    if (modo === 1) {
      const perto = (c) => c.dim === p.dimension.id && dist(c.loc, p.location) < 3; if (p.isSneaking && l.some(perto)) { const q = l.filter(perto); corpos.set(p.id, l.filter((c) => !perto(c))); levanta(p, q); } else { const q = l.filter((c) => agora() - c.t < 2400); corpos.set(p.id, q); if (q.some((c) => dist(c.loc, p.location) < 6)) aviso(p, "§dAgache sobre o corpo: §5LEVANTE-SE"); }
    } else if (!naBriga(p)) { if (modo === 2) { corpos.delete(p.id); levanta(p, l); } else abre(p); }
  }
}, 10);
world.afterEvents.playerLeave.subscribe(({ playerId: i }) => { corpos.delete(i); briga.delete(i); janela.delete(i); });
