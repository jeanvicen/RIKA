// A espada: sete cortes seguidos ao bater e as dez formas da Respiração da Sakura.
import { world, system, EntitySwingSource } from "@minecraft/server";
import { est, tentar, desperto, mao, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, apontar, inimigos, naMira, pontoMira, ferir, area, repetir, depois, empurrar, paraLonge, tremer, linha, cabe, ef, aviso, sorte, giroDe, levar } from "./nucleo.js";
import { acao, ehLamina } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";

/** quem está no arco à frente dele */
export function noArco(p, alcance, abertura = 0.1, v = p.getViewDirection()) { const o = acima(p.location, 1); return inimigos(p, soma(o, v, alcance / 2), alcance).filter((e) => { const d = sub(peito(e), o), h = Math.hypot(d.x, d.y, d.z); return h < 1.6 || (h <= alcance + 0.8 && (d.x * v.x + d.y * v.y + d.z * v.z) / h > abertura); }); }
export function risco(p, v, dir, escala = 1, ticks = 7) { const e = visual(p.dimension, "corte", v, ticks, { dir, escala }); fx(p.dimension, "petalas", v); return e; }
/** @type {any[][]} */
const JEITO = [["corte1", 1, 3.4], ["corte2", 1, 3.4], ["corte5", 1.3, 3.6], ["corte6", 1.5, 3.6], ["corte3", 1.3, 3.8], ["corte4", 1.4, 3.8], ["corte7", 2.4, 4.6]];
world.afterEvents.playerSwingStart.subscribe(({ player: p, swingSource, heldItemStack }) => tentar(() => {
  if (!ehLamina(heldItemStack?.typeId) || (swingSource !== EntitySwingSource.Attack && swingSource !== EntitySwingSource.Mine)) return;
  const s = est(p), t = system.currentTick; if (s.forma || s.fora || s.gigante || s.pose || t < (s.golpeAte ?? 0)) return;
  const i = t < s.comboAte ? s.combo : 0, [nome, forca, alcance] = JEITO[i]; s.combo = (i + 1) % JEITO.length; s.golpeAte = t + (i === 6 ? 13 : 7); s.comboAte = s.golpeAte + 24;
  acao(p, nome); const v = p.getViewDirection(), d = p.dimension; som(d, "item.trident.throw", p.location, 1.5 + i * 0.05, 0.6);
  if (i === 6) p.applyKnockback({ x: v.x * 1.1, z: v.z * 1.1 }, 0.36); else if (p.isOnGround && !p.isSneaking) p.applyKnockback({ x: v.x * 0.35, z: v.z * 0.35 }, 0.02);
  depois(i === 6 ? 7 : 3, () => {
    if (!p.isValid) return; const w = p.getViewDirection(), c = soma(acima(p.location, 1.05), w, 1.3); risco(p, c, w, i === 6 ? 1.5 : 1);
    for (const e of noArco(p, alcance)) { ferir(p, e, 7 * forca); empurrar(e, frente(p), 0.35 * forca, i === 2 ? 0.7 : 0.18); }
    if (i === 6) { fx(d, "onda", p.location); som(d, "random.explode", p.location, 1.7, 0.4); area(p, p.location, 3.6, 8, { joga: 1.2 }); tremer(p, 0.15, 0.2); }
  });
}, "combo"));

