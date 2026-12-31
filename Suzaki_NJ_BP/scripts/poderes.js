// Os vinte poderes. Cada um: nome, categoria, descrição, recarga (s) e f(p) — devolver false não gasta a recarga.
import { N, tentar, agora, daqui, est, soma, menos, norma, dist, peito, ladoDe, giraY, chao, ef, tiraEf, treme, aviso, recarga, recarregar, segundos, jogadores, cada, podeAgir, ativo } from "./base.js";
import { part, som, peca, mexe, apaga, gesto, paraGesto, COR } from "./efeitos.js";
import { fere, mira, emVolta, aliados, empurra, atira, vivo, vida, prende, depois, cancelaTiros } from "./combate.js";
import { enfurece, naFuria, raiva, sabeSopro, treino, intocavel, maos } from "./estados.js";
import { meiaLua, investida, atras, some, punho } from "./armas.js";
import { cratera, talho } from "./terreno.js";
import { rosto } from "./itens.js";

const TAU = Math.PI * 2, pe = (p, l) => chao(p.dimension, l, 14, 4) ?? l, ang = (n, f) => { for (let i = 0; i < n; i++) f(i * TAU / n, i); };
const repete = (p, vezes, cada_, f, fim) => { for (let i = 0; i < vezes; i++) depois(i * cada_ + 1, p, () => f(i)); if (fim) depois(vezes * cada_ + 1, p, fim); };
const alvoOuAviso = (p, alc) => { const m = mira(p, alc); if (!m.alvo) aviso(p, "§7Mire em um inimigo"); return m.alvo; };
/** estouro completo: luz, onda, pedras, dano que cai com a distância e cratera */
export function estouro(p, l, raio, dano, cor, o = {}) {
  const d = p.dimension; part(d, "clarao", l, cor, 1, raio * 1.3); part(d, "explode", l, cor, 50, raio * 0.7); part(d, "risco", l, cor, 40, raio * 0.6); part(d, "fumaca", l, "fumaca", 24, raio * 0.4); part(d, "pedra", l, "terra", 34, raio * 0.45); peca(d, "onda", l, { escala: Math.min(16, raio), vida: 0.7, cor: COR[cor][0] }); som(d, o.som ?? "explosao", l, Math.min(3, 0.8 + raio * 0.2), o.tom ?? 1);
  for (const j of tentar(() => d.getPlayers({ location: l, maxDistance: raio * 5 }), [])) treme(j, Math.min(1.6, raio * 0.14), 0.5);
  for (const e of emVolta(p, l, raio)) { const q = menos(e.location, l); fere(p, e, dano * (1 - 0.45 * dist(e.location, l) / raio)); empurra(e, q.x, q.z, 1.4 + raio * 0.12, 0.55); if (o.queima) tentar(() => e.setOnFire(o.queima)); }
  if (o.buraco) cratera(p, d, l, o.buraco);
}

