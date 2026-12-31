// Armas: katana Meia-Noite, Presas Gêmeas, Agulhas de Cobre e as mãos nuas do Sopro.
import { world, EntityDamageCause as C } from "@minecraft/server";
import { N, tentar, cada, jogadores, agora, daqui, est, ativo, mao, podeAgir, ladoDe, soma, menos, norma, dist, peito, giraY, cabe, chao, treme, aviso, recarga, recarregar, segundos } from "./base.js";
import { part, som, peca, gesto, paraGesto, COR } from "./efeitos.js";
import { portao, golpe, fere, mira, miravel, hostil, empurra, atira, vivo } from "./combate.js";
import { KATANA, PRESAS, AGULHAS, ORBE } from "./itens.js";
import { intocavel, maos, noSopro, naFuria, enche } from "./estados.js";

/** meia-lua de luz na frente do corpo. rola = inclinação do corte */
export function meiaLua(p, rola, escala = 1.5, cor = maos(p), sentido = 1, alto = 0.55, vida = 0.3) {
  const r = p.getRotation(), v = p.getViewDirection(), l = soma(p.location, v, 0.5); return peca(p.dimension, "corte", { x: l.x, y: l.y + alto + 0.5 - 0.5 * escala, z: l.z }, { yaw: r.y, pitch: Math.max(-60, Math.min(60, r.x)), rola, sentido, escala, vida, cor: COR[cor][0] });
}
/** acerta quem está no arco da frente; o alvo da mira entra mesmo sendo bicho manso */
export function varre(p, alcance, abre, dano, o = {}) {
  const c = peito(p), v = p.getViewDirection(), m = mira(p, alcance).alvo; let n = 0;
  for (const e of tentar(() => p.dimension.getEntities({ location: c, maxDistance: alcance + 1.5, excludeTypes: ["minecraft:item", "minecraft:xp_orb"] }), [])) {
    if (!(e.id === m?.id ? miravel(p, e) : hostil(p, e))) continue; const q = menos(peito(e), c), t = Math.hypot(q.x, q.z) || 1, u = Math.hypot(v.x, v.z) || 1; if (t > 1 && (q.x * v.x + q.z * v.z) / (t * u) < abre) continue;
    if (fere(p, e, dano, { causa: C.entityAttack })) { n++; const l = peito(e), cor = o.cor ?? maos(p); part(p.dimension, "risco", l, cor, 12, 1); part(p.dimension, "explode", l, cor, 7, 0.8); if (o.joga) empurra(e, q.x, q.z, o.joga, o.sobe ?? 0.22); if (o.efeito) tentar(() => o.efeito(e)); }
  }
  if (n) { som(p.dimension, o.som ?? "acerta", c, 0.9, 0.92 + Math.random() * 0.2); treme(p, o.treme ?? 0.12, 0.12); enche(p, n); } return n;
}
// [gesto, inclinação do corte, sentido, dano, alcance, abertura, empurrão, recarga]
const CORTES = [["k0", -32, 1, 8, 4, 0.2, 0.5, 7], ["k1", 12, -1, 8, 4, 0.1, 0.5, 7], ["k2", 88, 1, 10, 4.2, 0.55, 0.4, 8], ["k3", -78, -1, 10, 4, 0.5, 0.5, 9], ["k4", 0, 1, 15, 4.8, -1, 1.5, 13]];
const GOLPES_P = [["f0", -40, 1, 5, 3.2, 0.3, 0.2, 5], ["f1", 40, -1, 5, 3.2, 0.3, 0.2, 5], ["f2", 24, 1, 7, 3.4, 0.2, 0.3, 6], ["f3", 0, 1, 10, 3.8, -1, 0.9, 10]];
function sequencia(p, lista, chave, escala, sonzinho) {
  const s = est(p), t = agora(); if (t < (s.livre ?? 0)) return; const i = t - (s[chave + "T"] ?? -99) < 26 ? ((s[chave] ?? -1) + 1) % lista.length : 0; s[chave] = i; s[chave + "T"] = t;
  const [g, rola, sen, dano, alc, abre, joga, espera] = lista[i], ultimo = i === lista.length - 1; s.livre = t + (naFuria(p) ? Math.ceil(espera * 0.7) : espera); gesto(p, g, 0.12); som(p.dimension, sonzinho, peito(p), 0.9, 0.9 + i * 0.07);
  daqui(2, () => { if (!vivo(p)) return; meiaLua(p, rola, escala * (ultimo ? 1.35 : 1), maos(p), sen); if (chave === "presa" && i >= 2) meiaLua(p, -rola - (ultimo ? 18 : 0), escala, "ouro", -sen, 0.75); if (ultimo) { part(p.dimension, "anel", soma(p.location, { x: 0, y: 0.9, z: 0 }), maos(p), 1, 3.4); treme(p, 0.2, 0.15); }
    const L = ladoDe(p); if (p.isOnGround && !ultimo) tentar(() => p.applyKnockback({ x: L.fx * 0.35, z: L.fz * 0.35 }, 0)); varre(p, alc, abre, dano, { joga, sobe: g === "k3" ? 0.6 : 0.2, treme: ultimo ? 0.3 : 0.1 }); });
}
/** punho de energia: voa e atravessa gente, bicho e parede */
export function punho(p, o = {}) {
  const v = o.dir ?? p.getViewDirection(), L = ladoDe(p), lado = o.lado ?? 0, de = soma(soma(p.getHeadLocation(), v, 0.9), { x: L.dx, y: 0, z: L.dz }, lado * 0.45); de.y -= 0.35;
  return atira(p, { tipo: "punho", cor: o.cor ?? (naFuria(p) ? "furia" : "jade"), escala: o.escala ?? 1, de, dir: v, vel: o.vel ?? 1.7, vida: o.vida ?? 18, raio: o.raio ?? 1.1, atravessa: true, fantasma: true, bate: (e, l) => { if (fere(p, e, o.dano ?? 8)) { empurra(e, v.x, v.z, o.joga ?? 1, 0.25); part(p.dimension, "onda", l, "jade", 1, 1.6); part(p.dimension, "risco", l, "jade", 14, 1.2); som(p.dimension, "impacto", l, 0.9, 1.1); } }, anda: o.anda });
}
function soca(p) { const s = est(p), t = agora(); if (t < (s.livre ?? 0)) return; s.livre = t + 6; s.soco = 1 - (s.soco ?? 0); gesto(p, "soco" + s.soco, 0.1); som(p.dimension, "punho", peito(p), 0.9, 0.95 + s.soco * 0.12); daqui(2, () => { if (vivo(p)) punho(p, { lado: s.soco ? 1 : -1 }); }); }
function bate(p) {
  if (!ativo(p) || !podeAgir(p) || est(p).ocupado > agora()) return; const id = mao(p)?.typeId;
  if (id === KATANA) sequencia(p, CORTES, "corte", 1.5, "corte"); else if (id === PRESAS) sequencia(p, GOLPES_P, "presa", 1.05, "faca"); else if ((!id || id === ORBE) && (noSopro(p) || naFuria(p))) soca(p);
}
const NOSSAS = new Set([KATANA, PRESAS]);
// o golpe comum do jogo com nossas lâminas não conta: quem fere é o arco do corte (senão a invulnerabilidade comeria o dano de verdade)
portao(({ agressor: a, causa }) => !golpe.nosso && causa === C.entityAttack && a?.typeId === "minecraft:player" && ativo(a) && NOSSAS.has(mao(a)?.typeId), 0);
world.afterEvents.playerSwingStart.subscribe(({ player: p, heldItemStack: i }) => { if (i?.typeId !== AGULHAS) tentar(() => { if (agora() - (est(p).usou ?? -99) > 3) bate(p); }); });
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p }) => { if (p.typeId === "minecraft:player") tentar(() => bate(p)); });

