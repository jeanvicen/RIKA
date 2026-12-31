// Golpes: os tijolos que os Pecados combinam (impacto no chão, linha que corre, feixe, corte que voa, investida). Cada um já vem com dano, estrago e efeito.
import { daqui as system_, tentar, agora, dist, soma, menos, norma, tam, angulos, peito, chao, ponto, treme, ladoDe, cabe } from "./base.js";
import { part, som, peca, mexe, apaga, COR } from "./efeitos.js";
import { fere, emVolta, empurra, mira, vivo, depois, atira, hostil, miravel } from "./combate.js";
import { cratera, destrocos } from "./estrago.js";

export const RACHA = { roxo: 0, fogo: 1, terra: 2, treva: 3, luz: 4, rosa: 5, sol: 1, sangue: 6, gelo: 4, ouro: 4, raio: 1, veneno: 3 };
export const BORDA = { fogo: ["minecraft:magma", "minecraft:blackstone", "minecraft:basalt"], sol: ["minecraft:magma", "minecraft:magma", "minecraft:blackstone"], terra: ["minecraft:cobblestone", "minecraft:coarse_dirt", "minecraft:gravel"], treva: ["minecraft:blackstone", "minecraft:basalt", "minecraft:cobbled_deepslate"], roxo: ["minecraft:cobbled_deepslate", "minecraft:blackstone"], sangue: ["minecraft:netherrack", "minecraft:cobblestone"] };
export const ix = (cor) => (COR[cor] ?? COR.roxo)[0];
export const noChao = (p, m, d = 16) => chao(p.dimension, m.alvo ? m.alvo.location : m.ponto, d) ?? (m.alvo ? { ...m.alvo.location } : { ...m.ponto });
/** clarão + estouro + anel, para acertos pequenos */
export const estoura = (d, l, cor, n = 20, r = 1) => { part(d, "explode", l, cor, n, r); part(d, "clarao", l, cor, 1, r * 1.2); part(d, "onda", l, cor, 1, r * 1.5); };
export const tremeTodos = (d, l, forca, dur, r = 28) => { for (const q of tentar(() => d.getPlayers({ location: l, maxDistance: r }), [])) treme(q, forca * Math.max(0.25, 1 - dist(q.location, l) / r), dur); };

/** pancada em área. o = { raio, dano, cor, cratera (raio do buraco), forca, sobe, fogo, som, efeito(e) } */
export function impacto(p, q, o) {
  const d = p.dimension, R = o.raio, cor = o.cor ?? "terra", c = { ...q, y: q.y + 0.6 }, g = Math.min(1, R / 9);
  peca(d, "impacto", q, { escala: R / 4, vida: 0.75 + g * 0.35, cor: ix(cor) });
  peca(d, "rachadura", { ...q, y: q.y + 0.05 }, { escala: R / 3.4, vida: 3.5, cor: RACHA[cor] ?? 2, yaw: Math.random() * 360 });
  if (o.cratera !== 0) { destrocos(d, q, 0.55 + R * 0.16, o.pedra ?? "terra"); system_(2, () => cratera(d, { ...q, y: q.y - 0.4 }, o.cratera ?? R * 0.62, { achata: o.achata ?? 0.6, borda: BORDA[cor] ?? BORDA.terra, poupa: p })); }
  estoura(d, c, cor, 26 + R * 5, R * 0.55); part(d, "fumaca", c, "terra", 8 + R * 2, R * 0.6); part(d, "caco", c, cor, 14 + R * 2, 2 + R * 0.35); part(d, "anel", { ...q, y: q.y + 0.25 }, cor, 1, R * 1.5);
  som(d, o.som ?? "random.explode", q, 1.2 + g, 1.05 - g * 0.5); som(d, "mace.heavy_smash_ground", q, 1 + g, 0.95 - g * 0.3); tremeTodos(d, q, 0.25 + g * 0.55, 0.3 + g * 0.4);
  for (const e of emVolta(p, q, R + 0.8, d)) { const k = 1 - Math.min(1, dist(e.location, q) / (R + 1)) * 0.5; fere(p, e, o.dano * k); empurra(e, e.location.x - q.x, e.location.z - q.z, (o.forca ?? 1) * k, (o.sobe ?? 0.5) * k); if (o.fogo) tentar(() => e.setOnFire(o.fogo, true)); tentar(() => o.efeito?.(e)); }
}

