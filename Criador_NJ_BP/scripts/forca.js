// Energia Divina, Apagamento, Gravidade, Barreira e o Julgamento Divino.
import { world, system, EntityDamageCause, EntityInitializationCause } from "@minecraft/server";
import { N, JOG, GENESIS, T, V, tentar, soma, sobe, sub, norm, dist, sorte, meio, plano, part, som, barra, repete, depois, alvos, hostil, fere, empurra, efeito, mirado, blocoMirado, pontoMirado, piso, cena, some, treme, clarao, neblina, semNeblina, voz, bum, linha, podeFerir } from "./base.js";
import { cratera, tunel, escava, podeQuebrar } from "./terreno.js";
import { solteTempo } from "./tempo.js";
import { fechaPortais, expulsa } from "./cosmos.js";

/** a própria explosão também machuca quem soltou: o Criador não é imortal */
function estoura(p, d, l, raio, dano) {
  for (const e of alvos(p, d, l, raio)) { const k = 1 - .55 * Math.min(1, dist(e.location, l) / raio); fere(p, e, dano * k); empurra(e, l, 1 + raio / 8, .5 + raio / 40); }
  tentar(() => { if (!p.isValid || p.dimension.id !== d.id) return; const D = dist(p.location, l); if (D < raio * .75) { fere(undefined, p, Math.min(30, dano * .18) * (1 - D / raio), EntityDamageCause.entityExplosion); empurra(p, l, 1.5, .6); } });
}
function voa(p, { tam, cor, vel, alcance, chega }) {
  const d = p.dimension, dir = p.getViewDirection(); let l = soma(p.getHeadLocation(), dir, 1.5 + tam); const e = cena(d, "orbe", l, { tam, cor, seg: 0 });
  let n = Math.ceil(alcance / vel); const fim = () => { some(e); chega(l, dir); };
  repete(n + 1, 1, () => {
    if (!p.isValid) { some(e); return true; }
    const b = d.getBlockFromRay(l, dir, { maxDistance: vel + tam * .4, includePassableBlocks: false }), perto = alvos(p, d, sobe(l, -1), tam + 1).length;
    if (b || perto || --n <= 0) { if (b) l = soma(b.block.location, b.faceLocation); fim(); return true; }
    l = soma(l, dir, vel); tentar(() => e?.teleport(l)); part(d, "rastro", l, { raio: tam * .6 });
  });
}
export const energia = {
  montanha(p) {
    const d = p.dimension, dir = p.getViewDirection(), a = soma(p.getHeadLocation(), dir, 1.5); som(d, "energia", a, 2, 1.2); treme(d, a, .7, .7); const ja = new Set(), fim = pontoMirado(p, 64), L = dist(a, fim);
    repete(5, 2, (n) => { linha(d, "feixe", a, soma(a, dir, L), .9, 60); if (n) return; for (let k = 0; k <= L; k += 2.5) for (const e of alvos(p, d, sobe(soma(a, dir, k), -1), 3)) if (!ja.has(e.id)) { ja.add(e.id); fere(p, e, 40); empurra(e, a, 2, .5); } });
    tunel(d, fim, soma(fim, dir, 16), 3.2); cratera(d, fim, 6.5); depois(3, () => { bum(d, fim, 8); estoura(p, d, fim, 9, 40); });
  },
  planeta(p) { som(p.dimension, "energia", p.location, 2, .8); voa(p, { tam: 2, cor: 1, vel: 1.6, alcance: 90, chega: (l) => { const d = p.dimension; clarao(d, l, 48); cratera(d, l, 12); bum(d, l, 18, 1); depois(5, () => cena(d, "onda", sobe(l, 1), { tam: 30, seg: 2 })); estoura(p, d, l, 17, 100); } }); },
  universo(p) {
    const d = p.dimension, orbe = cena(d, "orbe", sobe(p.location, 7), { tam: 4.5, cor: 2, seg: 0 }); voz(p, .7, 1.4); som(d, "carrega", p.location, 2); efeito(p, "slowness", 3, 3);
    const morto = () => !p.isValid || p.dimension.id !== d.id || (p.getComponent("minecraft:health")?.currentValue ?? 0) <= 0;
    repete(30, 2, (n) => { if (morto()) { some(orbe); return true; } const c = sobe(p.location, 7); tentar(() => orbe?.teleport(c)); part(d, "suga", c, { raio: 9 }); if (n % 8 === 0) treme(d, c, .3 + n * .03, .6); if (n === 29) {
      some(orbe); voa(p, { tam: 4, cor: 2, vel: 1.8, alcance: 110, chega: (l) => {
        clarao(d, l, 96, [1, 1, 1], 1.2); cratera(d, l, 21); bum(d, l, 32, 2); estoura(p, d, l, 28, 260);
        for (const t of [6, 14, 24]) depois(t, () => cena(d, "onda", sobe(l, 1), { tam: 30 + t * 1.4, seg: 2.4, cor: t === 14 ? 1 : 0 }));
        cena(d, "fenda", sobe(l, 34), { tam: 1.6, seg: 7 }); for (const q of d.getPlayers({ location: l, maxDistance: 96 })) { neblina(q, "ruptura"); depois(140, () => semNeblina(q, "ruptura")); } } });
    } });
  }
};