const C = "Respiração da Sakura", I = "espada_sakura";
const forma = (n, id, nome, desc, f, cd, icone = I) => poder(C, id, `${n}ª Forma: ${nome}`, desc, icone, (p) => { if (!ehLamina(mao(p)?.typeId)) aviso(p, "§dA lâmina nasce das pétalas"); f(p); }, cd);
/** avança cortando tudo no caminho */
function avancar(p, dir, forca, ticks, dano, op = {}) {
  const pegos = new Set(); p.applyKnockback({ x: dir.x * forca, z: dir.z * forca }, op.cima ?? 0.08);
  repetir(p, ticks, 1, (i) => { fx(p.dimension, "rastro", acima(p.location, 1)); if (i % 3 === 0) risco(p, acima(p.location, 1.1), dir, op.escala ?? 1); for (const e of inimigos(p, acima(p.location, 0.8), 3)) if (!pegos.has(e.id)) { pegos.add(e.id); ferir(p, e, dano); empurrar(e, dir, 0.6, 0.35); } }, op.fim);
}
forma(1, "f1", "Primeiro Botão", "Avança num sopro e corta tudo no caminho", (p) => { acao(p, "estocada"); som(p.dimension, "item.trident.riptide_2", p.location, 1.6, 0.8); est(p).intocavel = system.currentTick + 8; avancar(p, frente(p), 4.4, 8, 20); }, 20);
forma(2, "f2", "Dança das Mil Pétalas", "Gira em cortes por todos os lados", (p) => { acao(p, "danca"); som(p.dimension, "item.trident.return", p.location, 1.4, 0.9); repetir(p, 16, 1, (i) => { const a = i * 0.9, v = { x: Math.cos(a), y: sorte(-0.2, 0.25), z: Math.sin(a) }; if (i % 2 === 0) risco(p, soma(acima(p.location, 1.1), v, 1.8), v, 1.2); if (i % 4 === 0) area(p, p.location, 4.8, 7, { joga: 0.3, cima: 0.2 }); }); }, 36);
forma(3, "f3", "Corte do Silêncio", "Iai: some, aparece do outro lado e o corte vem depois", (p) => {
  acao(p, "iai"); const s = est(p), d = p.dimension; s.intocavel = system.currentTick + 30; ef(p, "slowness", 0.7, 6); som(d, "beacon.power", p.location, 2, 0.4);
  depois(14, () => { if (!p.isValid) return; const v = frente(p), de = { ...p.location }, l = inimigos(p, soma(de, v, 7), 9).filter((e) => { const x = sub(e.location, de), k = x.x * v.x + x.z * v.z; return k > 0 && k < 15 && Math.hypot(x.x - v.x * k, x.z - v.z * k) < 2.6; });
    let para = de; for (let k = 13; k > 1; k--) { const q = cabe(d, soma(de, v, k)); if (dist(q, soma(de, v, k)) < 3) { para = q; break; } }
    p.teleport(para); linha(d, acima(de, 1), acima(para, 1), "rastro", 0.35); som(d, "item.trident.riptide_3", para, 1.8, 0.9);
    depois(9, () => { for (const e of l) if (e.isValid) { risco(p, peito(e), { x: -v.z, y: 0.3, z: v.x }, 1.6, 9); ferir(p, e, 42); fx(d, "estouro", peito(e)); } if (l.length) { som(d, "random.anvil_land", para, 2, 0.5); tremer(p, 0.2, 0.2); } }); });
}, 60);
forma(4, "f4", "Chuva de Lâminas", "Lâminas de pétala caem do céu onde você olha", (p) => { acao(p, "conjurar"); const c = pontoMira(p, 40), d = p.dimension; visual(d, "selo", acima(c, 0.06), 60, { escala: 5 }); repetir(p, 26, 2, () => { const q = { x: c.x + sorte(-5, 5), y: c.y + 13, z: c.z + sorte(-5, 5) }; atirar(p, { de: q, dir: { x: 0, y: -1, z: 0 }, dano: 12, vel: 1.7, raio: 1.7, escala: 1.4, trilha: "rastro" }); }); }, 60);
forma(5, "f5", "Lua de Sakura", "Um corte em lua crescente que atravessa tudo", (p) => { acao(p, "corte4"); som(p.dimension, "item.trident.throw", p.location, 0.8, 1); const v = p.getViewDirection(); for (const k of [-0.16, 0, 0.16]) atirar(p, { de: soma(acima(p.location, 1.1), v, 1.5), dir: { x: v.x - v.z * k, y: v.y, z: v.z + v.x * k }, modelo: "corte", escala: k ? 1.6 : 2.8, vel: 1.5, vida: 34, dano: 20, raio: 2.4, fura: true, trilha: "petalas", joga: 0.5 }); }, 28);
forma(6, "f6", "Redemoinho Carmesim", "O corte vira um vendaval que puxa e retalha", (p) => { acao(p, "danca"); const c = pontoMira(p, 26), d = p.dimension, e = visual(d, "tornado", c, 70, { escala: 1.3 }); som(d, "mob.enderdragon.flap", c, 0.7, 1); repetir(p, 34, 2, (i) => { if (e?.isValid) fx(d, "redemoinho", c); for (const x of inimigos(p, c, 8)) { const v = norm(sub(c, x.location)); empurrar(x, { x: v.x - v.z * 0.6, z: v.z + v.x * 0.6 }, 0.6, 0.22); if (i % 4 === 0) ferir(p, x, 7); } }); }, 80);
forma(7, "f7", "Beija-Flor", "Uma rajada de estocadas mais rápida que o olho", (p) => { som(p.dimension, "item.trident.riptide_1", p.location, 1.8, 0.7); repetir(p, 10, 2, (i) => { if (i % 5 === 0) acao(p, "estocada"); const v = p.getViewDirection(), o = soma(acima(p.location, 1.3), { x: sorte(-0.5, 0.5), y: sorte(-0.4, 0.4), z: sorte(-0.5, 0.5) }); atirar(p, { de: soma(o, v, 1), dir: v, vel: 1.9, vida: 5, dano: 0, escala: 1.2, trilha: "rastro" }); for (const e of noArco(p, 6.5, 0.72)) ferir(p, e, 6); }); }, 40);
forma(8, "f8", "Cerejeira Invertida", "Joga todos para o alto e desce com um mortal", (p) => {
  acao(p, "corte5"); const d = p.dimension; for (const e of area(p, p.location, 6, 10)) empurrar(e, { x: 0, z: 0 }, 0, 1.15); p.applyKnockback({ x: 0, z: 0 }, 1.1); fx(d, "redemoinho_grande", p.location); som(d, "item.trident.riptide_2", p.location, 1.2, 1);
  depois(13, () => { if (!p.isValid) return; acao(p, "corte7"); p.applyKnockback({ x: frente(p).x * 0.8, z: frente(p).z * 0.8 }, -1.5); let caiu = false; repetir(p, 20, 1, () => { if (caiu || !p.isOnGround) return; caiu = true; const c = { ...p.location }; visual(d, "flor_gigante", c, 40, { escala: 2 }); fx(d, "explosao", acima(c, 1)); fx(d, "onda", c); som(d, "random.explode", c, 1.2, 0.9); tremer(p, 0.4, 0.4); area(p, c, 7, 26, { joga: 1.4 }); return false; }); });
}, 60);
forma(9, "f9", "Jardim de Cortes", "Dezenas de cortes abrem no ar em volta do alvo", (p) => { acao(p, "corte6"); const a = naMira(p, 40), c = a ? { ...a.location } : pontoMira(p, 24), d = p.dimension; repetir(p, 22, 1, (i) => { const v = norm({ x: sorte(-1, 1), y: sorte(-0.8, 0.8), z: sorte(-1, 1) }), k = a?.isValid ? a.location : c; risco(p, acima(soma(k, { x: sorte(-3, 3), y: sorte(0, 2.4), z: sorte(-3, 3) }), 0.4), v, sorte(0.9, 1.9), 6); if (i % 4 === 0) { area(p, k, 5, 9); som(d, "item.trident.throw", k, sorte(1.4, 2), 0.6); } }); }, 60);
forma(10, "f10", "A Última Primavera", "Todas as formas de uma vez: a mais forte das dez", (p) => {
  const s = est(p), d = p.dimension; s.intocavel = system.currentTick + 70; acao(p, "iai"); ef(p, "slowness", 1.6, 4); visual(d, "selo", acima(p.location, 0.05), 70, { escala: 10 }); som(d, "beacon.activate", p.location, 1.3, 1); fx(d, "chuva_farta", acima(p.location, 7));
  depois(26, () => { if (!p.isValid) return; acao(p, "danca"); const c = { ...p.location }; repetir(p, 24, 1, (i) => { const a = i * 1.7, r = 2 + i * 0.5, v = { x: Math.cos(a), y: sorte(-0.3, 0.3), z: Math.sin(a) }; risco(p, soma(acima(c, 1.4), v, r), v, 2 + i * 0.06, 8); if (i % 6 === 0) { area(p, c, 15, 14); som(d, "item.trident.riptide_1", c, 1.5, 0.9); } }, () => { if (!p.isValid) return; visual(d, "flor_gigante", c, 60, { escala: 5 }); fx(d, "explosao", acima(c, 1.5)); fx(d, "onda", c); som(d, "random.explode", c, 0.7, 1.5); tremer(p, 0.7, 0.7); area(p, c, 17, 46, { joga: 2.4, cima: 0.8 }); }); });
}, 240);
export { giroDe, levar, apontar, desperto, paraLonge };
