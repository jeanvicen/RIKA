// O dono do chapéu: kunais que saem da aba, ursos, fôlego de corrida e o enxerto de sakura.
import { system } from "@minecraft/server";
import { N, est, cada, jogadores, desperto, proprio, cfg, setCfg, fx, som, soma, sub, norm, dist, acima, peito, veste, vestir, item, ef, aviso, ameacas, ameaca, perto, roda, depois, esfera, inv, dar, sorte } from "./nucleo.js";
import { acao } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";
import { invocar } from "./servos.js";
import { CURA_MEMBRO } from "./forja.js";
const livre = (p) => { const s = est(p); return desperto(p) && !s.forma && !s.fora && !s.gigante; };
// correndo ele dispara
cada(4, () => { for (const p of jogadores()) { if (!livre(p) || !p.isSprinting) continue; ef(p, "speed", 0.8, 1); if (system.currentTick % 8 === 0) fx(p.dimension, "fagulha_rosa", acima(p.location, 0.3)); } }, "corrida do mestre");

// ---------- kunai do chapéu ----------
export const comKunai = (p) => cfg(p, "kunai", true) !== false, deChapeu = (p) => /^njkatana:chapeu(_costas)?$/.test(veste(p, "Head")?.typeId ?? "");
function soltar(p, alvo, v) { const s = est(p), o = acima(roda(p.location, 0.75, (s.kunaiN = (s.kunaiN ?? 0) + 2.1)), 2.05); atirar(p, { de: o, dir: sub(v, o), alvo, curva: 0.45, modelo: "kunai", escala: 1, vel: 1.6, vida: 22, dano: 9, raio: 1.3, trilha: "fagulha_rosa", joga: 0.35 }); fx(p.dimension, "clarao_rosa", o); som(p.dimension, "item.trident.throw", o, 1.9, 0.6); }
cada(4, () => { const t = system.currentTick; for (const p of jogadores()) { const s = est(p); if (!livre(p) || !comKunai(p) || !deChapeu(p)) continue;
  // flecha chegando: a kunai encontra ela no ar
  if (t >= (s.kunaiFlecha ?? 0)) { const q = perto(p.dimension, acima(p.location, 1), 7).find((e) => { const c = e.getComponent("minecraft:projectile"); if (!c || c.owner?.id === p.id || e.typeId.startsWith(N)) return false; const w = e.getVelocity(), l = sub(peito(p), e.location); return Math.hypot(w.x, w.y, w.z) > 0.15 && w.x * l.x + w.y * l.y + w.z * l.z > 0; }); if (q) { s.kunaiFlecha = t + 6; const v = { ...q.location }, o = acima(p.location, 2.05); q.remove(); atirar(p, { de: o, dir: sub(v, o), modelo: "kunai", escala: 1, vel: 2, vida: 4, dano: 0, trilha: "fagulha_rosa", fim: () => {} }); fx(p.dimension, "clarao_rosa", v); fx(p.dimension, "fagulha_rosa", v); som(p.dimension, "random.anvil_land", v, 2, 0.5); } }
  if (t < (s.kunaiEm ?? 0)) continue; const a = ameacas(p, p.location, 8)[0]; if (!a || !ameaca(p, a)) { s.kunaiEm = t + 10; continue; } s.kunaiEm = t + 40; soltar(p, a, peito(a)); if (dist(a.location, p.location) < 4) depois(4, () => p.isValid && a.isValid && soltar(p, a, peito(a))); } }, "kunai do chapéu");
poder("Proteção", "kunai", "Kunai do Chapéu", "Fica ligada: o chapéu solta kunais em quem chega perto e derruba flecha no ar", "kunai", (p) => { const q = !comKunai(p); setCfg(p, "kunai", q); if (q && deChapeu(p)) { acao(p, "ajeitar_chapeu"); for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.283; depois(i, () => p.isValid && atirar(p, { de: acima(roda(p.location, 0.8, a), 2), dir: { x: Math.cos(a), y: 0.05, z: Math.sin(a) }, modelo: "kunai", escala: 1, vel: 1.3, vida: 10, dano: 9, raio: 1.3, trilha: "fagulha_rosa" })); } } aviso(p, q ? "§dO chapéu está de olho" : "§7As kunais descansam"); }, 10);

// ---------- ursos ----------
const URSOS = [["pardo", "Urso-Pardo", "Pelo dourado, pancada de derrubar porta"], ["negro", "Urso-Negro", "Mais rápido, peito em meia-lua"], ["polar", "Urso-Polar", "O maior deles, gelo no fôlego"], ["sakura", "Urso da Cerejeira", "Flores no pelo, protege só você"]];
URSOS.forEach(([k, nome, desc], i) => poder("Servos", "urso_" + k, nome, desc + "; dá para montar", "urso_" + k, (p) => invocar(p, "urso", 1, (e) => { e.setProperty(N + "cor", i); e.setProperty(N + "escala", [1.05, 0.95, 1.25, 1.15][i]); som(p.dimension, "mob.polarbear.warning", e.location, 0.8, 1.4); }), 14));
poder("Servos", "urso_familia", "Família de Ursos", "Os quatro de uma vez, cada um de um lado", "urso_pardo", (p) => invocar(p, "urso", 4, (e, i) => { e.setProperty(N + "cor", i % 4); e.setProperty(N + "escala", [1.05, 0.95, 1.25, 1.15][i % 4]); som(p.dimension, "mob.polarbear.warning", e.location, 0.7 + i * 0.1, 1.2); }), 40);
poder("Proteção", "enxerto", "Enxerto de Sakura", "Pétalas refazem o braço ou a perna que cortaram", "petala", (p) => { acao(p, "respira"); esfera(p.dimension, acima(p.location, 1), 3, 0.3, { qtd: 70, tempo: 0.9 }); depois(14, () => p.isValid && CURA_MEMBRO.f(p)); }, 100);

// ---------- quem veste o chapéu recebe tudo ----------
/** roupa preta de flores nos espaços vazios e a katana na mochila */
export function vestirMestre(p) {
  if (!proprio(p)) return; for (const [slot, id] of [["Chest", "roupa_noite"], ["Legs", "hakama_noite"], ["Feet", "tabi_noite"]]) { const a = veste(p, slot); if (a?.typeId === N + id) continue; if (a) { vestir(p, slot); dar(p, a); } vestir(p, slot, item(id)); } setCfg(p, "forjou", true); const c = inv(p); let tem = false; for (let i = 0; i < c.size; i++) if (/^njkatana:espada_sakura/.test(c.getItem(i)?.typeId ?? "")) tem = true; if (!tem) dar(p, item("espada_sakura")); esfera(p.dimension, acima(p.location, 1), 2.6, 0.3, { qtd: 60, tempo: 0.7 });
}
export { soma, norm, sorte };
