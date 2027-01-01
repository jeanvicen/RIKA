// Controle do Tempo: parar, acelerar, desacelerar e voltar.
import { world, system, InputPermissionCategory } from "@minecraft/server";
import { N, JOG, T, V, tentar, dist, sobe, soma, plano, cena, some, som, part, treme, clarao, barra, efeito, voz, ehObra, podeFerir, norm } from "./base.js";
import { volta } from "./terreno.js";

const RAIO = 40, PARADO = 12;
const paradas = new Map();   // dono -> { d, c, ate, presos, relogio }
const solta = (e) => tentar(() => { if (e?.isValid && e.typeId === JOG) { e.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, true); e.setDynamicProperty(N + "preso", undefined); } });
export const tempoParado = (id) => paradas.has(id);
export const congelado = (id) => { for (const s of paradas.values()) if (s.presos.has(id)) return true; return false; };

// ---- regras do mundo que o tempo mexe. Ficam anotadas: se o jogo fechar no meio, o próximo início devolve
const REGRAS = N + "regras"; let usos = 0;
function guardaRegras() { if (usos++ === 0 && !world.getDynamicProperty(REGRAS)) world.setDynamicProperty(REGRAS, JSON.stringify([world.gameRules.doDayLightCycle, world.gameRules.randomTickSpeed])); }
export function devolveRegras(tudo) { usos = tudo ? 0 : Math.max(0, usos - 1); if (usos) return; const r = world.getDynamicProperty(REGRAS); if (!r) return; const [a, b] = JSON.parse(String(r)); world.gameRules.doDayLightCycle = a; world.gameRules.randomTickSpeed = b; world.setDynamicProperty(REGRAS, undefined); }

export function solteTempo(id, avisa = true) {
  const s = paradas.get(id); if (!s) return false; paradas.delete(id); some(s.relogio); devolveRegras();
  for (const q of s.presos.values()) { solta(q.e); tentar(() => { if (q.e.isValid && q.e.typeId !== JOG && q.v && Math.hypot(q.v.x, q.v.y, q.v.z) > .25) q.e.applyImpulse(q.v); }); }   // flecha parada continua de onde estava
  if (avisa) { som(s.d, "tempo", s.c, 2, 1.4); cena(s.d, "onda", s.c, { tam: 30, seg: 1.6, cor: 1 }); treme(s.d, s.c, .6, .5); }
  return true;
}

export function parar(p) {
  if (solteTempo(p.id)) { barra(p, "§bO tempo volta a andar"); return "livre"; }
  const d = p.dimension, c = { ...p.location }, f = plano(p); guardaRegras(); world.gameRules.doDayLightCycle = false;
  paradas.set(p.id, { d, c, ate: T() + PARADO * 20, presos: new Map(), relogio: cena(d, "relogio", sobe(soma(c, f, 9), 3.4), { tam: 2.4, seg: 0, yaw: p.getRotation().y + 180 }) });
  som(d, "para", c, 2); cena(d, "onda", c, { tam: 40, seg: 1.8, cor: 1 }); clarao(d, c, RAIO, [.75, .88, 1], .6); treme(d, c, .8, .6);
}

system.runInterval(() => {
  for (const [id, s] of paradas) tentar(() => {
    const dono = world.getEntity(id); if (T() > s.ate || !dono?.isValid || dono.dimension.id !== s.d.id || dist(dono.location, s.c) > RAIO + 24) return solteTempo(id);
    if (T() % 4 === 0) for (const e of s.d.getEntities({ location: s.c, maxDistance: RAIO })) {
      if (e.id === id || s.presos.has(e.id) || ehObra(e) || (e.typeId === JOG && !world.gameRules.pvp) || tentar(() => e.getComponent("minecraft:is_tamed"))) continue;
      const q = { e, l: { ...e.location }, r: e.getRotation(), v: e.getVelocity() }; s.presos.set(e.id, q);
      if (e.typeId === JOG) { e.setDynamicProperty(N + "preso", true); e.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, false); }
      else if (s.presos.size < 60) part(s.d, "relogio", sobe(q.l, 1.6));
    }
    for (const [k, q] of s.presos) { if (!q.e.isValid) { s.presos.delete(k); continue; } tentar(() => { q.e.teleport(q.l, q.e.typeId === JOG ? { keepVelocity: false } : { rotation: q.r, keepVelocity: false }); q.e.clearVelocity(); }); }
    if (T() % 20 === 0) { som(s.d, "tique", dono.location, .5, .7); barra(dono, `§bTempo parado: §f${Math.ceil((s.ate - T()) / 20)} s §8| §7use de novo pra soltar`); }
  });
}, 1);
/* quem ficou preso e saiu do jogo volta podendo andar */
export const destrava = (p) => { if (p.getDynamicProperty(N + "preso") && !congelado(p.id)) solta(p); };

