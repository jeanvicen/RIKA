// As pétalas e a natureza cuidando dele o tempo todo, com ou sem fúria.
import { system, MolangVariableMap } from "@minecraft/server";
import { aura, est, desperto, cfg, jogadores, cada, visual, remover, levar, defesa, tentar, ameacas, fx, som, soma, sub, norm, acima, peito, frente, ferir, area, repetir, curar, ef, anel, paraLonge, inimigos, giroDe, aviso, setCfg, linha, perto, ehAlvo, depois, esfera, muralha, subida } from "./nucleo.js";
import { atirar, emVolta } from "./projeteis.js";
import { acao } from "./passos.js";
import { poder } from "./registro.js";

const solto = (s) => !s.forma && !s.fora && !s.gigante;
/** cada sopro da aura leva a velocidade dele: as pétalas nascem orbitando e seguem sozinhas, sem modelo preso ao corpo */
function soprar(p, qtd, raio, alto, giro) {
  const m = new MolangVariableMap(), v = p.getVelocity(); m.setFloat("variable.qtd", qtd); m.setFloat("variable.raio", raio); m.setFloat("variable.alto", alto); m.setFloat("variable.giro", giro);
  m.setFloat("variable.vx", v.x * 20); m.setFloat("variable.vy", p.isOnGround ? 0 : v.y * 20); m.setFloat("variable.vz", v.z * 20); try { p.dimension.spawnParticle("njsakura:aura", p.location, m); } catch (e) { /* longe demais */ }
}
cada(2, () => {
  for (const p of jogadores()) {
    const s = est(p), t = system.currentTick, forte = false; if (!desperto(p) || !solto(s) || p.isSleeping || (!forte && !aura(p))) { s.modoAura = 0; continue; }
    if (t % 10 === 0) { const m = forte ? 2 : ameacas(p, p.location, 11).length ? 1 : 0; if (m === 1 && s.modoAura === 0) som(p.dimension, "place.cherry_leaves", p.location, 1.5, 0.6); s.modoAura = m; }
    if (forte) { soprar(p, 5, 3.6, 3, 330); soprar(p, 3, 1.7, 2.4, -250); } else if (s.modoAura) { soprar(p, 4, 1.25, 1.9, 280); soprar(p, 2, 1.9, 1.6, -190); } else { soprar(p, 2, 1.7, 2, 105); if (t % 6 === 0) soprar(p, 2, 2.5, 2.4, -70); }
  }
}, "aura de pétalas");
// com a aura ligada, as folhas saem sozinhas para cima de quem ameaça e voltam
cada(16, () => { for (const p of jogadores()) { const s = est(p); if (!desperto(p) || !solto(s) || !aura(p) || !cfg(p, "contra", true) || s.pose === "encostar") continue; const l = ameacas(p, p.location, 15); if (!l.length) continue; const n = s.modoAura === 2 ? 4 : 2; for (let i = 0; i < n; i++) atirar(p, { de: emVolta(p.location, i + system.currentTick * 0.13, n, 1.4, 1.5 + (i % 2) * 0.6), dir: { x: Math.random() - 0.5, y: 0.7, z: Math.random() - 0.5 }, alvo: l[i % l.length], dano: 5, vel: 0.85, curva: 0.42, escala: 0.7, vida: 44 }); som(p.dimension, "break.cherry_leaves", p.location, 1.6, 0.5); } }, "folhas caçadoras");