// ---------------------------------------------------------------- apagamento
export const silenciados = new Map();   // jogador -> até quando fica sem poder
function dissolve(d, l, tam = 1) { for (let i = 0; i < 4; i++) part(d, "apaga", sobe(l, .3 + i * .5 * tam), { raio: .5 * tam }); som(d, "apaga", l, 1.4); }
export const apagar = {
  criatura(p) {
    const e = mirado(p, 64); if (!e) return false; const d = p.dimension, l = { ...e.location }; linha(d, "apaga", p.getHeadLocation(), meio(e), 1.2); dissolve(d, l, 1.4);
    if (e.typeId === JOG || e.typeId === "minecraft:ender_dragon") { if (!fere(p, e, 10000, EntityDamageCause.magic)) tentar(() => e.kill()); } else e.remove();   // apagado de verdade: não morre, deixa de existir (sem item, sem XP)
  },
  objeto(p) { const b = blocoMirado(p, 64); if (!b || !podeQuebrar()) return false; const d = p.dimension, c = b.block.location; escava(d, soma(c, V(-3, -3, -3)), soma(c, V(3, 3, 3)), () => true, c); linha(d, "apaga", p.getHeadLocation(), c, 1.2); for (let i = 0; i < 6; i++) part(d, "apaga", V(c.x + sorte(-3, 3), c.y + sorte(-3, 3), c.z + sorte(-3, 3)), { raio: 1.5 }); som(d, "apaga", c, 1.6, .8); },
  poderes(p) {
    const d = p.dimension; voz(p, .8); cena(d, "onda", p.location, { tam: 26, seg: 1.8, cor: 2 }); let n = 0;
    for (const e of alvos(p, d, p.location, 26)) { n++; for (const f of tentar(() => e.getEffects(), [])) tentar(() => e.removeEffect(f.typeId)); efeito(e, "weakness", 15, 9); part(d, "apaga", meio(e), { raio: .8 }); if (e.typeId === JOG) { silenciados.set(e.id, T() + 200); solteTempo(e.id); quebra(e.id); barra(e, "§8Seus poderes foram apagados por 10 s"); } }
    barra(p, `§7Poderes apagados de §f${n}§7 por perto`);
  },
  dimensao(p) { voz(p, .6, 1.5); const n = fechaPortais(), m = expulsa(p); fechaBuracos(); clarao(p.dimension, p.location, 32, [0, 0, 0], .8); som(p.dimension, "apaga", p.location, 2, .5); barra(p, `§7Portais fechados: §f${n}§7. Expulsos da sua dimensão: §f${m}`); }
};

