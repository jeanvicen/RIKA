// As pétalas e a natureza cuidando dele o tempo todo, com ou sem fúria.
import { system, MolangVariableMap } from "@minecraft/server";
import { aura, est, desperto, cfg, jogadores, cada, visual, remover, levar, defesa, tentar, ameacas, fx, som, soma, sub, norm, acima, peito, frente, ferir, area, repetir, curar, ef, anel, paraLonge, inimigos, giroDe, aviso, setCfg, linha, perto, ehAlvo, depois } from "./nucleo.js";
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
    const s = est(p), t = system.currentTick, forte = (s.tempestade ?? 0) > t; if (!desperto(p) || !solto(s) || p.isSleeping || (!forte && !aura(p))) { s.modoAura = 0; continue; }
    if (t % 10 === 0) { const m = forte ? 2 : ameacas(p, p.location, 11).length ? 1 : 0; if (m === 1 && s.modoAura === 0) som(p.dimension, "place.cherry_leaves", p.location, 1.5, 0.6); s.modoAura = m; }
    if (forte) { soprar(p, 5, 3.6, 3, 330); soprar(p, 3, 1.7, 2.4, -250); } else if (s.modoAura) { soprar(p, 4, 1.25, 1.9, 280); soprar(p, 2, 1.9, 1.6, -190); } else { soprar(p, 2, 1.7, 2, 105); if (t % 6 === 0) soprar(p, 2, 2.5, 2.4, -70); }
  }
}, "aura de pétalas");
// com a aura ligada, as folhas saem sozinhas para cima de quem ameaça e voltam
cada(16, () => { for (const p of jogadores()) { const s = est(p); if (!desperto(p) || !solto(s) || !aura(p) || !cfg(p, "contra", true) || s.pose === "encostar") continue; const l = ameacas(p, p.location, 15); if (!l.length) continue; const n = s.modoAura === 2 ? 4 : 2; for (let i = 0; i < n; i++) atirar(p, { de: emVolta(p.location, i + system.currentTick * 0.13, n, 1.4, 1.5 + (i % 2) * 0.6), dir: { x: Math.random() - 0.5, y: 0.7, z: Math.random() - 0.5 }, alvo: l[i % l.length], dano: 5, vel: 0.85, curva: 0.42, escala: 0.7, vida: 44 }); som(p.dimension, "break.cherry_leaves", p.location, 1.6, 0.5); } }, "folhas caçadoras");