function jato(p) {
  gesto(p, "sopra", 0.2); som(p.dimension, "chama", p.location, 1.2, 1); est(p).ocupado = agora() + 32; const vez = new Map();
  repete(p, 14, 2, (i) => {
    const v = p.getViewDirection(), o = soma(p.getHeadLocation(), v, 0.6), c = naFuria(p) ? "furia" : "brasa", d = p.dimension; part(d, "jato", o, c, 9, 0.9, v); part(d, "brasa", soma(o, v, 4), c, 8, 1.6);
    for (const e of emVolta(p, soma(o, v, 5), 6)) { const q = menos(peito(e), o), t = Math.hypot(q.x, q.y, q.z); if (t > 10.5 || (q.x * v.x + q.y * v.y + q.z * v.z) / t < 0.8 || i - (vez.get(e.id) ?? -9) < 5) continue; vez.set(e.id, i); fere(p, e, 7); tentar(() => e.setOnFire(5)); }
  });
}
function roda(p) {
  gesto(p, "k4", 0.1); const d = p.dimension, l = { ...p.location }, c = maos(p); som(d, "chama", l, 1.1, 1.3); intocavel(p, 14); peca(d, "onda", l, { escala: 6, vida: 0.7, cor: COR[c][0] });
  for (let r = 0; r < 3; r++) daqui(r * 4, () => ang(6 + r * 4, (a) => peca(d, "chama", pe(p, { x: l.x + Math.cos(a + r) * (2 + r * 2), y: l.y, z: l.z + Math.sin(a + r) * (2 + r * 2) }), { escala: 1 + r * 0.3, vida: 0.8, cor: COR[c][0] })));
  for (const e of emVolta(p, l, 7)) { fere(p, e, 14); tentar(() => e.setOnFire(6)); empurra(e, e.location.x - l.x, e.location.z - l.z, 1.5, 0.45); }
}
function passo(p) { const { alvo } = mira(p, 28), q = alvo && atras(p, alvo); if (!q) { investida(p, 12, 10); som(p.dimension, "sombra", p.location, 1, 1.1); return; } some(p, q, alvo.getHeadLocation()); depois(2, p, () => { gesto(p, "k1", 0.1); meiaLua(p, 14, 1.8); fere(p, alvo, 16); part(p.dimension, "risco", peito(alvo), maos(p), 26, 1.4); som(p.dimension, "corte_forte", alvo.location, 1, 1.2); }); }
function chuva(p) {
  const { ponto } = mira(p, 32), c = pe(p, ponto), d = p.dimension; gesto(p, "ergue", 0.3); som(d, "sopro", p.location, 0.8, 1.5); peca(d, "marca", { x: c.x, y: c.y + 0.05, z: c.z }, { escala: 5, vida: 2.8, cor: COR[maos(p)][0] });
  repete(p, 24, 2, (i) => { for (let k = 0; k < 2; k++) { const a = Math.random() * TAU, r = Math.sqrt(Math.random()) * 6, l = { x: c.x + Math.cos(a) * r, y: c.y + 13, z: c.z + Math.sin(a) * r }; atira(p, { tipo: "agulha", cor: maos(p), escala: 1.5, de: l, dir: { x: 0.08, y: -1, z: 0.05 }, vel: 1.9, vida: 16, raio: 0.8, rastro: false, bate: (e) => fere(p, e, 5), fim: (q) => { part(d, "risco", q, maos(p), 5, 0.6); if (i % 3 === 0) som(d, "crava", q, 0.6, 0.9 + Math.random() * 0.3); } }); } if (i % 8 === 7) for (const e of emVolta(p, c, 6.5)) fere(p, e, 5); });
}
function clones(p) {
  const alvo = alvoOuAviso(p, 24); if (!alvo) return false; const d = p.dimension; gesto(p, "selo"); part(d, "fumaca", peito(p), "fumaca", 24, 0.9); som(d, "sombra", p.location, 1, 0.8);
  repete(p, 9, 10, (i) => { if (!vivo(alvo) || alvo.dimension.id !== d.id) return; const a = i * 2.4, l = alvo.location, q = { x: l.x + Math.cos(a) * 2, y: l.y, z: l.z + Math.sin(a) * 2 }, yaw = Math.atan2(-(l.x - q.x), l.z - q.z) * 180 / Math.PI; peca(d, "sombra", q, { yaw, vida: 0.75, cor: COR[maos(p)][0] }); part(d, "fumaca", { ...q, y: q.y + 1 }, "fumaca", 5, 0.4); daqui(3, () => { if (!vivo(alvo)) return; const b = alvo.location; peca(d, "corte", { x: b.x, y: b.y + 0.2, z: b.z }, { yaw, rola: (i % 3 - 1) * 55, sentido: i % 2 ? 1 : -1, escala: 1.4, vida: 0.3, cor: COR[maos(p)][0] }); fere(p, alvo, 6); part(d, "risco", peito(alvo), maos(p), 14, 1.1); som(d, "corte", b, 0.9, 1 + (i % 4) * 0.08); }); });
}
function fumaca(p) {
  const d = p.dimension, l = { ...p.location }, s = est(p); gesto(p, "crava", 0.15); s.sumido = agora() + 160; ef(p, "invisibility", 160); rosto(p); som(d, "fumaca", l, 1.2, 1); repete(p, 10, 6, () => part(d, "fumaca", { ...l, y: l.y + 1 }, "fumaca", 26, 2.6));
  for (const e of emVolta(p, l, 9)) { ef(e, "blindness", 120); ef(e, "slowness", 120, 2); ef(e, "weakness", 120, 1); } daqui(162, () => { if (tentar(() => p.isValid)) rosto(p); }); aviso(p, "§8Você sumiu por 8 segundos");
}
function corrente(p) {
  const alvo = alvoOuAviso(p, 22); if (!alvo) return false; const d = p.dimension, a = peito(p), b = peito(alvo), v = menos(b, a), n = dist(a, b), t = Math.hypot(v.x, v.z); gesto(p, "lanca", 0.1); som(d, "corrente", a, 1, 1);
  peca(d, "corrente", { x: a.x, y: a.y - 0.5, z: a.z }, { yaw: Math.atan2(-v.x, v.z) * 180 / Math.PI, pitch: Math.atan2(-v.y, t) * 180 / Math.PI, comp: n, vida: 0.6, cor: 0 });
  depois(6, p, () => { if (!vivo(alvo)) return; gesto(p, "devolve", 0.1); fere(p, alvo, 7); const L = ladoDe(p), q = { x: p.location.x + L.fx * 1.8, y: p.location.y + 0.1, z: p.location.z + L.fz * 1.8 }; part(d, "risco", peito(alvo), "ouro", 18, 1.2); tentar(() => alvo.teleport(q, { checkForBlocks: true })); part(d, "fumaca", q, "fumaca", 8, 0.5); prende(alvo, 24); som(d, "crava", q, 1, 0.8); });
}
function palma(p) { gesto(p, "soco0", 0.1); som(p.dimension, "sopro", p.location, 0.9, 1.4); part(p.dimension, "suga", peito(p), "jade", 26, 1.6); depois(4, p, () => { som(p.dimension, "punho", p.location, 1.4, 0.7); treme(p, 0.4, 0.2); punho(p, { escala: 3, dano: 20, raio: 2.2, vel: 1.9, vida: 34, joga: 2.2, anda: (l) => { if (agora() % 2 === 0) part(p.dimension, "onda", l, "jade", 1, 2.2); } }); }); }
function cem(p) {
  gesto(p, "cem", 0.2); est(p).ocupado = agora() + 48; intocavel(p, 46); const d = p.dimension; repete(p, 22, 2, (i) => { const v = giraY(p.getViewDirection(), Math.random() * 22 - 11); v.y += Math.random() * 0.24 - 0.12; const de = soma(p.getHeadLocation(), v, 0.8); de.y -= 0.3; atira(p, { tipo: "punho", cor: i % 5 === 4 ? "ouro" : maos(p) === "furia" ? "furia" : "jade", escala: 0.8, de, dir: v, vel: 1.5, vida: 5, raio: 0.1, fantasma: true, rastro: false }); if (i % 2 === 0) som(d, "punho", de, 0.7, 1 + Math.random() * 0.4);
    if (i % 5 === 4) { const o = p.getHeadLocation(), w = p.getViewDirection(); for (const e of emVolta(p, soma(o, w, 3.5), 4)) { fere(p, e, 8); part(d, "risco", peito(e), "jade", 16, 1.3); som(d, "impacto", e.location, 0.8, 1.2); } } }, () => { gesto(p, "soco1", 0.1); punho(p, { escala: 2.2, dano: 14, raio: 1.8, joga: 2.4 }); som(d, "punho", p.location, 1.4, 0.75); });
}
function pulso(p) { const d = p.dimension; gesto(p, "ergue", 0.4); som(d, "sopro", p.location, 1.1, 0.8); for (const e of [p, ...aliados(p, 9)]) { const h = vida(e); if (h?.currentValue > 0) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 14)); ef(e, "regeneration", 160, 1); ef(e, "absorption", 400, 1); tiraEf(e, "poison", "wither", "slowness", "weakness", "blindness", "mining_fatigue", "nausea"); part(d, "sobe", e.location, "jade", 34, 0.9); } peca(d, "onda", p.location, { escala: 7, vida: 1, cor: COR.jade[0] }); }
function sentir(p) { est(p).sente = agora() + 400; som(p.dimension, "sopro", p.location, 0.8, 1.2); peca(p.dimension, "onda", p.location, { escala: 12, vida: 1.2, cor: COR.jade[0] }); aviso(p, "§aVocê sente cada inimigo num raio de 32 blocos"); }
cada(9, () => { for (const p of jogadores()) if ((est(p).sente ?? 0) > agora()) { const o = p.getHeadLocation(); for (const e of emVolta(p, o, 32).slice(0, 14)) { const q = menos(peito(e), o), t = Math.hypot(q.x, q.y, q.z), l = soma(o, norma(q), Math.min(t, 2.6)); part(p.dimension, "olho", l, t < 8 ? "furia" : "jade", 1, 0.16); } } });