// ---------------------------------------------------------------- gravidade
const buracos = new Set(); export const fechaBuracos = () => { for (const e of buracos) some(e); buracos.clear(); };
export const gravidade = {
  esmagar(p) {
    const d = p.dimension, c = piso(d, pontoMirado(p, 40)); som(d, "gravidade", c, 2); cena(d, "pressao", c, { tam: 12, seg: 6 });
    if (podeQuebrar()) escava(d, V(Math.floor(c.x) - 11, Math.floor(c.y) - 2, Math.floor(c.z) - 11), V(Math.floor(c.x) + 11, Math.floor(c.y) + 6, Math.floor(c.z) + 11), (x, y, z) => Math.hypot(x + .5 - c.x, z + .5 - c.z) < 11 - (c.y - y) * 1.5, c);
    repete(24, 5, (n) => { if (n % 4 === 0) treme(d, c, .5, .5, 30); for (const e of alvos(p, d, c, 13)) { tentar(() => { e.removeEffect("levitation"); e.applyImpulse(V(0, -3, 0)); }); efeito(e, "slowness", .6, 9); if (n % 2 === 0) fere(p, e, 7); part(d, "peso", sobe(e.location, 2)); } });
  },
  flutuar(p) {
    const d = p.dimension, c = { ...p.location }; som(d, "gravidade", c, 1.6, 1.7); cena(d, "onda", c, { tam: 18, seg: 2, cor: 1 });
    for (let i = 0; i < 6; i++) { const a = i * 1.047, r = 9 + (i % 3) * 4; const l = V(c.x + Math.cos(a) * r, c.y + 1, c.z + Math.sin(a) * r), e = cena(d, "planeta", l, { tam: 1 + (i % 3) * .5, cor: i, seg: 9 }); repete(80, 2, (n) => tentar(() => e?.isValid && e.teleport(sobe(l, Math.min(9, n * .16) + Math.sin(n * .12 + i) * .5)))); }
    repete(16, 10, (n) => { for (const e of alvos(p, d, c, 18)) { if (n < 15) efeito(e, "levitation", .7, 1); else { tentar(() => { e.removeEffect("levitation"); e.applyImpulse(V(0, -2, 0)); }); fere(p, e, 15); part(d, "peso", sobe(e.location, 2)); } } if (n === 15) { treme(d, c, 1, .5); som(d, "impacto", c, 1.5, .8); } });
  },
  buraco(p) {
    const d = p.dimension, c = sobe(pontoMirado(p, 36), 3), e = cena(d, "buraco", c, { tam: 2.6, seg: 7 }); if (!e) return false; buracos.add(e); som(d, "vazio", c, 3); let parte = 0;
    repete(66, 2, (n) => {
      if (!e.isValid || tentar(() => e.getProperty(N + "fim"), true)) { buracos.delete(e); return true; }
      part(d, "suga", c, { raio: 10 }); if (n % 10 === 0) treme(d, c, .5, .9, 40); if (n % 16 === 8) cratera(d, c, 4 + parte++ * 1.4, 1);
      for (const q of alvos(p, d, c, 20)) { const D = dist(q.location, c), v = norm(sub(c, meio(q))); tentar(() => { q.clearVelocity(); if (q.typeId === JOG) q.applyKnockback({ x: v.x * .7, z: v.z * .7 }, v.y * .45); else q.applyImpulse(V(v.x * .75, v.y * .75 + .06, v.z * .75)); }); if (D < 4 && n % 5 === 0) fere(p, q, 22); }
      tentar(() => { const D = dist(p.location, c); if (p.dimension.id === d.id && D < 5 && n % 10 === 0) { fere(undefined, p, 4); barra(p, "§5Cuidado: o buraco negro também puxa você"); } });
    }); depois(138, () => bum(d, c, 10, 2));
  }
};