const DE_FORA = new Set(["entityAttack", "projectile", "entityExplosion", "blockExplosion", "sonicBoom", "ramAttack", "maceSmash", "thorns", "magic", "lightning", "fireworks", "stalactite", "stalagmite", "anvil", "fallingBlock", "contact"]);
defesa(20, (p, ev) => { if ((est(p).intocavel ?? 0) > system.currentTick) { ev.cancel = true; const o = ev.damageSource.damagingEntity; if (o?.isValid) { const v = { ...o.location }; system.run(() => escudo(p, v)); } return true; } });
defesa(40, (p, ev) => {
  const s = est(p), nivel = String(cfg(p, "nivel_guarda", "normal")); if (!solto(s) || !aura(p) || !cfg(p, "guarda", true) || !DE_FORA.has(String(ev.damageSource.cause))) return;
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
poder(C, "cupula", "Cúpula de Flores", "Uma flor gigante fecha em volta de você: 10 segundos sem levar nada", "m_cupula_petalas", (p) => { acao(p, "selo"); cupula(p, 200); }, 260);
poder(C, "tempestade", "Tempestade de Pétalas", "Todas as folhas giram em volta e cortam quem chegar perto", "m_guarda", (p) => { const s = est(p); s.tempestade = system.currentTick + 240; acao(p, "conjurar"); som(p.dimension, "music.overworld.cherry_grove", p.location, 1.4, 0.3); repetir(p, 40, 6, (i) => { fx(p.dimension, i % 4 ? "redemoinho" : "redemoinho_grande", p.location); area(p, p.location, 6, 5); for (const x of perto(p.dimension, p.location, 5)) if (/arrow|snowball|fireball|skull|trident|spit/.test(x.typeId)) tentar(() => x.remove(), "flecha"); }); }, 200);
poder(C, "longe", "Folhas ao Longe", "As folhas sobem lá no alto e descem em cima de cada bicho em volta", "petala", (p) => {
  acao(p, "conjurar"); const c = { ...p.location }; let n = 0; anel(p.dimension, acima(c, 9), 8, "petalas", 16); som(p.dimension, "mob.enderdragon.flap", c, 1.5, 0.8);
  repetir(p, 14, 3, () => { const l = inimigos(p, p.location, 26); for (let k = 0; k < 3 && l.length; k++) { const x = l[n++ % l.length]; atirar(p, { de: { x: x.location.x + Math.random() * 10 - 5, y: x.location.y + 12, z: x.location.z + Math.random() * 10 - 5 }, alvo: x, dano: 11, vel: 1.5, curva: 0.5, escala: 1.2, trilha: "rastro" }); } });
}, 100);
poder(C, "leque", "Leque de Lâminas", "Sete pétalas de aço abrem nas suas costas e disparam uma a uma", "m_flor_escudo", (p) => {
  const e = visual(p.dimension, "leque_laminas", p.location, 60, { giro: p.getRotation().y }); acao(p, "apontar"); som(p.dimension, "item.trident.return", p.location, 1.6, 0.8);
  repetir(p, 44, 1, (i) => { levar(e, p.location, p.getRotation().y); if (i >= 14 && i % 4 === 2) { const a = ameacas(p, p.location, 30)[Math.floor(i / 4) % 3] ?? undefined, f = p.getViewDirection(); atirar(p, { de: soma(acima(p.location, 2.3), { x: -f.z, y: 0, z: f.x }, (i % 7) * 0.4 - 1.2), dir: f, alvo: a, dano: 13, vel: 1.9, escala: 1.3, fura: true, trilha: "rastro" }); som(p.dimension, "item.trident.throw", p.location, 1.5, 0.5); } }, () => remover(e));
}, 70);
poder(C, "casulo", "Casulo da Cerejeira", "As folhas abraçam você: cura tudo e nada entra", "m_casulo", (p) => {
  const s = est(p), e = visual(p.dimension, "casulo", p.location, 104, { escala: 1.15 }); s.intocavel = system.currentTick + 100; ef(p, "slowness", 5, 6); som(p.dimension, "place.cherry_leaves", p.location, 0.6, 1.4); acao(p, "guarda");
  repetir(p, 50, 2, (i) => { levar(e, p.location, 0); if (i % 5 === 0) { curar(p, 3); fx(p.dimension, "junta", acima(p.location, 1)); } }, () => { if (p.isValid) { fx(p.dimension, "explosao", acima(p.location, 1)); area(p, p.location, 5, 12, { joga: 1.6 }); for (const n of ["poison", "wither", "weakness", "blindness", "hunger", "nausea", "darkness"]) p.removeEffect(n); } });
}, 200);
poder(C, "galhos", "Abraço da Natureza", "Galhos nascem do chão, seguram os golpes e prendem quem está perto", "m_flor_gigante", (p) => { const s = est(p); s.intocavel = system.currentTick + 70; acao(p, "bater"); const e = visual(p.dimension, "galhos_guarda", p.location, 74, { escala: 1.4 }); repetir(p, 35, 2, () => levar(e, p.location, 0)); for (const x of inimigos(p, p.location, 9)) { visual(p.dimension, "raizes", x.location, 70); ef(x, "slowness", 3.5, 9); ferir(p, x, 8); } som(p.dimension, "break.cherry_wood", p.location, 0.6, 1.2); }, 120);
const OPC = { normal: "forte", total: "total" };
poder(C, "nivel_guarda", "Força da proteção", "Forte: segura a maioria. Total: nada passa", "m_guarda", (p) => { const v = cfg(p, "nivel_guarda", "normal") === "total" ? "normal" : "total"; setCfg(p, "nivel_guarda", v); aviso(p, `§dProteção das pétalas: §f${OPC[v]}`); }, 5, { menu: true });
export { linha, norm, depois, peito };