function raizes(p) { const { ponto } = mira(p, 28), c = pe(p, ponto), d = p.dimension, L = emVolta(p, c, 9); gesto(p, "crava", 0.15); som(d, "raiz", c, 1.2, 1); treme(p, 0.3, 0.4); peca(d, "marca", { ...c, y: c.y + 0.05 }, { escala: 6, vida: 1.4, cor: COR.jade[0] });
  depois(6, p, () => { ang(9, (a, i) => { const r = 3 + (i % 3) * 2.4, l = pe(p, { x: c.x + Math.cos(a) * r, y: c.y, z: c.z + Math.sin(a) * r }); peca(d, "raiz", l, { yaw: a * 57, escala: 0.8 + (i % 3) * 0.3, vida: 3.2, cor: COR.jade[0] }); part(d, "pedra", l, "terra", 8, 0.9); }); for (const e of L) { if (!vivo(e)) continue; peca(d, "raiz", e.location, { escala: 1.3, vida: 3.6, cor: COR.jade[0] }); prende(e, 70); fere(p, e, 10); repete(p, 5, 12, () => { if (vivo(e)) { fere(p, e, 3); part(d, "brasa", peito(e), "jade", 8, 0.6); } }); } }); }
function mare(p) { const v = norma({ x: p.getViewDirection().x, y: 0, z: p.getViewDirection().z }), d = p.dimension; gesto(p, "leque", 0.2); som(d, "agua", p.location, 1.6, 0.9); treme(p, 0.3, 0.8);
  atira(p, { tipo: "mare", cor: "brasa", escala: 1.6, de: soma({ ...p.location, y: p.location.y + 0.8 }, v, 2.5), dir: v, vel: 0.75, vida: 44, raio: 4, atravessa: true, fantasma: true, bate: (e) => { fere(p, e, 15); empurra(e, v.x, v.z, 3, 0.6); }, anda: (l) => { part(d, "sobe", l, "vidro", 10, 3); part(d, "risco", { ...l, y: l.y + 1.4 }, "vidro", 6, 1.4); for (const e of tentar(() => d.getEntities({ location: l, maxDistance: 4 }), [])) tentar(() => e.extinguishFire(true)); } }); }