// ---- acelerar e desacelerar
export function acelerar(p) {
  const d = p.dimension, c = { ...p.location }; guardaRegras(); world.gameRules.randomTickSpeed = 60; world.gameRules.doDayLightCycle = true;
  efeito(p, "speed", 12, 3); efeito(p, "haste", 12, 2); som(d, "tempo", c, 1.6, 1.6); const r = cena(d, "relogio", sobe(soma(c, plano(p), 8), 3.4), { tam: 1.8, seg: 12, cor: 1, yaw: p.getRotation().y + 180 });
  cena(d, "onda", c, { tam: 24, seg: 1.6, cor: 1 }); let n = 0;
  const id = system.runInterval(() => { tentar(() => world.setTimeOfDay((world.getTimeOfDay() + 100) % 24000)); if (++n >= 240) { system.clearRun(id); devolveRegras(); } }, 1); return !!r;
}
const PROJETIL = (e) => !!e.getComponent("minecraft:projectile");
export function desacelerar(p) {
  const d = p.dimension; som(d, "tempo", p.location, 1.6, .5); cena(d, "relogio", sobe(soma(p.location, plano(p), 8), 3.4), { tam: 1.8, seg: 12, cor: 2, yaw: p.getRotation().y + 180 }); cena(d, "onda", p.location, { tam: 28, seg: 2.4, cor: 1 }); const lentos = new Set();
  let n = 0; const id = system.runInterval(() => tentar(() => {
    if (++n > 120 || !p.isValid) return system.clearRun(id);
    for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 26 })) tentar(() => {
      if (podeFerir(p, e)) { if (n % 10 === 1) { efeito(e, "slowness", 1.2, 4); efeito(e, "mining_fatigue", 1.2, 2); efeito(e, "slow_falling", 1.2); } }
      else if (PROJETIL(e) && !lentos.has(e.id) && e.getComponent("minecraft:projectile").owner?.id !== p.id) { lentos.add(e.id); const v = e.getVelocity(); e.clearVelocity(); e.applyImpulse(V(v.x * .12, v.y * .12, v.z * .12)); }
    });
  }), 2);
}

// ---- voltar: 10 segundos de lembrança de quem está perto de um Criador
const AMOSTRA = 10, GUARDA = 20, lembra = new Map();
export function anotaTempo(donos) {
  if (T() % AMOSTRA) return; const vistos = new Set();
  for (const p of donos) for (const e of tentar(() => p.dimension.getEntities({ location: p.location, maxDistance: 32, excludeTypes: ["minecraft:item", "minecraft:xp_orb"] }), [])) {
    if (vistos.has(e.id) || ehObra(e)) continue; vistos.add(e.id); const h = e.getComponent("minecraft:health"); if (!h || h.currentValue <= 0) continue;
    let l = lembra.get(e.id); if (!l) lembra.set(e.id, (l = { e, a: [] })); l.a.push({ d: e.dimension.id, l: { ...e.location }, r: e.getRotation(), h: h.currentValue, t: T() }); if (l.a.length > GUARDA) l.a.shift();
  }
  if (T() % 200 === 0) for (const [id, l] of lembra) if (!l.e.isValid || T() - l.a.at(-1).t > 300) lembra.delete(id);
}
export const esqueceTempo = (id) => lembra.delete(id);
export function voltar(p) {
  const d = p.dimension, c = { ...p.location }; solteTempo(p.id, false); som(d, "volta", c, 2); const rel = cena(d, "relogio", sobe(soma(c, plano(p), 8), 3.4), { tam: 2.2, seg: 0, cor: 3, yaw: p.getRotation().y + 180 });
  const gente = [...lembra.values()].filter((l) => tentar(() => l.e.isValid && l.e.dimension.id === d.id && dist(l.e.location, c) < 40 && (l.e.id === p.id || l.e.typeId !== JOG || world.gameRules.pvp), false)).map((l) => ({ e: l.e, a: l.a.filter((x) => x.d === d.id && T() - x.t <= 220) })).filter((l) => l.a.length);
  clarao(d, c, 32, [.6, .5, 1], .5); treme(d, c, .5, 1.2);
  let n = 0; const id = system.runInterval(() => {
    for (const g of gente) tentar(() => { const x = g.a[g.a.length - 1 - n]; if (!x || !g.e.isValid) return; g.e.teleport(x.l, { rotation: x.r, keepVelocity: false }); if (n % 3 === 0) part(d, "areia", sobe(x.l, 1)); });
    if (++n < GUARDA) return; system.clearRun(id); some(rel);
    for (const g of gente) tentar(() => { const h = g.e.getComponent("minecraft:health"); if (g.e.isValid && h.currentValue > 0) h.setCurrentValue(Math.min(h.effectiveMax, Math.max(1, g.a[0].h, g.e.id === p.id ? h.currentValue : 0))); lembra.delete(g.e.id); });
  }, 2);
  const fez = volta(d, (k, falta) => barra(p, `§dO cenário voltou: §f${k} blocos${falta ? ` §7(${falta} longe demais, chegue perto e volte de novo)` : ""}`));
  barra(p, fez ? "§dVoltando no tempo..." : "§dVoltando 10 segundos...");
}
