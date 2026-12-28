// Furia Astral NJ - universo original. Entrada e laco principal.
import { world, system, InputButton, ButtonState, EntityDamageCause } from "@minecraft/server";
import { NS, V, tenta, vivo, depois, som, part, forma, imunes, fx, alvos, fere, centro } from "./base.js";
import { est, esquece, vestePecas, tiraPecas, bonus, limpaBonus, golpeSel, kiMax, guarda, daItem, tiraItem, naMao, todos, agora, formaNatural, nossa, poderesDe } from "./estado.js";
import { golpeia, tickProjeteis, CUSTO, RECARGA, anima, cura } from "./golpes.js";
import { transforma, nasce, vigia, solta } from "./cenas.js";
import { roda, escolheRaca } from "./menu.js";
import { aoPular, tickVoo, alternaVoo, aprendeLado } from "./voo.js";
import { realiza } from "./desejos.js";
import { tickRivais, tickEncontros, premio, surge } from "./rivais.js";
import { usaBussola, usaCapsula, tickReliquias } from "./reliquias.js";

const erro = (o, e) => console.warn(`[Furia Astral] ${o}: ${e}\n${e?.stack ?? ""}`);
const seguro = (o, f) => { try { const r = f(); if (r?.catch) r.catch((e) => erro(o, e)); return r; } catch (e) { erro(o, e); } };

export function usaPoder(p) {
  const s = est(p); if (!s.raca) return escolheRaca(p); if (!s.vestido || s.ocupado > agora()) return; const g = golpeSel(s), t = s.recarga[g.id] ?? 0; if (agora() < t) return; const k = CUSTO[g.arq] ?? 24, inf = (s.infinito ?? 0) > Date.now() || p.getGameMode() === "Creative";
  if (!inf && s.ki < k) { som(p.dimension, "ui", p.location, .6, .5); s.aviso = ["§cSem energia. §7Use Concentrar ou espere.", agora() + 30]; return; }
  if (!inf) s.ki -= k; s.recarga[g.id] = agora() + (RECARGA[g.arq] ?? 60);
  seguro(g.id, () => golpeia({ e: p, f: forma(s.forma), g, m: 1, s, kiMax: kiMax(s), avisa: (x) => { s.aviso = [x, agora() + 50]; } }));
}
function veste(p, v) {
  const s = est(p); guarda(p, "vestido", v); const f = forma(s.forma), l = centro(p); som(p.dimension, "estilhaco", l, 1, v ? 1.1 : .7); part(p.dimension, v ? "sumir" : "fagulha", l, f.a1, { n: 40, r: 1, v: 4 });
  if (v) { vestePecas(p); daItem(p, "nja:orbe", true); bonus(p); } else { s.forma = formaNatural(s); s.voo = false; tiraPecas(p); tiraItem(p, "nja:orbe"); limpaBonus(p); }
}
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => {
  if (p.typeId !== "minecraft:player") return; seguro(i.typeId, () => { if (i.typeId === "nja:orbe") { if (!p.isSneaking || est(p).voo) usaPoder(p); } else if (i.typeId === "nja:bracelete") { const s = est(p); if (!s.raca) escolheRaca(p); else if (s.ocupado <= agora()) veste(p, !s.vestido); } else if (i.typeId === "nja:bussola") usaBussola(p); else if (i.typeId === "nja:capsula") usaCapsula(p); });
});
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => {
  if (newButtonState !== ButtonState.Pressed) return; seguro("botao", () => {
    if (button === InputButton.Jump) return aoPular(p);
    const s = est(p); if (naMao(p) !== "nja:orbe") { s.agacha = 0; return; } if (agora() - (s.agacha ?? -99) <= 14) { s.agacha = -99; if (!s.raca) escolheRaca(p); else if (s.vestido && s.ocupado <= agora()) roda(p); } else s.agacha = agora();
  });
});
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
  if (initialSpawn) esquece(p.id); solta(p); const s = est(p);
  depois(initialSpawn ? 40 : 4, () => { if (!vivo(p)) return; if (!s.raca) { daItem(p, "nja:bracelete", true); seguro("raca", () => escolheRaca(p)); return; } s.voo = false; s.forma = formaNatural(s); s.ki = kiMax(s); daItem(p, "nja:bracelete", true); if (s.vestido) { vestePecas(p); daItem(p, "nja:orbe", true); bonus(p); } });
});
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { const id = p.id; system.run(() => { esquece(id); imunes.delete(id); }); });
world.afterEvents.entityDie.subscribe(({ deadEntity: e, damageSource: d }) => { if (!vivo(e)) return; seguro("morte", () => { if (e.typeId === "minecraft:player") { e.setDynamicProperty(NS + "morte", JSON.stringify({ d: e.dimension.id, l: e.location })); est(e).voo = false; } else if (e.typeId.startsWith(NS)) premio(e, d.damagingEntity); }); });

