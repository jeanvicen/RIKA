// A Katana Sakura: cada respiração tem a sua sequência de cortes, e aqui moram as dez formas da Respiração da Sakura.
import { world, system, EntitySwingSource } from "@minecraft/server";
import { N, pet, est, tentar, mao, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, apontar, inimigos, naMira, pontoMira, ferir, area, repetir, depois, empurrar, paraLonge, puxar, tremer, linha, cabe, ef, aviso, sorte, giroDe, levar, GOLPE, desperto } from "./nucleo.js";
import { acao, ehLamina, firme } from "./passos.js";
import { sacar, segura, nua, estilo, corDe, tinta, limpo } from "./bainha.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";
import { LUTA } from "./dados.js";

/** quem está no arco à frente dele */
export function noArco(p, alcance, abertura = 0.1, v = p.getViewDirection()) { const o = acima(p.location, 1); return inimigos(p, soma(o, v, alcance / 2), alcance).filter((e) => { const d = sub(peito(e), o), h = Math.hypot(d.x, d.y, d.z); return h < 1.6 || (h <= alcance + 0.8 && (d.x * v.x + d.y * v.y + d.z * v.z) / h > abertura); }); }
/** o rastro de luz do corte: inc inclina a meia-lua (graus), vira faz ela varrer para o outro lado */
export function risco(p, v, dir, escala = 1, { cor = "", inc = sorte(-40, 40), vira = false, ticks = 11 } = {}) { return visual(p.dimension, "risco" + cor, v, ticks, { dir, escala, tam: 32 + (inc + (vira ? 180 : 0)) / 6 }); }
/** a batida de luz em quem levou o corte */
export function talho(p, e, cor = "") { const v = peito(e), c = tinta(cor); fx(p.dimension, "clarao_" + c, v); fx(p.dimension, "fagulha_" + c, v); fx(p.dimension, "petalas", v); }
export function acertar(p, l, dano, cor, joga = 0.3, cima = 0.16) { for (const e of l) { talho(p, e, cor); ferir(p, e, dano, { quieto: true }); if (e.isValid) empurrar(e, frente(p), joga, cima); } return l.length; }
const VIRA = new Set(["volta", "ergue"]), SOM = { leve: ["item.trident.throw", 1.7], pesado: ["mace.smash_air", 0.9] };
/** um golpe da sequência */
export function cortar(p) {
  const s = est(p), t = system.currentTick, k = estilo(p), l = LUTA[k], n = l.seq.length, cor = corDe(p), d = p.dimension; if (s.arma !== k) { s.arma = k; s.combo = 0; s.ultimo = -2; }
  const i = t < (s.comboAte ?? 0) ? s.combo : 0, /** @type {any[]} */ [nome, hit, emenda, trava, alcance, forca, inc, g] = l.seq[i], segue = t - (s.corteEm ?? -99) <= (s.emenda ?? 12) + 2;
  acao(p, i === 0 && s.ultimo === -1 && segue ? l.c + "0s" : segue && s.ultimo === (i - 1 + n) % n ? nome + "c" : nome);
  segura(p); s.ultimo = i; s.corteEm = t; s.emenda = emenda; s.golpeAte = t + trava; s.comboAte = t + trava + 22; s.combo = (i + 1) % n; const v = p.getViewDirection(), f = frente(p), final = i === n - 1, /** @type {any[]} */ peso = forca >= 1.9 ? SOM.pesado : SOM.leve; som(d, peso[0], p.location, peso[1] + i * 0.05, 0.6);
  // só avança se houver alguém logo à frente, e nunca para um buraco
  const perto_ = noArco(p, alcance + 2.5, 0.5, v)[0]; if (perto_ && p.isOnGround && !p.isSneaking && dist(perto_.location, p.location) > 1.9 && firme(p, f, 3)) p.applyKnockback({ x: f.x * (final ? 0.95 : 0.5), z: f.z * (final ? 0.95 : 0.5) }, g === "mortal" || g === "martelo" ? 0.34 : 0.03); else if ((g === "mortal" || g === "martelo") && p.isOnGround) p.applyKnockback({ x: 0, z: 0 }, 0.34);
  const golpe = (alc, dano, giro) => { if (!p.isValid) return; const w = p.getViewDirection(); risco(p, soma(acima(p.location, 1.05), w, giro ? 0.4 : 1), w, (alc / 3.1) * (giro ? 1.05 : 1), { cor, inc, vira: VIRA.has(g) }); if (giro) risco(p, acima(p.location, 1.05), { x: -w.x, y: 0, z: -w.z }, alc / 3.1, { cor, inc: -inc }); acertar(p, giro ? inimigos(p, acima(p.location, 1), alc) : noArco(p, alc, g === "fura" ? 0.6 : 0.1), dano, cor, 0.3 * forca, g === "sobe" ? 0.6 : 0.16); };
  if (g === "moinho") return repetir(p, 3, 2, (x) => { depois(1, () => golpe(alcance, 3.4 * forca, false)); if (x) som(d, "item.trident.throw", p.location, 1.8, 0.4); });
  depois(hit, () => { golpe(alcance, 7 * forca, g === "gira"); if (g === "fura" && p.isValid) { const w = p.getViewDirection(), o = acima(p.location, 1.3); for (let x = 1; x < alcance; x += 0.8) fx(d, "fagulha_" + tinta(cor), soma(o, w, x)); } if (final && p.isValid) { fx(d, "sopro_" + tinta(cor), p.location); const q = soma(p.location, f, 1.8); fx(d, "estouro", acima(q, 0.8)); fx(d, "onda", q); visual(d, "flor_gigante", q, 16, { escala: 0.55 }); som(d, "random.explode", p.location, 1.7, 0.35); acertar(p, inimigos(p, soma(p.location, f, 1.6), 3), 4 * forca, cor, 1.1, 0.35); tremer(p, 0.12, 0.2); } });
}
/** o primeiro golpe é o próprio saque */
export function saque(p, alvo) { const cor = corDe(p), hit = sacar(p); if (!hit) return; depois(hit, () => { if (!p.isValid) return; const w = p.getViewDirection(), q = noArco(p, 4.6, 0); if (alvo?.isValid && !q.some((e) => e.id === alvo.id) && dist(alvo.location, p.location) < 6) q.push(alvo); risco(p, soma(acima(p.location, 1.05), w, 1), w, 1.55, { cor, inc: 8, vira: true }); acertar(p, q, 20, cor, 0.5, 0.2); }); }
function bater(p, minerando) {
  const s = est(p), t = system.currentTick, id = mao(p)?.typeId; if (!ehLamina(id) || !limpo(s)) return; if (minerando && !noArco(p, 4, 0.4).length) return;
  if (!nua(id)) return void saque(p); if (t < (s.golpeAte ?? 0)) { if (!s.fila && s.golpeAte - t < 9) { s.fila = true; depois(s.golpeAte - t, () => { s.fila = false; if (p.isValid && nua(mao(p)?.typeId) && limpo(s)) cortar(p); }); } return; }
  cortar(p);
}
world.afterEvents.playerSwingStart.subscribe(({ player: p, swingSource: q }) => tentar(() => { if (q === EntitySwingSource.Attack || q === EntitySwingSource.Mine) bater(p, q === EntitySwingSource.Mine); }, "combo"));
// com a lâmina ainda guardada quem fere é o corte do saque, não o toque na bainha
GOLPE.push((p, ev) => { const id = mao(p)?.typeId; if (!ehLamina(id) || nua(id) || !limpo(est(p))) return; ev.cancel = true; const e = ev.hurtEntity; system.run(() => p.isValid && saque(p, e)); });