// ---------------------------------------------------------------- barreira: aguenta muito, mas racha e quebra
const barreiras = new Map(); const FURA = new Set(["void", "suicide", "selfDestruct", "starve", "override"]);
export function quebra(id, forcada = true) {
  const b = barreiras.get(id); if (!b) return; barreiras.delete(id); some(b.e);
  if (forcada) { som(b.d, "quebra", b.c, 2); part(b.d, "caco", sobe(b.c, 1), { raio: b.raio }); treme(b.d, b.c, .8, .4); tentar(() => b.p.isValid && barra(b.p, "§cA barreira quebrou! Agora dói")); }
}
function ergue(p, raio, vida, seg, segue) {
  quebra(p.id, false); const d = p.dimension, c = { ...p.location }; som(d, "barreira", c, 1.6);
  barreiras.set(p.id, { p, d, c, raio, vida, max: vida, ate: T() + seg * 20, segue, e: cena(d, "barreira", sobe(c, segue ? .1 : -.3), { tam: raio, seg: 0, cor: 0 }) });
}
export const barreira = { cupula: (p) => ergue(p, 6, 200, 30, false), pessoal: (p) => ergue(p, 2, 90, 20, true) };
/** chamado antes do dano (só leitura): quem está dentro e apanha de fora não sente, a barreira sente */
export function protege(ev) {
  if (FURA.has(ev.damageSource.cause)) return false;
  for (const [id, b] of barreiras) {
    const a = ev.hurtEntity; if (b.vida <= 0 || a.dimension.id !== b.d.id || dist(a.location, b.c) > b.raio + .4 || (a.id !== id && a.typeId !== JOG && !a.getComponent("minecraft:is_tamed"))) continue;
    const f = ev.damageSource.damagingProjectile ? undefined : ev.damageSource.damagingEntity; if (f?.isValid && f.id !== id && dist(f.location, b.c) < b.raio - .6) continue;   // já estava dentro: o escudo não ajuda
    ev.cancel = true; b.vida -= ev.damage; const l = meio(a), dano = ev.damage;
    system.run(() => tentar(() => { if (b.vida <= 0) return quebra(id); som(b.d, "escudo", l, .8, sorte(.9, 1.2)); part(b.d, "caco", l, { raio: 1 }); if (b.e?.isValid) b.e.setProperty(N + "cor", Math.min(3, Math.floor((1 - b.vida / b.max) * 4))); if (b.p.isValid) barra(b.p, `§eBarreira: §f${Math.ceil(b.vida)}§7 de ${b.max} §8(-${Math.ceil(dano)})`); }));
    return true;
  }
  return false;
}
system.runInterval(() => { for (const [id, b] of barreiras) tentar(() => {
  if (!b.p.isValid || b.p.dimension.id !== b.d.id || T() > b.ate) return quebra(id, false);
  if (b.segue) { b.c = { ...b.p.location }; if (b.e?.isValid) b.e.teleport(sobe(b.c, .1)); }
  if (T() % 4) return;
  for (const e of b.d.getEntities({ location: b.c, maxDistance: b.raio + .8 })) if (podeFerir(b.p, e) && hostil(e) && dist(e.location, b.c) > b.raio - 1.6) empurra(e, b.c, 1.1, .2);
}); }, 1);

