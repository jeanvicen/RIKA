// A Maldição da Sakura: não deixa ele morrer. O bichão de folhas rosa surge atrás, morde, bate, joga e abraça.
import { system, world } from "@minecraft/server";
import { pet, N, est, tentar, desperto, cfg, jogadores, cada, depois, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, remover, inimigos, ameacas, ferir, area, paraLonge, puxar, curar, vida, ef, defesa, tremer, giroDe, aviso, bloco, vazio, repetir, levar, naMira, cabe, linha } from "./nucleo.js";
import { poder } from "./registro.js";
const anima = (e, n) => tentar(() => e.playAnimation("animation.njsakura.maldicao." + n, { blendOutTime: 0.2, controller: "maldicao_" + (n === "abraco" ? "b" : "a") }), "maldição");
export const presente = (p) => (est(p).mald?.e?.isValid ? est(p).mald : undefined);
export function surgir(p, porque = "ordem") {
  const s = est(p), d = p.dimension; if (presente(p)) { s.mald.ate = system.currentTick + 400; return s.mald; } const g = p.getRotation().y, c = soma(p.location, frente(p), -2.6), e = visual(d, "maldicao", c, 0, { escala: 2, giro: g }); if (!e) return;
  s.mald = { e, v: c, g, bate: system.currentTick + 24, ate: system.currentTick + (porque === "ordem" ? 6000 : 500), porque }; anima(e, "surgir"); fx(d, "explosao", acima(c, 2)); fx(d, "redemoinho_grande", c); fx(d, "furia", acima(c, 3)); som(d, "mob.warden.emerge", c, 1.3, 1); depois(20, () => { if (e.isValid) { anima(e, "rugir"); som(d, "mob.enderdragon.growl", e.location, 1.3, 1.2); tremer(p, 0.5, 0.7); for (const x of inimigos(p, p.location, 10)) paraLonge(x, p.location, 1.8, 0.4); } }); return s.mald;
}
/** abre os braços: o casulo de folhas vai embora na mesma hora */
export function soltarAbraco(p, m = est(p).mald) { if (!m?.casulo) return; remover(m.casulo); m.casulo = undefined; m.abraco = 0; if (p.isValid) { est(p).intocavel = system.currentTick + 4; fx(p.dimension, "estouro", acima(p.location, 1)); } }
export function recolher(p) { const m = presente(p); if (!m) return; soltarAbraco(p, m); est(p).mald = undefined; anima(m.e, "sumir"); fx(m.e.dimension, "junta", acima(m.v, 2)); system.runTimeout(() => remover(m.e), 13); }
export function abracar(p, ticks = 60) { const m = surgir(p, "vida") ?? presente(p), s = est(p); if (!m) return; m.abraco = system.currentTick + ticks; s.intocavel = Math.max(s.intocavel ?? 0, system.currentTick + ticks); anima(m.e, "abraco"); som(p.dimension, "place.cherry_leaves", p.location, 0.5, 1.4); remover(m.casulo); const k = (m.casulo = visual(p.dimension, "casulo", p.location, ticks, { escala: 1.25 })); repetir(p, ticks / 4, 4, () => { if (m.casulo !== k || !k?.isValid) return false; levar(k, p.location, 0); curar(p, 2); fx(p.dimension, "petalas", acima(p.location, 1)); }); }
const GOLPES = [["morder", 8, 26, 4], ["golpe", 8, 22, 4.5], ["varrer", 7, 16, 6.5], ["jogar", 9, 14, 4]];
export function bater(p, alvo, qual) {
  const m = presente(p); if (!m || !alvo?.isValid) return; const [n, t, dano, r] = GOLPES[qual ?? Math.floor(Math.random() * 4)], d = p.dimension; m.g = giroDe(sub(alvo.location, m.v)); m.olha = system.currentTick + 16; anima(m.e, n);
  if (n !== "varrer") { const v = norm({ ...sub(alvo.location, m.v), y: 0 }), k = Math.max(0, dist(alvo.location, m.v) - 3.6); m.v = soma(m.v, v, Math.min(k, 9)); }
  depois(t, () => { if (!m.e.isValid || !p.isValid) return; const c = alvo.isValid ? { ...alvo.location } : m.v; som(d, n === "morder" ? "mob.ravager.bite" : "random.explode", c, 0.8, 0.9); fx(d, "estouro", acima(c, 1)); fx(d, "onda", c); tremer(p, 0.2, 0.2); for (const e of area(p, n === "varrer" ? m.v : c, r, dano)) { if (n === "varrer") paraLonge(e, m.v, 2.2, 0.5); if (n === "golpe") ef(e, "slowness", 3, 4); }
    if (n === "jogar" && alvo.isValid) repetir(p, 10, 1, () => alvo.isValid && !puxar(alvo, acima(m.v, 6), 0.8, 1), () => { if (alvo.isValid && p.isValid) { paraLonge(alvo, m.v, 3.6, 0.6); ferir(p, alvo, 18); } }); });
}
cada(1, () => { for (const p of jogadores()) { const s = est(p), m = s.mald; if (!m) continue; const t = system.currentTick; if (!m.e.isValid || m.e.dimension.id !== p.dimension.id || s.fora) { soltarAbraco(p, m); remover(m.e); s.mald = undefined; continue; }
  const casa = soma(p.location, frente(p), (m.abraco ?? 0) > t ? -1.5 : -2.7), l = t % 5 === 0 ? ameacas(p, p.location, 14) : m.l ?? []; m.l = l; if ((m.olha ?? 0) < t) { m.v = soma(m.v, sub(casa, m.v), 0.22); let q = p.getRotation().y - m.g; q = ((q + 540) % 360) - 180; m.g += q * 0.2; }
  if (dist(m.v, p.location) > 16) m.v = casa; levar(m.e, m.v, m.g); if (t % 8 === 0) pet(p, "petalas", acima(m.v, 3)); if (t % 20 === 0) fx(p.dimension, "furia", acima(m.v, 2));
  if (t >= m.bate && (m.abraco ?? 0) < t && l.length) { m.bate = t + 20; bater(p, l[0]); m.ate = Math.max(m.ate, t + 160); } const h = vida(p); if (t > m.ate && (!h || h.currentValue > h.effectiveMax * 0.6)) recolher(p); else if (t > m.ate) curar(p, 0.2); } }, "maldição");
