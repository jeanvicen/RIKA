// Haki: Armamento (acerta Logia e bate mais), Observação (esquiva e sente) e Rei (derruba fracos). Sobe treinando.
import { world, system, ItemStack, EquipmentSlot } from "@minecraft/server";
import { NS, J, roda, tenta, agora, cada, jogadores, aviso, suja, ef, r, menos, plano, dist, sobe, vivo } from "./base.js";
import { ouvintes, perto, prende, empurra, familia, fere } from "./dano.js";
import { extra, multDe } from "./golpes.js";
import { part, som, gesto } from "./fx.js";
export const nivel = (x) => Math.min(50, Math.floor(Math.sqrt(x / 10)));
export const hk = (p) => { const h = J(p).d.h; return { a: nivel(h.a), o: nivel(h.o), r: nivel(h.r) }; };
export const TREINO = { a: "Bata em qualquer coisa viva.", o: "Apanhe e sobreviva. Esquivar treina ainda mais.", r: "Armamento 8 e Observação 8 despertam. Depois, use." };
const NOMES = { a: "Armamento", o: "Observação", r: "Rei" };
export function treina(p, q, n) { const j = J(p), a = nivel(j.d.h[q]); j.d.h[q] += n; const b = nivel(j.d.h[q]); suja(p); if (b > a) { som(p.dimension, "nivel", p.location, 0.5, 0.8); tenta(() => p.sendMessage(`§9Haki ${q === "r" ? "do" : q === "o" ? "da" : "do"} ${NOMES[q]} ${b}§r${a === 0 ? " · despertou!" : ""}`)); if (q !== "r" && a < 8 && temRei(p) && j.d.h.r === 0) { j.d.h.r = 10; tenta(() => p.sendMessage("§4O Haki do Rei despertou em você.")); } } }
export const temRei = (p) => { const h = hk(p); return h.r > 0 || h.a >= 8 && h.o >= 8; };
const MAO2 = EquipmentSlot.Offhand, BR = NS + "haki_bracos";
function bracos(p, liga) { const e = p.getComponent("minecraft:equippable"), it = e.getEquipment(MAO2); if (liga && !it) { const i = new ItemStack(BR, 1); i.lockMode = "slot"; e.setEquipment(MAO2, i); } else if (!liga && it?.typeId === BR) e.setEquipment(MAO2, undefined); }
export function alterna(p, q) {
  const j = J(p), h = hk(p), campo = q === "a" ? "ha" : "ho"; if (!h[q]) return aviso(p, `§c${NOMES[q]} ainda não despertou. §7${TREINO[q]}`); if (!j.d[campo] && j.gas < 10) return aviso(p, "§cHaki esgotado, respire um pouco");
  j.d[campo] = !j.d[campo]; suja(p); const k = q === "a" ? "haki_armamento" : "haki_observacao"; if (q === "a") bracos(p, j.d.ha); if (j.d[campo]) { gesto(p, k); som(p.dimension, k, p.location, 0.9); part(p.dimension, "faisca", sobe(p.location, 1), "haki", 10, 0.6); } aviso(p, `§9${NOMES[q]} ${j.d[campo] ? "ligado" : "desligado"}`);
}
// golpe de mão: mais dano com a forma e com o Armamento
ouvintes.melee.push((p, e, d) => { const j = J(p), h = nivel(j.d.h.a), on = j.d.ha && j.gas > 0; system.run(() => roda("treino", () => { if (!p.isValid) return; const t = agora(); if (t - (j.treinoA ?? -99) >= 9) { j.treinoA = t; treina(p, "a", on ? 2 : 1); } if (on && e.isValid) part(p.dimension, "raiozinho", sobe(e.location, 1), "haki", 3, 0.3); })); return d * (j.forma?.dano ?? 1) * (on ? 1.15 + h * 0.02 : 1); });
// Observação: esquiva gastando fôlego
ouvintes.sofreu.push((ev, p, a, proj, pw) => {
  const j = J(p), h = nivel(j.d.h.o), t = agora(); if (j.d.ho && h && j.gas >= 10 && Math.random() < 0.22 + h * 0.011 && !(pw && pw.op?.certeiro)) {
    j.gas -= 10; system.run(() => roda("esquiva", () => { if (!p.isValid) return; const v = a?.isValid ? plano(menos(p.location, a.location)) : { x: 1, y: 0, z: 0 }, s = Math.random() < 0.5 ? 1 : -1; p.applyKnockback({ x: -v.z * s * 0.9 + v.x * 0.2, z: v.x * s * 0.9 + v.z * 0.2 }, 0.12); gesto(p, "haki_esquiva"); som(p.dimension, "haki_esquiva", p.location, 0.7, r(0.9, 1.1)); part(p.dimension, "linha", sobe(p.location, 1), "haki", 6, 0.8); treina(p, "o", 3); })); return true;
  }
  if (a && t - (j.treinoO ?? -99) >= 9) { j.treinoO = t; system.run(() => roda("treino", () => { if (p.isValid) treina(p, "o", 2); })); } return false;
});
export function rei(p) {
  if (!temRei(p)) return aviso(p, `§cO Haki do Rei ainda dorme. §7${TREINO.r}`); const h = hk(p), m = extra(p, "haki_rei", 1, "sangue", (_, c) => {
    const raio = 12 + h.r * 0.2, teto = 40 + h.r * 3; c.peca("anel", c.pes, { escala: raio, vida: 1, cor: "sangue" }); c.peca("anel", c.pes, { escala: raio * 0.6, vida: 1.4, cor: "haki" }); c.durante(12, 3, (i) => { c.part("raiozinho", sobe(c.pes, 1 + i * 0.4), 8, 2 + i * 2, "haki"); c.part("onda", sobe(c.pes, 0.2), 1, 4 + i * 3, "sangue"); });
    for (const e of perto(p, c.pes, raio)) { const d = plano(menos(e.location, c.pes)), v = e.getComponent("minecraft:health"), fraco = v.effectiveMax <= teto && !familia(e, "frutasnj_chefe"); if (fraco) { c.fere(e, 6, { sem: true, certeiro: true }); prende(e, 5 + h.r * 0.08, "haki"); ef(e, "blindness", 100); } else { empurra(e, { x: d.x * 1.4, z: d.z * 1.4 }, 0.3); ef(e, "weakness", 100, 0); ef(e, "slowness", 60, 1); } }
    treina(p, "r", 12);
  }); if (m.trim()) aviso(p, "§c" + m);
}
cada(20, "haki", (t) => { for (const p of jogadores()) { const j = J(p), d = j.d, e = p.getComponent("minecraft:equippable"); const g = (d.ha ? 1.4 : 0) + (d.ho ? 1.2 : 0), antes = j.gas; j.gas = Math.max(0, Math.min(100, j.gas + (g ? -g : 4))); if (g && j.gas <= 0) { d.ha = d.ho = false; suja(p); bracos(p, false); aviso(p, "§cO Haki acabou"); som(p.dimension, "nega", p.location, 0.6); } if (d.ha && !e.getEquipment(MAO2)) bracos(p, true); else if (!d.ha && e.getEquipment(MAO2)?.typeId === BR) bracos(p, false);
  if (d.ho && t % 40 < 20) { let n = 0; for (const a of perto(p, p.location, 20 + nivel(d.h.o) * 0.4)) { if (n++ > 7) break; tenta(() => p.spawnParticle("minecraft:villager_angry", sobe(a.location, 2.1))); } } } });