/** corre pelo chão na direção do olhar, chamando f(ponto, i) a cada passo */
export function corre(p, { passos = 8, de = 2, salto = 2, ritmo = 2, desvio = 0 }, f) {
  const d = p.dimension, v = p.getViewDirection(), t = Math.atan2(v.z, v.x) + desvio, l0 = p.location; let y = l0.y;
  for (let i = 0; i < passos; i++) depois(1 + i * ritmo, p, () => { if (p.dimension.id !== d.id) return; const k = de + i * salto, q = chao(d, { x: l0.x + Math.cos(t) * k, y, z: l0.z + Math.sin(t) * k }, 8, 4); if (!q) return; y = q.y; f(q, i); });
}
/** feixe sustentado que segue o olhar. o = { cor, ticks, dano, longe, escala, raio, cratera, origem(p) } */
export function feixe(p, o) {
  const d = p.dimension, de = o.origem ?? ((q) => { const h = q.getHeadLocation(), v = q.getViewDirection(); return { x: h.x + v.x, y: h.y - 0.35, z: h.z + v.z }; }), esc = o.escala ?? 1, r = peca(d, "raio", de(p), { escala: esc, vida: o.ticks / 20, cor: ix(o.cor), comp: 1 });
  for (let t = 0; t < o.ticks; t++) system_(1 + t, () => {
    if (!vivo(p) || p.dimension.id !== d.id) return apaga(r);
    const olho = p.getHeadLocation(), v = p.getViewDirection(), L = o.longe ?? 40, b = tentar(() => d.getBlockFromRay(olho, v, { maxDistance: L, includePassableBlocks: false, includeLiquidBlocks: false })), fim = b ? ponto(b) : soma(olho, v, L), a = de(p), q = menos(fim, a), c = Math.max(1, tam(q)), u = norma(q), g = angulos(q);
    mexe(r, { ...a, y: a.y - 0.5 * esc }, g.yaw, g.pitch); tentar(() => r.setProperty("nj7p:comp", Math.min(64, c / esc)));
    if (t % 2 === 0) { part(d, "caco", fim, o.cor, 6, 1.6); part(d, "rastro", soma(a, u, Math.random() * c), o.cor, 3, 0.6 * esc); }
    if (t % 5 === 0) { part(d, "fumaca", fim, o.cor, 4, 0.8); part(d, "onda", fim, o.cor, 1, 1.6 * esc); if (o.cratera && b) { cratera(d, fim, o.cratera, { achata: 1, borda: BORDA[o.cor], chance: 0.3, poupa: p }); if (t % 15 === 0) destrocos(d, fim, 0.5 + o.cratera * 0.12); } }
    if (t % 8) return; som(d, "mob.guardian.attack_loop", fim, 0.7, 1.3); treme(p, 0.12, 0.3);
    for (const e of tentar(() => d.getEntities({ location: soma(a, u, c / 2), maxDistance: c / 2 + 3 }), [])) { if (!hostil(p, e)) continue; const w = menos(peito(e), a), s = Math.max(0, Math.min(c, w.x * u.x + w.y * u.y + w.z * u.z)); if (dist(peito(e), soma(a, u, s)) < (o.raio ?? 1.2) + 0.7) { fere(p, e, o.dano); o.efeito?.(e); part(d, "explode", peito(e), o.cor, 16, 1.1); } }
  });
  return r;
}
/** lâmina de energia que voa cortando blocos e gente */
export function corte(p, o) {
  const h = p.getHeadLocation(), v = p.getViewDirection(), d = p.dimension, de = { x: h.x + v.x * 1.4, y: h.y - 0.4, z: h.z + v.z * 1.4 }; let n = 0, t;
  t = atira(p, { tipo: o.tipo ?? "corte", cor: o.cor, corIdx: ix(o.cor), escala: o.escala ?? 1.4, de, dir: o.dir ?? v, vel: o.vel ?? 1.4, vida: o.vida ?? 24, raio: 1 + (o.escala ?? 1.4) * 0.7, atravessa: true, fantasma: !!o.cava, alvo: o.alvo, gira: o.gira ?? 0.06, espera: o.espera,
    bate(e, l) { fere(p, e, o.dano); empurra(e, v.x, v.z, o.forca ?? 0.7, 0.3); estoura(d, l, o.cor, 20, 1.1); o.efeito?.(e); som(d, "item.trident.hit", l, 0.8, 0.9); },
    fim(l) { if (o.final) return o.final(l); estoura(d, l, o.cor, 24, 1.4); } });
  if (t && o.cava) { const roda = () => { if (!tentar(() => t.e.isValid, false) || agora() >= t.morre) return; if (agora() >= t.espera && n++ % 2 === 0) { cratera(d, t.l, o.cava, { achata: 1, borda: BORDA[o.cor], chance: 0.35, poupa: p }); part(d, "caco", t.l, o.cor, 6, 1.4); if (n % 6 === 1) destrocos(d, t.l, 0.6); } system_(1, roda); }; system_(1, roda); }
  if (t?.e && o.rola) tentar(() => t.e.setProperty("nj7p:comp", o.rola)); return t;
}
/** aparece ao lado do alvo com rastro */
export function investe(p, alvo, perto = 2, cor = "luz", lado = 0) {
  const d = p.dimension, a = alvo.location, base = Math.atan2(p.location.z - a.z, p.location.x - a.x) + lado, c0 = peito(p); let vai;
  for (const g of [0, 0.7, -0.7, 1.5, -1.5, 3.1]) { const q = { x: a.x + Math.cos(base + g) * perto, y: a.y + 0.1, z: a.z + Math.sin(base + g) * perto }; if (cabe(d, q)) { vai = q; break; } }
  if (!vai) return false; tentar(() => p.teleport(vai, { facingLocation: peito(alvo) })); const v = menos(peito(p), c0);
  for (let k = 0; k <= 8; k++) part(d, "rastro", soma(c0, v, k / 8), cor, 2, 0.45); part(d, "explode", c0, cor, 12, 0.7); return true;
}
/** frente do jogador, no chão */
export const frente = (p, k = 3) => { const L = ladoDe(p), l = p.location; return chao(p.dimension, { x: l.x + L.fx * k, y: l.y, z: l.z + L.fz * k }, 6, 3) ?? { x: l.x + L.fx * k, y: l.y, z: l.z + L.fz * k }; };
export { mira, miravel };
/** prende uma peça no jogador por um tempo; off(t) desloca */
export const segue = (p, e, ticks, off = () => ({ x: 0, y: 0, z: 0 }), yaw = true) => { for (let t = 1; t < ticks; t++) system_(t, () => { if (e && vivo(p)) mexe(e, soma(p.location, off(t)), yaw ? p.getRotation().y : undefined); }); return e; };
/** todos os hostis perto, do mais próximo ao mais longe */
export const perto = (p, raio, c = p.location) => emVolta(p, c, raio).sort((a, b) => dist(a.location, c) - dist(b.location, c));