// ---------------------------------------------------------------- julgamento divino
export const cinema = (p) => p.getDynamicProperty(N + "cinema") !== false;
export function julgamento(p) {
  const d = p.dimension, c = { ...p.location }, f = plano(p), R = 56, gente = d.getPlayers({ location: c, maxDistance: 90 }); voz(p, .55, 2); som(d, "coro", c, 4);
  const vivo = () => tentar(() => p.isValid && p.dimension.id === d.id && (p.getComponent("minecraft:health")?.currentValue ?? 0) > 0, false);
  for (const q of gente) neblina(q, "divina"); const limpa = () => { for (const q of gente) tentar(() => q.isValid && semNeblina(q, "divina")); tentar(() => p.isValid && p.camera.clear()); };
  if (cinema(p)) tentar(() => { const atras = sobe(soma(c, f, -11), 5), h = d.getBlockFromRay(sobe(c, 2), norm(sub(atras, sobe(c, 2))), { maxDistance: 13, includePassableBlocks: false }); if (!h) p.camera.setCamera("minecraft:free", { location: atras, facingLocation: sobe(soma(c, f, 10), 12), easeOptions: { easeTime: 1.4, easeType: "InOutCubic" } }); });
  for (const [i, o] of [[0, [0, 30, 30]], [1, [-26, 26, 18]], [2, [26, 27, 16]]]) depois(10 + i * 12, () => { if (!vivo()) return; const g = V(-f.z, 0, f.x); cena(d, "fenda", sobe(soma(soma(c, g, o[0]), f, o[2]), o[1]), { tam: 1.5 - i * .15, seg: 8 - i * .5, cor: i, yaw: p.getRotation().y + 180 }); som(d, "raio", c, 2, .6 + i * .1); treme(d, c, .7, .5); });
  for (let i = 0; i < 6; i++) depois(20 + i * 5, () => { if (!vivo()) return; const a = i * 1.047 + .5, l = V(c.x + Math.cos(a) * 17, c.y - 2, c.z + Math.sin(a) * 17), e = cena(d, "planeta", l, { tam: 2 + (i % 3), cor: i, seg: 7 }); repete(110, 1, (n) => tentar(() => e?.isValid && e.teleport(sobe(l, 16 * Math.min(1, n / 90))))); });
  cena(d, "aura", c, { tam: 3, seg: 7.5 }); cena(d, "relogio", sobe(soma(c, f, 14), 9), { tam: 4, seg: 6, yaw: p.getRotation().y + 180 });
  const marcados = new Map();
  repete(26, 4, (n) => { if (!vivo()) return true; if (n < 6) return; for (const e of alvos(p, d, c, R)) { if (hostil(e) || e.typeId === JOG) { efeito(e, "slowness", .5, 6); marcados.set(e.id, e); } } const v = [...marcados.values()].filter((e) => e.isValid), e = v[n % Math.max(1, v.length)], l = e && n % 2 === 0 ? { ...e.location } : piso(d, V(c.x + sorte(-26, 26), c.y + 12, c.z + sorte(-26, 26)), 40); cena(d, "raio", l, { tam: 1.2, seg: .7, cor: n % 2 }); som(d, "raio", l, 1.6, sorte(.9, 1.2)); part(d, "faisca", l, { raio: 1.5, qtd: 24 }); treme(d, l, .5, .25, 30); if (e && n % 2 === 0) fere(p, e, 25); });
  depois(108, () => {
    if (!vivo()) return limpa(); clarao(d, c, 90, [1, .97, .85], 1.4); som(d, "impacto", c, 4, .5); treme(d, c, 3, 2.2, 90); cena(d, "explosao", sobe(c, 1), { tam: 40, seg: 1.5, cor: 1 }); for (const t of [0, 8, 18]) depois(t, () => cena(d, "onda", sobe(c, .5 + t * .2), { tam: 64, seg: 2.6, cor: t === 8 ? 1 : 0 }));
    const ja = new Set(); repete(28, 1, (n) => { const r = (n + 1) * 2; for (const e of alvos(p, d, c, r)) { if (ja.has(e.id) || !(hostil(e) || e.typeId === JOG)) continue; ja.add(e.id); part(d, "faisca", meio(e), { raio: 1.5, qtd: 20 }); fere(p, e, 150); empurra(e, c, 3, .9); } }, () => barra(p, `§6Julgados: §f${ja.size}`));
  }); depois(150, limpa);
}