defesa(90, (p, ev) => {
  const s = est(p), h = vida(p)?.currentValue ?? 20; if (s.fora || cfg(p, "maldicao", true) === false) return; const c = String(ev.damageSource.cause);
  if (ev.damage >= h - 0.5) { ev.cancel = true; system.run(() => salvar(p, c)); return true; }
  if (h - ev.damage <= 7 && !presente(p) && (s.maldEm ?? -999) < system.currentTick - 200) { s.maldEm = system.currentTick; system.run(() => p.isValid && surgir(p, "vida")); }
});
function salvar(p, causa) {
  if (!p.isValid) return; const s = est(p), t = system.currentTick; if ((s.salvoEm ?? -99) > t - 10) return; s.salvoEm = t; if (causa === "void" || p.location.y < p.dimension.heightRange.min - 2) { const v = s.seguro; p.teleport(v?.v ?? p.dimension.getTopmostBlock({ x: p.location.x, z: p.location.z })?.location ?? { ...p.location, y: 100 }, v ? { dimension: v.d } : undefined); ef(p, "slow_falling", 4); }
  curar(p, 6); tentar(() => p.extinguishFire(false), "fogo"); if (/lava|fire|drowning|suffocation/i.test(causa)) { ef(p, "fire_resistance", 12); ef(p, "water_breathing", 12); if (causa === "suffocation") p.teleport(cabe(p.dimension, p.location)); } abracar(p, 60); p.onScreenDisplay.setActionBar("§dA maldição não deixou você ir"); linha(p.dimension, acima(p.location, 3), acima(p.location, 0.5), "furia", 0.6);
}
cada(20, () => { for (const p of jogadores()) if (p.isOnGround && !est(p).fora) { const b = bloco(p.dimension, acima(p.location, -0.5)); if (b && !vazio(b) && !/magma|cactus/.test(b.typeId)) est(p).seguro = { v: { ...p.location }, d: p.dimension }; } }, "chão seguro");
const C = "Maldição";
poder(C, "mald", "Invocar ou Recolher", "O bichão de pétalas sai de trás de você", "m_maldicao", (p) => { if (presente(p)) recolher(p); else surgir(p); }, 20);
poder(C, "mald_bate", "Atacar o Alvo", "Ela avança em quem você está olhando", "m_maldicao", (p) => { const a = naMira(p, 30) ?? inimigos(p, p.location, 14)[0]; surgir(p); depois(presente(p)?.bate > system.currentTick + 22 ? 24 : 1, () => bater(p, a)); if (!a) aviso(p, "§7Ninguém na mira"); }, 14);
poder(C, "mald_joga", "Agarrar e Jogar", "Pega o alvo, ergue e arremessa longe", "m_mao_gigante", (p) => { const a = naMira(p, 30); surgir(p); depois(4, () => bater(p, a, 3)); }, 24);
poder(C, "mald_abraco", "Abraço da Maldição", "Ela fecha os braços em você por 20 segundos: cura e nada entra. Use de novo para soltar", "m_casulo", (p) => { const m = presente(p); if (m?.casulo?.isValid) { soltarAbraco(p, m); aviso(p, "§dEla abriu os braços"); } else abracar(p, 400); }, 12);
poder(C, "mald_grito", "Grito da Maldição", "Um rugido que joga todos longe e assusta", "m_furia", (p) => { const m = surgir(p); if (!m) return; anima(m.e, "rugir"); som(p.dimension, "mob.enderdragon.growl", p.location, 1.1, 2); tremer(p, 0.7, 1); fx(p.dimension, "onda", p.location); for (const e of area(p, p.location, 16, 14, { joga: 2.6, cima: 0.6 })) { ef(e, "weakness", 10, 2); ef(e, "slowness", 6, 2); } }, 80);
export { N, desperto, peito, world };