// ---------- defesa: esquiva, selo, segunda chance, espelho
const CHANCE = { esquiva35: .35, esquiva50: .5, esquiva100: 1, absoluta: .6 };
const INEVITAVEL = new Set([EntityDamageCause.void, EntityDamageCause.starve, EntityDamageCause.selfDestruct]);
world.beforeEvents.entityHurt.subscribe((ev) => {
  const p = ev.hurtEntity; if (p?.typeId !== "minecraft:player") return; const s = est(p); if (!s.raca || !s.vestido) return; const c = ev.damageSource.cause, t = system.currentTick; if (INEVITAVEL.has(c)) return;
  if ((imunes.get(p.id) ?? 0) > t || s.selo > t || c === EntityDamageCause.fall || c === EntityDamageCause.flyIntoWall) { ev.cancel = true; return; }
  const f = forma(s.forma), de = ev.damageSource.damagingEntity;
  if (Math.random() < (CHANCE[f.passiva] ?? 0)) { ev.cancel = true; if (t - (s.ultEsq ?? 0) > 5) { s.ultEsq = t; system.run(() => seguro("esquiva", () => esquiva(p, f, de))); } return; }
  if (f.passiva === "espelho" && de && vivo(de)) { const d = ev.damage; system.run(() => fere(p, de, d * .5)); }
  const h = p.getComponent("minecraft:health"); if (s.segunda && h && ev.damage >= h.currentValue) { ev.cancel = true; s.segunda = false; system.run(() => { cura(p, 9999); som(p.dimension, "sino", p.location, 2, .7); fx(p.dimension, "pilar", f.cor, p.location, { tam: 4, vida: 30, giro: 300 }); imunes.set(p.id, t + 60); tenta(() => p.onScreenDisplay.setTitle("§e§lDe novo.", { fadeInDuration: 2, stayDuration: 30, fadeOutDuration: 10 })); }); }
});
function esquiva(p, f, de) {
  if (!vivo(p)) return; const l = p.location; anima(p, "esquiva"); som(p.dimension, "passo", l, .7, 1.7); part(p.dimension, "brilho", centro(p), f.a1, { n: 14, r: .7, v: .6 }); const v = p.getViewDirection(), lado = Math.random() < .5 ? 1 : -1; if (!est(p).voo) tenta(() => p.applyKnockback({ x: -v.z * lado * .55, z: v.x * lado * .55 }, .08)); if (f.passiva === "esquiva100" && de && vivo(de) && V.dist(de.location, l) < 5 && Math.random() < .35) { fere(p, de, 12); part(p.dimension, "fagulha", centro(de), f.a1, { n: 12, r: .3, v: 5 }); }
}
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => { if (p?.typeId !== "minecraft:player") return; const s = est(p); if (!s.raca || !s.vestido || s.forma === "base" || agora() - (s.ultSoco ?? 0) < 4) return; s.ultSoco = agora(); const f = forma(s.forma), l = tenta(() => centro(e)); if (!l) return; part(p.dimension, "fagulha", l, f.a1, { n: 10, r: .3, v: 5 }); som(p.dimension, "impacto", l, .7, 1.2); if (f.passiva === "chama") tenta(() => e.setOnFire(4, true)); if (f.passiva === "gelo") tenta(() => e.addEffect("slowness", 60, { amplifier: 2 })); });