const DE_FORA = new Set(["entityAttack", "projectile", "entityExplosion", "blockExplosion", "sonicBoom", "ramAttack", "maceSmash", "thorns", "magic", "lightning", "fireworks", "stalactite", "stalagmite", "anvil", "fallingBlock", "contact"]);
defesa(20, (p, ev) => { if ((est(p).intocavel ?? 0) > system.currentTick) { ev.cancel = true; const o = ev.damageSource.damagingEntity; if (o?.isValid) { const v = { ...o.location }; system.run(() => escudo(p, v)); } return true; } });
defesa(40, (p, ev) => {
  const s = est(p), nivel = String(cfg(p, "nivel_guarda", "total")); if (!solto(s) || !aura(p) || !cfg(p, "guarda", true) || !DE_FORA.has(String(ev.damageSource.cause))) return;
  const o = ev.damageSource.damagingEntity ?? ev.damageSource.damagingProjectile, v = o?.isValid ? { ...o.location } : soma(p.location, frente(p), 2), explode = /xplosion/.test(String(ev.damageSource.cause));
  if (nivel === "total" || Math.random() < 0.6) { ev.cancel = true; system.run(() => tentar(() => (explode ? cupula(p, 16) : escudo(p, v, o)), "escudo")); return true; }
  ev.damage *= 0.5;
});
/** a flor abre na frente do golpe; às vezes quem segura é um galho da cerejeira */
function escudo(p, onde, quem) {
  if (!p.isValid) return; const s = est(p), t = system.currentTick; if ((s.escudoEm ?? -99) > t - 7) return; s.escudoEm = t;
  const d = p.dimension, v = norm({ ...sub(onde, p.location), y: 0 }), c = soma(acima(p.location, 1.1), v, 1.25); s.qualEscudo = ((s.qualEscudo ?? 0) + 1) % 3;
  if (s.qualEscudo === 2) { const g = visual(d, "galhos_guarda", p.location, 22, { giro: giroDe(v) }); if (g) fx(d, "flor", acima(p.location, 1)); som(d, "break.cherry_wood", p.location, 0.8, 0.9); }
  else { visual(d, "flor_escudo", c, 15, { dir: v, escala: 0.75 }); som(d, "block.itemframe.add_item", c, 1.4, 0.7); }
  fx(d, "petalas", c); fx(d, "luz", c); if (system.currentTick > (s.acaoAte ?? 0)) acao(p, "guarda");
  if (quem?.isValid && ehAlvo(p, quem)) { paraLonge(quem, p.location, 0.9, 0.25); atirar(p, { de: c, alvo: quem, dano: 7, vel: 1.3, escala: 0.8 }); }
}
export function cupula(p, ticks) {
  const d = p.dimension, s = est(p), e = visual(d, "cupula_petalas", p.location, ticks + 4, { escala: 1.05 }); s.intocavel = Math.max(s.intocavel ?? 0, system.currentTick + ticks); som(d, "place.cherry_leaves", p.location, 0.6, 1.2); fx(d, "onda", p.location);
  repetir(p, Math.ceil(ticks / 2), 2, (i) => { levar(e, p.location, 0); if (i % 5 === 0) for (const x of inimigos(p, p.location, 3.6)) { paraLonge(x, p.location, 1.4, 0.35); ferir(p, x, 4); } }); return e;
}
const C = "Proteção";
export function ligarAura(p, quer = !aura(p)) { setCfg(p, "aura", quer); if (quer) { acao(p, "conjurar"); fx(p.dimension, "redemoinho", p.location); som(p.dimension, "place.cherry_leaves", p.location, 0.9, 1.2); aviso(p, "§d✿ Aura de Pétalas ligada §7• elas protegem você"); } else { fx(p.dimension, "estouro", acima(p.location, 1)); som(p.dimension, "break.cherry_leaves", p.location, 1.2, 0.8); aviso(p, "§dAura de Pétalas desligada"); } }
poder(C, "aura", "Aura de Pétalas", "Liga ou desliga as pétalas em volta de você: elas seguram golpes e atacam", "m_guarda", (p) => ligarAura(p), 8);
// ---------- proteções que ficam: ligou, só saem quando ele quiser ----------
/** @type {Map<string, any>} */
const FICA = new Map();
/** o: {nome, modelo, escala, giro, folga, liga(p), tique(p, i), desliga(p)}. folga false = nada entra enquanto durar */
export function guardaFixa(id, o) { FICA.set(id, o); return (p, quer) => alternar(p, id, quer); }
export function alternar(p, id, quer) {
  const s = est(p), g = (s.fixas ??= {}), o = FICA.get(id), tem = !!g[id]; quer ??= !tem; if (quer === tem) return; const d = p.dimension;
  if (!quer) { remover(g[id].e); delete g[id]; s.intocavel = system.currentTick + 6; fx(d, "explosao", acima(p.location, 1)); esfera(d, acima(p.location, 1), 0.8, 4.5, { qtd: 50, tempo: 0.7 }); som(d, "break.cherry_leaves", p.location, 0.8, 1); o.desliga?.(p); return aviso(p, `§d${o.nome} desfeito`); }
  for (const k of Object.keys(g)) alternar(p, k, false); g[id] = { e: undefined, desde: system.currentTick, i: 0 }; o.liga?.(p); aviso(p, `§d${o.nome} §7• fica até você usar de novo`);
}
export const fixas = (p) => Object.keys(est(p).fixas ?? {});
cada(1, () => { for (const p of jogadores()) { const s = est(p); if (!s.fixas) continue; for (const [id, g] of Object.entries(s.fixas)) { const o = FICA.get(id); if (!desperto(p) || !solto(s) || (s.voo && o.chao)) { remover(g.e); delete s.fixas[id]; continue; }
  if (o.modelo && (!g.e?.isValid || g.e.dimension.id !== p.dimension.id)) { remover(g.e); g.e = visual(p.dimension, o.modelo, p.location, 0, { escala: o.escala ?? 1, giro: p.getRotation().y }); } if (g.e) levar(g.e, p.location, o.giro ? p.getRotation().y : 0); if (!o.folga) s.intocavel = Math.max(s.intocavel ?? 0, system.currentTick + 3); o.tique?.(p, g.i++, g); } } }, "proteções fixas");