const C = "Respiração da Sakura", I = "espada_sakura";
const forma = (n, id, nome, desc, f, cd, icone = I) => poder(C, id, `${n}ª Forma: ${nome}`, desc, icone, (p) => { segura(p); f(p); }, cd);
/** avança cortando tudo no caminho */
export function avancar(p, dir, forca, ticks, dano, op = {}) {
  const pegos = new Set(); p.applyKnockback({ x: dir.x * forca, z: dir.z * forca }, op.cima ?? 0.08);
  repetir(p, ticks, 1, (i) => { fx(p.dimension, "rastro", acima(p.location, 1)); if (i % 2 === 0) risco(p, acima(p.location, 1.1), dir, op.escala ?? 1.1, { cor: op.cor, vira: i % 4 === 0 }); for (const e of inimigos(p, acima(p.location, 0.8), 3)) if (!pegos.has(e.id)) { pegos.add(e.id); acertar(p, [e], dano, op.cor, 0.6, 0.35); } }, op.fim);
}
forma(1, "f1", "Primeiro Botão", "Avança num sopro e corta tudo no caminho", (p) => { acao(p, "estocada"); som(p.dimension, "item.trident.riptide_2", p.location, 1.6, 0.8); est(p).intocavel = system.currentTick + 8; avancar(p, frente(p), 4.4, 8, 20); }, 20);
forma(2, "f2", "Dança das Mil Pétalas", "Gira em cortes por todos os lados", (p) => { acao(p, "danca"); som(p.dimension, "item.trident.return", p.location, 1.4, 0.9); repetir(p, 18, 1, (i) => { const a = i * 0.9, v = { x: Math.cos(a), y: sorte(-0.2, 0.25), z: Math.sin(a) }; if (i % 2 === 0) risco(p, soma(acima(p.location, 1.1), v, 1.2), v, 1.7, { inc: sorte(-20, 20) }); if (i % 6 === 0) fx(p.dimension, "redemoinho", p.location); for (const e of inimigos(p, p.location, 8)) puxar(e, p.location, 0.7, 2.4); if (i % 4 === 1) acertar(p, inimigos(p, p.location, 6.5), 8, "", 0, 0.1); }); }, 36);
forma(3, "f3", "Corte do Silêncio", "Iai: some, aparece do outro lado e o corte vem depois", (p) => {
  acao(p, "iai"); const s = est(p), d = p.dimension; s.intocavel = system.currentTick + 30; ef(p, "slowness", 0.7, 6); som(d, "beacon.power", p.location, 2, 0.4);
  depois(14, () => { if (!p.isValid) return; const v = frente(p), de = { ...p.location }, l = inimigos(p, soma(de, v, 7), 9).filter((e) => { const x = sub(e.location, de), k = x.x * v.x + x.z * v.z; return k > 0 && k < 15 && Math.hypot(x.x - v.x * k, x.z - v.z * k) < 2.6; });
    let para = de; for (let k = 13; k > 1; k--) { const q = cabe(d, soma(de, v, k)); if (dist(q, soma(de, v, k)) < 3) { para = q; break; } }
    p.teleport(para); linha(d, acima(de, 1), acima(para, 1), "rastro", 0.35); som(d, "item.trident.riptide_3", para, 1.8, 0.9);
    depois(9, () => { for (const e of l) if (e.isValid) { risco(p, peito(e), { x: -v.z, y: 0.3, z: v.x }, 1.8); ferir(p, e, 42); fx(d, "estouro", peito(e)); } if (l.length) { som(d, "random.anvil_land", para, 2, 0.5); tremer(p, 0.2, 0.2); } }); });
}, 60);
forma(4, "f4", "Chuva de Lâminas", "Lâminas de pétala caem do céu onde você olha", (p) => { acao(p, "conjurar"); const c = pontoMira(p, 40), d = p.dimension; visual(d, "selo", acima(c, 0.06), 60, { escala: 5 }); repetir(p, 26, 2, () => { const q = { x: c.x + sorte(-5, 5), y: c.y + 13, z: c.z + sorte(-5, 5) }; atirar(p, { de: q, dir: { x: 0, y: -1, z: 0 }, dano: 12, vel: 1.7, raio: 1.7, escala: 1.4, trilha: "rastro" }); }); }, 60);
forma(5, "f5", "Lua de Sakura", "Um corte em lua crescente que atravessa tudo", (p) => { acao(p, "es5"); som(p.dimension, "item.trident.throw", p.location, 0.8, 1); const v = p.getViewDirection(); for (const k of [-0.16, 0, 0.16]) atirar(p, { de: soma(acima(p.location, 1.1), v, 1.5), dir: { x: v.x - v.z * k, y: v.y, z: v.z + v.x * k }, modelo: "corte", escala: k ? 1.6 : 2.8, vel: 1.5, vida: 34, dano: 20, raio: 2.4, fura: true, trilha: "petalas", joga: 0.5 }); }, 28);
forma(6, "f6", "Redemoinho Carmesim", "O corte vira um vendaval que puxa e retalha", (p) => { acao(p, "danca"); const c = pontoMira(p, 26), d = p.dimension, e = visual(d, "tornado", c, 70, { escala: 1.3 }); som(d, "mob.enderdragon.flap", c, 0.7, 1); repetir(p, 34, 2, (i) => { if (e?.isValid) fx(d, "redemoinho", c); for (const x of inimigos(p, c, 8)) { const v = norm(sub(c, x.location)); empurrar(x, { x: v.x - v.z * 0.6, z: v.z + v.x * 0.6 }, 0.6, 0.22); if (i % 4 === 0) ferir(p, x, 7); } }); }, 80);
forma(7, "f7", "Beija-Flor", "Uma rajada de estocadas mais rápida que o olho", (p) => { som(p.dimension, "item.trident.riptide_1", p.location, 1.8, 0.7); repetir(p, 10, 2, (i) => { if (i % 3 === 0) acao(p, i ? "ta0c" : "ta0"); const v = p.getViewDirection(), o = soma(acima(p.location, 1.3), { x: sorte(-0.5, 0.5), y: sorte(-0.4, 0.4), z: sorte(-0.5, 0.5) }); atirar(p, { de: soma(o, v, 1), dir: v, vel: 1.9, vida: 5, dano: 0, escala: 1.2, trilha: "rastro" }); for (const e of noArco(p, 6.5, 0.72)) ferir(p, e, 6); }); }, 40);
forma(8, "f8", "Cerejeira Invertida", "Joga todos para o alto e desce com um mortal", (p) => {
  acao(p, "es2"); const d = p.dimension; for (const e of area(p, p.location, 6, 10)) empurrar(e, { x: 0, z: 0 }, 0, 1.15); p.applyKnockback({ x: 0, z: 0 }, 1.1); fx(d, "redemoinho_grande", p.location); som(d, "item.trident.riptide_2", p.location, 1.2, 1);
  depois(13, () => { if (!p.isValid) return; acao(p, "es6"); p.applyKnockback({ x: frente(p).x * 0.8, z: frente(p).z * 0.8 }, -1.5); let caiu = false; repetir(p, 20, 1, () => { if (caiu || !p.isOnGround) return; caiu = true; const c = { ...p.location }; visual(d, "flor_gigante", c, 40, { escala: 2 }); fx(d, "explosao", acima(c, 1)); fx(d, "onda", c); som(d, "random.explode", c, 1.2, 0.9); tremer(p, 0.4, 0.4); area(p, c, 7, 26, { joga: 1.4 }); return false; }); });
}, 60);
forma(9, "f9", "Jardim de Cortes", "Dezenas de cortes abrem no ar em volta do alvo", (p) => { acao(p, "es3"); const a = naMira(p, 40), c = a ? { ...a.location } : pontoMira(p, 24), d = p.dimension; repetir(p, 22, 1, (i) => { const v = norm({ x: sorte(-1, 1), y: sorte(-0.8, 0.8), z: sorte(-1, 1) }), k = a?.isValid ? a.location : c; risco(p, acima(soma(k, { x: sorte(-3, 3), y: sorte(0, 2.4), z: sorte(-3, 3) }), 0.4), v, sorte(0.9, 1.9)); if (i % 4 === 0) { area(p, k, 5, 9); som(d, "item.trident.throw", k, sorte(1.4, 2), 0.6); } }); }, 60);
forma(10, "f10", "A Última Primavera", "Todas as formas de uma vez: a mais forte das dez", (p) => {
  const s = est(p), d = p.dimension; s.intocavel = system.currentTick + 70; acao(p, "iai"); ef(p, "slowness", 1.6, 4); visual(d, "selo", acima(p.location, 0.05), 70, { escala: 10 }); som(d, "beacon.activate", p.location, 1.3, 1); fx(d, "chuva_farta", acima(p.location, 7));
  depois(26, () => { if (!p.isValid) return; acao(p, "danca"); const c = { ...p.location }; repetir(p, 24, 1, (i) => { const a = i * 1.7, r = 2 + i * 0.5, v = { x: Math.cos(a), y: sorte(-0.3, 0.3), z: Math.sin(a) }; risco(p, soma(acima(c, 1.4), v, r), v, 2 + i * 0.06); if (i % 6 === 0) { area(p, c, 15, 14); som(d, "item.trident.riptide_1", c, 1.5, 0.9); } }, () => { if (!p.isValid) return; visual(d, "flor_gigante", c, 60, { escala: 5 }); fx(d, "explosao", acima(c, 1.5)); fx(d, "onda", c); som(d, "random.explode", c, 0.7, 1.5); tremer(p, 0.7, 0.7); area(p, c, 17, 46, { joga: 2.4, cima: 0.8 }); }); });
}, 240);
export { giroDe, levar, apontar, desperto, paraLonge, linha, N };