// ---------- usar ----------
const espera = (p, k, s) => { const r = recarga(p, k); if (r) { aviso(p, `§7Recarrega em ${segundos(r)}s`); return true; } recarregar(p, k, naFuria(p) ? s * 0.5 : s); return false; };
/** avança em linha reta até a parede, ferindo quem estiver no caminho */
export function investida(p, max, dano, cor = maos(p)) {
  const d = p.dimension, v = norma({ x: p.getViewDirection().x, y: 0, z: p.getViewDirection().z }), de = { ...p.location }; let fim = de;
  for (let k = 0.5; k <= max; k += 0.5) { let q = soma(de, v, k); q.y = fim.y; if (!cabe(d, q)) { q = { ...q, y: q.y + 1 }; if (!cabe(d, q)) break; } fim = q; }
  const n = dist(de, fim); intocavel(p, 14); for (let k = 0; k < n; k += 1.6) { const l = soma(de, v, k); peca(d, "sombra", l, { yaw: p.getRotation().y, vida: 0.3 + k * 0.03, cor: COR[cor][0] }); part(d, "brasa", { x: l.x, y: l.y + 1, z: l.z }, cor, 6, 0.5); }
  tentar(() => p.teleport(fim, { rotation: p.getRotation() })); const atingidos = new Set();
  for (let k = 0; k <= n + 1; k += 1.2) for (const e of tentar(() => d.getEntities({ location: soma(de, v, k), maxDistance: 2.4 }), [])) if (!atingidos.has(e.id) && hostil(p, e)) { atingidos.add(e.id); daqui(5, () => { if (!vivo(e)) return; const l = peito(e); fere(p, e, dano); peca(d, "corte", { x: l.x, y: l.y - 0.6, z: l.z }, { yaw: Math.random() * 360 - 180, rola: Math.random() * 120 - 60, escala: 1.4, vida: 0.32, cor: COR[cor][0] }); part(d, "risco", l, cor, 22, 1.5); som(d, "acerta", l, 1, 1.1); }); }
  return atingidos.size;
}
export function atras(p, alvo) { const L = ladoDe(alvo), l = alvo.location, d = p.dimension; for (const k of [1.7, 1.1]) for (const [x, z] of [[-L.fx, -L.fz], [L.dx, L.dz], [-L.dx, -L.dz], [L.fx, L.fz]]) { const q = { x: l.x + x * k, y: l.y + 0.05, z: l.z + z * k }; if (cabe(d, q)) return q; } return undefined; }
export function some(p, para, olha) { const d = p.dimension; for (const l of [p.location, para]) { part(d, "fumaca", { x: l.x, y: l.y + 0.9, z: l.z }, "fumaca", 14, 0.5); } peca(d, "sombra", p.location, { yaw: p.getRotation().y, vida: 0.5, cor: COR[maos(p)][0] }); som(d, "sombra", para, 0.9, 1); intocavel(p, 10); tentar(() => p.teleport(para, olha ? { facingLocation: olha } : {})); }
function lancaAgulha(p, dir, dano = 6) { atira(p, { tipo: "agulha", cor: maos(p), escala: 0.9, de: soma(p.getHeadLocation(), dir, 0.8), dir, vel: 2.4, vida: 34, raio: 0.7, alvo: noSopro(p) || naFuria(p) ? mira(p, 40).alvo : undefined, gira: 0.25, bate: (e, l) => { fere(p, e, dano); part(p.dimension, "risco", l, maos(p), 10, 0.9); som(p.dimension, "crava", l, 0.8, 1.1); }, fim: (l, hit) => { if (hit) { part(p.dimension, "risco", l, "ouro", 6, 0.6); } } }); }
export function usa(p, id) {
  if (!ativo(p) || !podeAgir(p)) return; const s = est(p), d = p.dimension; s.usou = agora();
  if (id === KATANA) {
    if (p.isSneaking) { if (espera(p, "guarda", 2.5)) return; s.guarda = agora() + 40; gesto(p, "guarda", 0.2); som(d, "saca", p.location, 0.7, 1.3); part(d, "clarao", peito(p), "ouro", 1, 0.8); daqui(41, () => { if (s.guarda && s.guarda <= agora()) { s.guarda = 0; paraGesto(p); } }); return aviso(p, "§6Guarda: o próximo golpe volta para quem deu"); }
    if (espera(p, "saque", 4)) return; gesto(p, "saque", 0.15); som(d, "saca", p.location, 1, 0.9); part(d, "suga", peito(p), maos(p), 24, 1.6); s.ocupado = agora() + 12;
    return daqui(6, () => { if (!vivo(p)) return; meiaLua(p, 6, 2.4, maos(p), 1); investida(p, 10, 16); meiaLua(p, -8, 2.6, maos(p), 1, 0.55, 0.45); som(d, "corte_forte", p.location, 1.1, 1); treme(p, 0.35, 0.2); });
  }
  if (id === PRESAS) { const { alvo } = mira(p, 18); if (!alvo) return aviso(p, "§7Mire em um inimigo"); const q = atras(p, alvo); if (!q) return aviso(p, "§7Sem espaço atrás do alvo"); if (espera(p, "bote", 3)) return; some(p, q, alvo.getHeadLocation()); s.ocupado = agora() + 8; return daqui(2, () => { if (!vivo(p) || !vivo(alvo)) return; gesto(p, "f2", 0.12); meiaLua(p, 30, 1.2); meiaLua(p, -30, 1.2, "ouro", -1); fere(p, alvo, 13); part(d, "risco", peito(alvo), maos(p), 26, 1.5); som(d, "acerta", alvo.location, 1, 1.2); }); }
  if (id === AGULHAS) { const v = p.getViewDirection(); if (p.isSneaking) { if (espera(p, "leque", 2)) return; gesto(p, "leque", 0.12); return daqui(3, () => { if (!vivo(p)) return; som(d, "lanca", p.location, 1, 0.85); for (let i = -3; i <= 3; i++) lancaAgulha(p, giraY(p.getViewDirection(), i * 7)); }); } if (agora() - (s.agulhou ?? -99) < 5) return; s.agulhou = agora(); gesto(p, "lanca", 0.1); som(d, "lanca", p.location, 0.9, 1.1); daqui(1, () => { if (vivo(p)) lancaAgulha(p, v, 7); }); }
}
void [N, chao, jogadores, cada];