const PROJETIL = /arrow|snowball|fireball|skull|trident|spit|wind_charge|bullet|potion/;
/** corta no ar o que vier voando e manda de volta em pétala */
export function cortaVoo(p, r) { for (const x of perto(p.dimension, acima(p.location, 1), r)) if (PROJETIL.test(x.typeId) && !x.typeId.startsWith("njsakura:")) { const dono = tentar(() => x.getComponent("minecraft:projectile")?.owner, "projétil"); if (dono?.id === p.id) continue; const v = { ...x.location }; fx(p.dimension, "petalas", v); fx(p.dimension, "clarao_rosa", v); som(p.dimension, "break.cherry_leaves", v, 1.6, 0.6); x.remove(); if (dono?.isValid && ehAlvo(p, dono)) atirar(p, { de: v, alvo: dono, dano: 9, vel: 1.6, curva: 0.5, trilha: "rastro" }); } }
const pCupula = guardaFixa("cupula", { nome: "Cúpula de Flores", modelo: "cupula_petalas", escala: 1.05, liga: (p) => { acao(p, "selo"); som(p.dimension, "place.cherry_leaves", p.location, 0.6, 1.2); fx(p.dimension, "onda", p.location); esfera(p.dimension, acima(p.location, 1), 5, 2.2, { qtd: 90, tempo: 0.9, giro: 360 }); }, tique: (p, i) => { if (i % 10 === 0) { cortaVoo(p, 4.6); for (const x of inimigos(p, p.location, 3.7)) { paraLonge(x, p.location, 1.4, 0.35); ferir(p, x, 6); fx(p.dimension, "luz", peito(x)); } } if (i % 40 === 0) { curar(p, 1); esfera(p.dimension, acima(p.location, 0.8), 2.5, 2.7, { qtd: 24, tempo: 2, giro: 160 }); } } });
poder(C, "cupula", "Cúpula de Flores", "Uma flor gigante fecha em volta de você e fica até você mandar abrir. Dá para lutar de dentro", "m_cupula_petalas", pCupula, 16);
const pTempestade = guardaFixa("tempestade", { nome: "Tempestade de Pétalas", folga: true, liga: (p) => { acao(p, "conjurar"); som(p.dimension, "mob.enderdragon.flap", p.location, 0.6, 1.2); muralha(p.dimension, p.location, 5, { qtd: 120, tempo: 1.2, giro: 420, alto: 5 }); }, desliga: (p) => { muralha(p.dimension, p.location, 7, { qtd: 90, tempo: 0.8, giro: 300, alto: 4 }); area(p, p.location, 8, 16, { joga: 2.2, cima: 0.6 }); }, tique: (p, i) => { const c = p.location, d = p.dimension; if (i % 8 === 0) { muralha(d, c, 4.6, { qtd: 34, tempo: 1.1, giro: 380, alto: 4.4 }); muralha(d, c, 2.6, { qtd: 14, tempo: 0.9, giro: -340, alto: 3 }); } if (i % 24 === 0) som(d, "mob.enderdragon.flap", c, 0.8, 0.6); if (i % 3 === 0) cortaVoo(p, 6.5); if (i % 6 === 0) for (const x of inimigos(p, c, 7)) { const w = sub(x.location, c), h = Math.hypot(w.x, w.z) || 1; tentar(() => x.applyKnockback({ x: (-w.z / h) * 0.9 + (w.x / h) * 0.15, z: (w.x / h) * 0.9 + (w.z / h) * 0.15 }, 0.24), "tempestade"); ferir(p, x, 5); } } });
poder(C, "tempestade", "Tempestade de Pétalas", "Um furacão de folhas gira com você até mandar parar: corta, joga e come flechas", "m_tornado", pTempestade, 16);
poder(C, "longe", "Folhas ao Longe", "As folhas sobem lá no alto e descem em cima de cada bicho em volta", "petala", (p) => {
  acao(p, "conjurar"); const c = { ...p.location }; let n = 0; anel(p.dimension, acima(c, 9), 8, "petalas", 16); som(p.dimension, "mob.enderdragon.flap", c, 1.5, 0.8);
  repetir(p, 14, 3, () => { const l = inimigos(p, p.location, 26); for (let k = 0; k < 3 && l.length; k++) { const x = l[n++ % l.length]; atirar(p, { de: { x: x.location.x + Math.random() * 10 - 5, y: x.location.y + 12, z: x.location.z + Math.random() * 10 - 5 }, alvo: x, dano: 11, vel: 1.5, curva: 0.5, escala: 1.2, trilha: "rastro" }); } });
}, 100);
poder(C, "leque", "Leque de Lâminas", "Sete pétalas de aço abrem nas suas costas e disparam uma a uma", "m_flor_escudo", (p) => {
  const e = visual(p.dimension, "leque_laminas", p.location, 60, { giro: p.getRotation().y }); acao(p, "apontar"); som(p.dimension, "item.trident.return", p.location, 1.6, 0.8);
  repetir(p, 44, 1, (i) => { levar(e, p.location, p.getRotation().y); if (i >= 14 && i % 4 === 2) { const a = ameacas(p, p.location, 30)[Math.floor(i / 4) % 3] ?? undefined, f = p.getViewDirection(); atirar(p, { de: soma(acima(p.location, 2.3), { x: -f.z, y: 0, z: f.x }, (i % 7) * 0.4 - 1.2), dir: f, alvo: a, dano: 13, vel: 1.9, escala: 1.3, fura: true, trilha: "rastro" }); som(p.dimension, "item.trident.throw", p.location, 1.5, 0.5); } }, () => remover(e));
}, 70);
const pCasulo = guardaFixa("casulo", { nome: "Casulo da Cerejeira", modelo: "casulo", escala: 1.15, chao: true, liga: (p) => { som(p.dimension, "place.cherry_leaves", p.location, 0.6, 1.4); acao(p, "guarda"); esfera(p.dimension, acima(p.location, 1), 4, 0.6, { qtd: 70, tempo: 0.8, giro: 480 }); }, desliga: (p) => { p.removeEffect("slowness"); area(p, p.location, 5.5, 18, { joga: 1.8 }); }, tique: (p, i) => { if (i % 10 === 0) { curar(p, 3); fx(p.dimension, "junta", acima(p.location, 1)); ef(p, "slowness", 1, 3); for (const n of ["poison", "wither", "weakness", "blindness", "hunger", "nausea", "darkness"]) p.removeEffect(n); } if (i % 24 === 0) subida(p.dimension, p.location, 1.4, { qtd: 14, luz: true }); } });
poder(C, "casulo", "Casulo da Cerejeira", "As folhas abraçam você e ficam: cura sem parar e nada entra. Ao abrir, explode", "m_casulo", pCasulo, 16);
const pGalhos = guardaFixa("galhos", { nome: "Abraço da Natureza", modelo: "galhos_guarda", escala: 1.4, liga: (p) => { acao(p, "bater"); som(p.dimension, "break.cherry_wood", p.location, 0.6, 1.2); fx(p.dimension, "onda", p.location); }, tique: (p, i) => { if (i % 20 === 0) for (const x of inimigos(p, p.location, 9)) { visual(p.dimension, "raizes", x.location, 24); ef(x, "slowness", 1.4, 6); ferir(p, x, 5); } if (i % 40 === 0) curar(p, 1); } });
poder(C, "galhos", "Abraço da Natureza", "Galhos nascem do chão, andam com você, seguram os golpes e prendem quem chega perto", "m_flor_gigante", pGalhos, 16);
const OPC = { normal: "forte", total: "total" };
poder(C, "nivel_guarda", "Força da proteção", "Forte: segura a maioria. Total: nada passa", "m_guarda", (p) => { const v = cfg(p, "nivel_guarda", "total") === "total" ? "normal" : "total"; setCfg(p, "nivel_guarda", v); aviso(p, `§dProteção das pétalas: §f${OPC[v]}`); }, 5, { menu: true });
export { linha, norm, depois, peito };