function vidro(p) { const d = p.dimension, L = []; gesto(p, "selo"); som(d, "vidro", p.location, 1.1, 1); ang(8, (a) => { const e = peca(d, "cristal", p.location, { escala: 0.9, vida: 4, cor: COR.vidro[0] }); if (e) L.push([e, a]); });
  repete(p, 20, 1, (i) => { const c = peito(p), y = p.getRotation().y; for (const [e, a] of L) mexe(e, { x: c.x + Math.cos(a + i * 0.24) * 2, y: c.y + 0.1 + Math.sin(a * 3 + i * 0.2) * 0.3, z: c.z + Math.sin(a + i * 0.24) * 2 }, y, 0); }, () => L.forEach(([e], i) => depois(i * 2, p, () => { const de = { ...e.location, y: e.location.y + 0.45 }; apaga(e); const { alvo, ponto } = mira(p, 40), T = emVolta(p, alvo?.location ?? ponto, 9), t = i < 3 || !T.length ? alvo : T[i % T.length]; som(d, "vidro", de, 0.7, 1.3 + i * 0.05); atira(p, { tipo: "cristal", cor: "vidro", escala: 1, de, dir: menos(t ? peito(t) : ponto, de), alvo: t, gira: 0.35, vel: 1.8, vida: 46, raio: 0.9, bate: (e2, l) => fere(p, e2, 7), fim: (l, hit) => { if (hit) { part(d, "explode", l, "vidro", 18, 1.2); part(d, "risco", l, "vidro", 14, 1.1); som(d, "vidro", l, 0.8, 1.7); for (const x of emVolta(p, l, 2.4)) fere(p, x, 4); } } }); }))); }
function trovao(p) { const m = mira(p, 40), d = p.dimension, c = m.alvo?.location ?? pe(p, m.ponto), L = [c, ...emVolta(p, c, 11).filter((e) => e.id !== m.alvo?.id).slice(0, 5).map((e) => e.location)]; gesto(p, "ergue", 0.2); L.forEach((l, i) => depois(5 + i * 4, p, () => { peca(d, "raio", l, { yaw: Math.random() * 360 - 180, vida: 0.45, cor: COR.ouro[0] }); estouro(p, l, 3.2, i ? 13 : 19, "ouro", { som: "trovao", tom: 0.9 + i * 0.06, buraco: i ? 0 : 1.8 }); })); }
function peso(p) { const { ponto } = mira(p, 28), c = pe(p, ponto), d = p.dimension, alto = { x: c.x, y: c.y + 4, z: c.z }; gesto(p, "ergue", 0.3); som(d, "peso", c, 1.5, 1); peca(d, "eclipse", { ...alto, y: alto.y - 0.6 }, { escala: 1.3, vida: 2.4, cor: COR.sombra[0] }); peca(d, "marca", { ...c, y: c.y + 0.05 }, { escala: 7, vida: 2.4, cor: COR.sombra[0] });
  repete(p, 22, 2, (i) => { if (i % 3 === 0) part(d, "suga", alto, "sombra", 22, 5); for (const e of emVolta(p, c, 9)) { const q = menos(alto, e.location); tentar(() => { e.clearVelocity(); e.applyKnockback({ x: q.x * 0.22, z: q.z * 0.22 }, Math.max(-0.2, Math.min(0.5, q.y * 0.16))); }); } }, () => { for (const e of emVolta(p, alto, 8)) empurra(e, 0.01, 0, 0.01, -2.2); depois(4, p, () => estouro(p, c, 7, 22, "sombra", { buraco: 3.4 })); }); }
