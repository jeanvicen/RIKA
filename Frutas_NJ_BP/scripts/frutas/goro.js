import { soma, sobe, norma, menos, r, dist, ef, vira } from "../nucleo/base.js";
import { transforma, desperta, disco, roda_ } from "./comum.js";
import { contexto, multDe } from "../nucleo/golpes.js";
const E = { causa: "lightning" };
/** pilar de raio no chão */
export function raio(c, pos, d, area = 2.5, esc = 1) { const q = c.chao(pos, 6, 20); c.peca("trovao", q, { escala: esc, vida: 0.45, cor: "raio" }); c.part("raiozinho", sobe(q, 0.6), 8, 1.2); c.part("clarao", sobe(q, 0.5), 1, area); c.area(q, area, d, { ...E, joga: 0.4 }); c.som("ambient.weather.thunder", q, 0.5, r(1.1, 1.4)); return q; }
const pula = (c, e, d, n) => { const ja = new Set(); let a = e, de = sobe(c.p.location, 1.2); for (let i = 0; i < n && a; i++) { ja.add(a.id); const at = sobe(a.location, 1), alvo = a; c.risco(de, at, "raiozinho", 4, 2, 0.15); c.depois(1 + i * 2, () => c.fere(alvo, d * 0.85 ** i, E)); de = at; a = c.perto(at, 6).filter((x) => !ja.has(x.id))[0]; } };
export default {
  golpes: {
    vari(p, c) { const m = c.mira(12); if (m.e) pula(c, m.e, 11, 5); else c.risco(sobe(p.location, 1.2), m.pos, "raiozinho", 5, 2, 0.2); },
    hino(p, c) { c.projetil({ peca: "ave", escala: 1.6, vel: 1.8, alc: 30, raio: 1.9, dano: 14, op: E, rastro: "raiozinho", aoBater: (at) => { raio(c, at, 8); c.estouro(at, 2.6); } }); },
    kiten(p, c) { c.projetil({ peca: "fera", escala: 1.9, vel: 1.3, alc: 24, raio: 2, dano: 15, op: E, fura: true, chao: true, alto: 1, dir: c.frente, rastro: "raiozinho", aoBater: (at) => c.estouro(at, 2.5) }); },
    jamboule(p, c) { c.projetil({ peca: "dragao", escala: 2, vel: 1.2, alc: 32, raio: 2.6, dano: 18, op: E, fura: true, rastro: "raiozinho", essencial: true, aoBater: (at) => { for (let k = 0; k < 3; k++) c.depois(k * 4, () => raio(c, disco(at, 3), 12, 3, 1.1)); c.estouro(at, 5); c.area(at, 5, 20, { ...E, joga: 1.2 }); c.treme(at, 0.8, 0.5); c.buraco(at, 3); } }); },
    elthor(p, c) { const at = c.chao(c.mira(40).pos, 6, 24); c.peca("nuvem", sobe(at, 16), { escala: 3, vida: 1.8, cor: "treva" }); c.part("suga", sobe(at, 1), 14, 4); c.depois(10, () => { c.peca("pilar", at, { escala: 4.5, vida: 0.9, essencial: true }); raio(c, at, 1, 1, 1.6); c.peca("anel", at, { escala: 7, vida: 0.8 }); c.area(at, 5.5, 40, { ...E, joga: 1.2, sobe: 0.6 }); c.treme(at, 1, 0.6, 40); c.som("random.explode", at, 1, 0.8); c.buraco(at, 3.6, 0.9); }); },
    mamaragan(p, c) { c.peca("nuvem", sobe(p.location, 15), { escala: 7, vida: 5, cor: "treva", essencial: true }); c.durante(100, 5, (i) => { const l = c.perto(p.location, 16), e = i % 2 && l.length ? l[i % l.length] : null; raio(c, e ? e.location : disco(p.location, 15), 14, 2.6, r(0.9, 1.3)); if (i % 4 === 0) c.buraco(disco(p.location, 13), 1.6); }); },
    kari(p, c) { c.defende(5, { corta: 0.5, para: true, joga: 1.2 }); ef(p, "speed", 100, 2); c.peca("esfera", sobe(p.location, 1), { escala: 2.6, vida: 0.7 }); c.area(p.location, 5, 12, { ...E, joga: 1.8, sobe: 0.5 }); c.durante(100, 10, () => { c.part("raiozinho", sobe(p.location, 1), 6, 0.9); for (const e of c.perto(p.location, 3)) c.fere(e, 4, E); }); },
    relampago(p, c) { const de = sobe(p.location, 1), m = c.mira(24, 1), at = m.e ? soma(m.pos, c.frente, -1.5) : m.pos; if (!c.vai(at)) return false; const ate = sobe(p.location, 1); c.risco(de, ate, "raiozinho", 8, 3, 0.3); c.part("clarao", de, 1, 1.4); c.peca("trovao", p.location, { escala: 0.7, vida: 0.3 }); c.area(p.location, 2.6, 8, E); },
    amaru: (p, c) => transforma(p, c, "goro_corpo", () => raio(c, p.location, 10, 4, 1.4)),
    despertar(p, c) { return desperta(p, c, "goro_desperto", "§e§lDEUS DO TROVÃO", "§fO céu é seu quintal", (l) => { for (let k = 0; k < 6; k++) c.depois(k * 4, () => raio(c, disco(l, 8), 12, 3, 1.3)); }); },
    raigo(p, c) { const at = c.chao(c.mira(40).pos, 6, 24), e = c.peca("esfera", sobe(at, 30), { escala: 10, vida: 4.6, cor: "treva", essencial: true }); c.durante(44, 1, (i) => { c.leva(e, sobe(at, 30 - i * 0.58)); if (i % 5 === 0) { c.part("raiozinho", sobe(at, 28 - i * 0.58), 16, 9); raio(c, disco(at, 11), 8, 2.4); } }, () => { c.tira(e); c.estouro(at, 15, "raio"); c.peca("esfera", at, { escala: 12, vida: 0.9, cor: "raio", essencial: true }); c.peca("anel", at, { escala: 18, vida: 1.4, essencial: true }); c.area(at, 15, 88, { ...E, joga: 2.2, sobe: 0.9 }); c.treme(at, 1.9, 1.6, 60); c.som("random.explode", at, 1, 0.45); c.buraco(at, 9.5, 0.55); }); },
  },
  tick(p, j, t) { if (!j.desp) return; const c = contexto(p, multDe(p), "raio"); if (t % 80 < 10) c.peca("nuvem", sobe(p.location, 12), { escala: 4, vida: 4, cor: "treva" }); if (t % 20 < 10) { const l = c.perto(p.location, 14); if (l.length) raio(c, l[Math.floor(r(l.length))].location, 10, 2.2); } },
  soco(p, e, j) { if (j.forma) pula(contexto(p, multDe(p), "raio"), e, 4, 3); },
};