// ---------- laco principal
function barra(p, s) {
  if (!s.hud || !s.vestido || s.ocupado > agora()) return; const m = naMao(p); if (s.aviso && s.aviso[1] > agora()) return p.onScreenDisplay.setActionBar(s.aviso[0]); if (m === "nja:bussola") return; const n = Math.round(s.ki / kiMax(s) * 16), g = golpeSel(s), r = (s.recarga[g.id] ?? 0) - agora();
  p.onScreenDisplay.setActionBar(`§6${"|".repeat(n)}§8${"|".repeat(16 - n)}§r §f${forma(s.forma).nome}` + (m === "nja:orbe" ? `  §e${g.nome}${r > 4 ? ` §7${(r / 20).toFixed(1)}s` : ""}` : ""));
}
function aura(p, s, t) { // presenca passiva das formas fortes
  const f = forma(s.forma); if (s.raca !== "kharun" || f.cor === 0) return; if (t % 20 === 0) part(p.dimension, "subida", p.location, f.a1, { n: 3 + Math.floor(f.cor / 5), r: 1, v: 3 });
  if (t % 30 === 0 && ["gravidade", "eletrica", "pulso"].includes(f.passiva)) for (const e of alvos(p, p.location, 5, 6)) { if (!e.matches({ families: ["monster"] })) continue; if (f.passiva === "gravidade") tenta(() => e.addEffect("slowness", 40, { amplifier: 3, showParticles: false })); else { fere(p, e, 3 + f.cor * .3); part(p.dimension, "fagulha", centro(e), f.a1, { n: 6, r: .3, v: 4 }); } }
}
system.runInterval(() => {
  const t = agora(); seguro("projeteis", tickProjeteis);
  for (const p of todos()) seguro("jogador", () => {
    const s = est(p); vigia(p); if (!s.raca) return; if (s.voo) tickVoo(p); else if (t % 3 === 0) aprendeLado(p);
    if (t % 5 === 0) { const h = p.getComponent("minecraft:health"); s.hist.push({ l: { ...p.location }, hp: h?.currentValue ?? 20, dim: p.dimension.id }); if (s.hist.length > 20) s.hist.shift(); s.ki = Math.min(kiMax(s), s.ki + kiMax(s) * .009); barra(p, s); }
    if (s.vestido) { aura(p, s, t); if (t % 40 === 0) { bonus(p); if (s.ocupado <= t) vestePecas(p); } }
  });
  if (t % 10 === 0) { seguro("rivais", tickRivais); seguro("reliquias", tickReliquias); } if (t % 100 === 0) seguro("encontros", tickEncontros);
}, 1);
// restos de energia de uma sessao anterior
system.runTimeout(() => { for (const d of ["overworld", "nether", "the_end"]) for (const t of ["nja:fx", "nja:baleia", "nja:capsula"]) tenta(() => world.getDimension(d).getEntities({ type: t }).forEach((e) => e.remove())); }, 20);
world.afterEvents.entityLoad.subscribe(({ entity: e }) => { if (e.typeId === "nja:fx") tenta(() => e.remove()); });

// ---------- comandos de administrador: /scriptevent nja:raca kharun | nja:forma veu | nja:poder colapso | nja:rival duelista | nja:reset
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceEntity: p }) => {
  if (!p || p.typeId !== "minecraft:player") return; seguro(id, () => { const s = est(p); if (id === "nja:raca" && ["kharun", "vazio", "celeste"].includes(message)) nasce(p, message); else if (id === "nja:forma") transforma(p, message); else if (id === "nja:poder") { if (poderesDe(s).some((g) => g.id === message)) { s.sel = message; s.ki = kiMax(s); s.recarga = {}; usaPoder(p); } } else if (id === "nja:rival") surge(p, message); else if (id === "nja:cine") guarda(p, "cine", Number(message) || 0); else if (id === "nja:voo") alternaVoo(p); else if (id === "nja:desejo") p.sendMessage("§b" + (realiza(p, message) ?? "Não entendi")); else if (id === "nja:reset") { veste(p, false); p.setDynamicProperty(NS + "raca", undefined); esquece(p.id); escolheRaca(p); } });
}, { namespaces: ["nja"] });
void nossa;