function eclipse(p) {
  const d = p.dimension; gesto(p, "ergue", 0.3); est(p).ocupado = agora() + 56; intocavel(p, 56); som(d, "eclipse", p.location, 2, 1); const alto = () => ({ x: p.location.x, y: p.location.y + 4.2, z: p.location.z }), bola = peca(d, "eclipse", alto(), { escala: 4, vida: 3, cor: COR.sombra[0] });
  repete(p, 48, 1, (i) => { const l = alto(); mexe(bola, l); if (i % 4 === 0) { part(d, "suga", { ...l, y: l.y + 2 }, "sombra", 26, 5); part(d, "risco", { ...l, y: l.y + 2 }, "furia", 8, 1.4); } if (i % 12 === 0) treme(p, 0.2 + i * 0.012, 0.5); ef(p, "slowness", 4, 3); }, () => {
    const l = { ...alto(), y: alto().y + 2 }, { ponto } = mira(p, 60); apaga(bola); som(d, "punho", l, 2, 0.4); let foi = false; const solta = (q) => { if (foi) return; foi = true; estouro(p, q, 11, 46, "sombra", { som: "explosao_grande", buraco: 7, queima: 6 }); part(d, "clarao", q, "vidro", 1, 18); ang(8, (a, i) => daqui(i * 2, () => part(d, "fumaca", { x: q.x + Math.cos(a) * 6, y: q.y + 1, z: q.z + Math.sin(a) * 6 }, "fumaca", 14, 1.6))); cancelaTiros(d, q, 11, p.id); };
    atira(p, { tipo: "eclipse", cor: "sombra", escala: 3.4, de: l, dir: menos(ponto, l), vel: 1.3, vida: 60, raio: 2, bate: (_, q) => solta(q), fim: (q) => solta(q), anda: (q) => part(d, "risco", q, "sombra", 8, 1.6) }); });
}
function danca(p) {
  const d = p.dimension, volta = { ...p.location }, L = emVolta(p, volta, 18).sort((a, b) => dist(a.location, volta) - dist(b.location, volta)).slice(0, 10); if (!L.length) { aviso(p, "§7Nenhum inimigo por perto"); return false; }
  const n = L.length < 4 ? 8 : L.length + 2; intocavel(p, n * 5 + 20); est(p).ocupado = agora() + n * 5 + 8; som(d, "furia", volta, 0.8, 1.3); repete(p, n, 5, (i) => { const e = L.filter(vivo)[i % Math.max(1, L.filter(vivo).length)]; if (!e || e.dimension.id !== d.id) return; const q = atras(p, e); if (q) some(p, q, e.getHeadLocation()); gesto(p, "k" + (i % 5), 0.08); const c = peito(e); for (const s of [1, -1]) peca(d, "corte", { x: c.x, y: c.y - 0.7, z: c.z }, { yaw: p.getRotation().y, rola: s * (25 + (i * 37) % 60), sentido: s, escala: 1.7, vida: 0.35, cor: COR.furia[0] }); fere(p, e, 14); part(d, "risco", c, "furia", 26, 1.6); som(d, "corte_forte", c, 1, 1 + (i % 4) * 0.08); }, () => { tentar(() => p.teleport(volta)); gesto(p, "guarda", 0.2); depois(8, p, () => { paraGesto(p); som(d, "saca", p.location, 1, 0.8); for (const e of L) if (vivo(e)) { estouro(p, e.location, 2.4, 10, "furia"); } }); });
}
function horizonte(p) {
  const d = p.dimension; gesto(p, "saque", 0.15); som(d, "saca", p.location, 1.2, 0.7); part(d, "suga", peito(p), maos(p), 40, 2.6); est(p).ocupado = agora() + 14;
  depois(6, p, () => { const v = p.getViewDirection(), c = naFuria(p) ? "furia" : "brasa", de = soma(p.getHeadLocation(), v, 1.5); de.y -= 0.4; som(d, "corte_forte", p.location, 2, 0.6); treme(p, 0.7, 0.4); meiaLua(p, 0, 3, c);
    atira(p, { tipo: "corte", cor: c, escala: 4.6, de, dir: v, vel: 1.6, vida: 30, raio: 5.4, atravessa: true, fantasma: true, bate: (e, l) => { fere(p, e, 30); part(d, "risco", peito(e), c, 30, 1.8); som(d, "acerta", l, 1.2, 0.8); }, anda: (l, w) => { talho(p, d, l, w, 5); part(d, "brasa", l, c, 14, 3.5); part(d, "risco", l, c, 6, 2); } }); });
}

