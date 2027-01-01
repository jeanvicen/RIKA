// Sangue de Oni: bebeu, virou. Regenera, bate mais forte, levanta uma vez por minuto e ganha poderes de sangue.
import { world, system } from "@minecraft/server";
import { N, est, tentar, cada, depois, repetir, jogadores, cfg, setCfg, desperto, fx, som, soma, acima, roda, aviso, inv, veste, vestir, item, ef, vida, curar, esfera, muralha, subida, tremer, FORCA, corpoLuz } from "./nucleo.js";
import { acao } from "./passos.js";
import { HUMANO } from "./classes.js";
import { CURA_MEMBRO } from "./forja.js";
export const ehOni = (p) => cfg(p, "raca", "") === "oni";
FORCA.push((p) => (est(p).raca ? 1.35 : 1));
function darBola(p) { const c = inv(p); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === N + "orbe_oni") return; if (veste(p, "Offhand")?.typeId === N + "orbe_oni") return; const it = item("orbe_oni"); it.keepOnDeath = true; for (let i = 0; i < c.size; i++) if (!c.getItem(i)) return void c.setItem(i, it); }
export function virarOni(p) {
  const s = est(p), d = p.dimension; if (ehOni(p)) { curar(p, 20); return aviso(p, "§4O sangue só alimenta o que você já é"); } setCfg(p, "raca", "oni"); s.raca = "oni"; s.intocavel = system.currentTick + 90; ef(p, "slowness", 4, 4); ef(p, "darkness", 3); acao(p, "arranca"); som(d, "mob.warden.heartbeat", p.location, 0.6, 1.5); tremer(p, 0.4, 3);
  repetir(p, 14, 5, (i) => { const v = p.location; muralha(p.dimension, v, 3.2 - i * 0.2, { qtd: 40, tempo: 0.8, giro: 500, alto: 3, cor: "_carmesim" }); fx(p.dimension, "regenera", acima(v, 1)); fx(p.dimension, "sangue", acima(roda(v, 0.8, i), 1)); if (i % 3 === 0) som(p.dimension, "mob.warden.heartbeat", v, 0.7 + i * 0.05, 1.2); });
  depois(72, () => { if (!p.isValid) return; esfera(p.dimension, acima(p.location, 1), 0.3, 9, { qtd: 160, tempo: 1, cor: "_carmesim" }); subida(p.dimension, p.location, 3, { qtd: 80, tempo: 1.4, alto: 8, cor: "_carmesim" }); som(p.dimension, "mob.ravager.roar", p.location, 0.8, 1.5); tremer(p, 0.8, 0.6); acao(p, "rugido"); CURA_MEMBRO.f(p); curar(p, 100); if (!veste(p, "Head") && !desperto(p)) vestir(p, "Head", item("chifres")); darBola(p); p.onScreenDisplay.setTitle("§4Você virou um Oni", { subtitle: "§7O sangue lembra de tudo", fadeInDuration: 6, stayDuration: 50, fadeOutDuration: 16 }); p.sendMessage("§4Raça: Oni§r\n§7Você regenera vida e membros, enxerga no escuro, bate 35% mais forte e levanta de um golpe fatal uma vez por minuto.\n§7Com a §4Pérola de Sangue§7 na mão, §fagache 2 vezes§7 para escolher o poder."); });
}
HUMANO.f = (p) => { const s = est(p); setCfg(p, "raca", undefined); s.raca = undefined; s.renasce = 0; p.removeEffect("night_vision"); const c = inv(p); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === N + "orbe_oni") c.setItem(i); if (veste(p, "Head")?.typeId === N + "chifres") vestir(p, "Head"); if (veste(p, "Offhand")?.typeId === N + "orbe_oni") vestir(p, "Offhand"); corpoLuz(p, { qtd: 60, tempo: 1.2, sobe: 1.4, tam: 0.1 }); som(p.dimension, "beacon.deactivate", p.location, 1.4, 1); p.onScreenDisplay.setTitle(" ", { subtitle: "§fHumano outra vez", fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 12 }); };
world.afterEvents.itemStartUse.subscribe(({ source: p, itemStack: it }) => { if (it?.typeId === N + "sangue_oni") tentar(() => acao(p, "bebe"), "beber"); });
world.afterEvents.itemCompleteUse.subscribe(({ source: p, itemStack: it }) => { if (it?.typeId === N + "sangue_oni") tentar(() => virarOni(p), "virar oni"); });
cada(20, () => { const t = system.currentTick; for (const p of jogadores()) { const s = est(p); s.raca = ehOni(p) ? "oni" : undefined; if (!s.raca) continue; const h = vida(p); if (!h || h.currentValue <= 0) continue; ef(p, "night_vision", 14); if (t % 100 < 20) darBola(p);
  if (h.currentValue < h.effectiveMax) { curar(p, 1); if (t % 60 < 20) fx(p.dimension, "regenera", acima(p.location, 1)); }
  // levanta uma vez por minuto
  if (s.renasce === 0) { s.renasce = undefined; s.levantaEm = t + 1200; } if (t >= (s.levantaEm ?? 0) && !((s.renasce ?? 0) > t + 30)) s.renasce = t + 60; } }, "corpo de oni");
export { soma };