export const CATEGORIAS = { ninjutsu: ["§3Ninjutsu", "Brasa, sombra e aço."], sopro: ["§aSopro", "A força que corre por dentro."], guardioes: ["§6Guardiões", "Os poderes dos seis guardiões do vale."], furia: ["§cFúria", "Quando a raiva escolhe por você."] };
const P = (cat, nome, desc, cd, f) => ({ cat, nome, desc, cd, f });
export const PODERES = {
  jato: P("ninjutsu", "Brasa Azul", "Sopro de fogo azul", 5, jato), roda: P("ninjutsu", "Roda de Brasa", "Anel de chamas em volta", 7, roda), passo: P("ninjutsu", "Passo de Sombra", "Surge nas costas do alvo cortando", 3, passo), chuva: P("ninjutsu", "Chuva de Agulhas", "Área crivada de aço", 10, chuva), clones: P("ninjutsu", "Vultos", "Nove vultos retalham o alvo", 10, clones), fumaca: P("ninjutsu", "Fumaça", "Some e cega quem está perto", 14, fumaca), corrente: P("ninjutsu", "Corrente", "Puxa o alvo até você", 5, corrente),
  palma: P("sopro", "Palma Penetrante", "Punho gigante que atravessa tudo", 6, palma), cem: P("sopro", "Cem Punhos", "Tempestade de socos", 9, cem), pulso: P("sopro", "Pulso Vital", "Cura você e os amigos", 15, pulso), sentir: P("sopro", "Sentir o Fluxo", "Mostra todo inimigo por perto", 15, sentir),
  raizes: P("guardioes", "Raízes", "Prende e espreme", 11, raizes), mare: P("guardioes", "Maré", "Onda que arrasta tudo", 10, mare), vidro: P("guardioes", "Estrela de Vidro", "Oito cristais que perseguem", 9, vidro), trovao: P("guardioes", "Trovão", "Raios em cadeia", 9, trovao), peso: P("guardioes", "Peso do Céu", "Ergue todos e esmaga", 14, peso), eclipse: P("guardioes", "Eclipse", "O maior de todos: apaga o lugar", 35, eclipse),
  furia: P("furia", "Fúria", "Dano 1,8x e tudo que vier volta", 1, enfurece), danca: P("furia", "Dança Final", "Corta cada inimigo em volta", 16, danca), horizonte: P("furia", "Corte do Horizonte", "Um corte que parte o terreno", 13, horizonte),
};
export const falta = (p, x) => (x.cat === "sopro" && !sabeSopro(p) ? `§8Aprenda o Sopro (${Math.floor(treino(p))}%)` : x.f === enfurece && !naFuria(p) ? `§8Raiva: ${Math.floor(raiva(p))}% (precisa de 30%)` : "");
export function conjura(p, id) {
  const x = PODERES[id]; if (!x || !ativo(p) || !podeAgir(p) || !vivo(p)) return; if (x.cat === "sopro" && !sabeSopro(p)) return aviso(p, `§7Você ainda não domina o Sopro (${Math.floor(treino(p))}%)`);
  if ((est(p).ocupado ?? 0) > agora()) return; const r = recarga(p, id); if (r) return aviso(p, `§7${x.nome}: ${segundos(r)}s`);
  if (x.f(p) === false) return; recarregar(p, id, naFuria(p) && x.f !== enfurece ? x.cd * 0.6 : x.cd); if (x.f !== enfurece) aviso(p, `${CATEGORIAS[x.cat][0].slice(0, 2)}§l${x.nome}`);
}
void N;
