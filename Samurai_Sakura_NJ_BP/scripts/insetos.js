// Os insetos obedecem: borboletas roxas que caçam e curam, vespas, vagalumes e gigantes para montar.
import { system } from "@minecraft/server";
import { N, est, tentar, jogadores, desperto, cfg, setCfg, cada, depois, repetir, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, remover, sumir, apontar, inimigos, ameacas, naMira, pontoMira, ferir, empurrar, puxar, ef, curar, cabe, roda, sorte, aviso, defesa, rio, esfera, muralha, vagalumes } from "./nucleo.js";
import { acao } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";
import { invocar } from "./servos.js";
import { chamarInsetos } from "./aliados.js";
import { borboleta, ateOnde } from "./respiracoes.js";
const C = "Insetos", cor = "_borboleta", QTD = 8, livre = (s) => !s.forma && !s.fora && !s.gigante;

// ---------- Séquito Violeta: fica ligado, cada borboleta voa por conta própria ----------
export const comBorboletas = (p) => cfg(p, "borboletas", false) === true;
export function ligarBorboletas(p, quer = !comBorboletas(p)) { setCfg(p, "borboletas", quer); const s = est(p); if (!quer) { for (const b of s.seq?.l ?? []) sumir(b.e, 4); s.seq = undefined; return aviso(p, "§7As borboletas voltaram para a sombra"); } acao(p, "conjurar"); esfera(p.dimension, acima(p.location, 1), 0.3, 4, { qtd: 70, tempo: 1, cor }); som(p.dimension, "mob.bat.takeoff", p.location, 1.6, 0.8); aviso(p, "§5✿ Séquito Violeta §7elas caçam, envenenam e trazem vida de volta"); }
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (!desperto(p) || !comBorboletas(p) || !livre(s)) { if (s.seq) { for (const b of s.seq.l) remover(b.e); s.seq = undefined; } continue; }
  const d = p.dimension, t = system.currentTick, q = (s.seq ??= { l: [] }); if (q.dim !== d.id) { for (const b of q.l) remover(b.e); q.l = []; q.dim = d.id; } q.l = q.l.filter((b) => b.e.isValid);
  if (q.l.length < QTD && t % 4 === 0) { const v = acima(roda(p.location, 1.5, q.l.length), 1.4), e = visual(d, "borboleta", v, 0, { escala: sorte(0.8, 1.2) }); if (e) q.l.push({ e, v, w: { x: 0, y: 0.1, z: 0 }, f: Math.random() * 6.28, volta: false }); }
  if (t % 10 === 0) q.x = ameacas(p, p.location, 20).slice(0, 4);
  q.l.forEach((b, i) => { b.f += 0.17; const x = q.x?.length ? q.x[i % q.x.length] : undefined, caca = x?.isValid && !b.volta, casa = { x: p.location.x + Math.cos(b.f + i * 0.8) * (1.7 + (i % 3) * 0.5), y: p.location.y + 1.5 + Math.sin(b.f * 1.7 + i) * 0.8, z: p.location.z + Math.sin(b.f + i * 0.8) * (1.7 + (i % 3) * 0.5) }, alvo = caca ? peito(x) : casa, h = dist(alvo, b.v);
    if (h > 40) b.v = { ...casa }; const quer = norm(sub(alvo, b.v)), vel = Math.min(caca ? 0.95 : 0.6, 0.12 + h * 0.3); b.w = { x: b.w.x * 0.72 + quer.x * vel * 0.28, y: b.w.y * 0.72 + quer.y * vel * 0.28 + Math.sin(b.f * 5 + i) * 0.03, z: b.w.z * 0.72 + quer.z * vel * 0.28 }; b.v = soma(b.v, b.w, 2); apontar(b.e, b.v, { x: b.w.x, y: b.w.y * 0.4, z: b.w.z }); if ((t / 2 + i) % 4 === 0) fx(d, "po_borboleta", b.v);
    if (caca && h < 1.7) { ferir(p, x, 7); ef(x, "poison", 4, 1); fx(d, "clarao_borboleta", b.v); b.volta = true; } else if (b.volta && dist(b.v, p.location) < 3) { b.volta = false; curar(p, 1); } });
} }, "séquito violeta");
poder(C, "borboletas", "Séquito Violeta", "Fica ligado: oito borboletas roxas voam com você, caçam sozinhas e trazem vida de volta", "i_borboleta", (p) => ligarBorboletas(p), 10);

poder(C, "i_corpo", "Corpo de Borboletas", "Você se desfaz em borboletas e se junta até 16 blocos à frente", "i_enxame", (p) => {
  const d = p.dimension, de = { ...p.location }, para = ateOnde(p, 16); est(p).intocavel = system.currentTick + 24; acao(p, "danca"); esfera(d, acima(de, 1), 0.3, 3, { qtd: 60, tempo: 0.7, cor }); const n = visual(d, "enxame_roxo", de, 26, { escala: 0.9 }); som(d, "mob.bat.takeoff", de, 1.4, 1);
  depois(6, () => { if (!p.isValid) return; p.teleport(para); rio(d, acima(de, 1), acima(para, 1), { qtd: 90, tempo: 0.8, abre: 1.2, giro: 200, cor }); if (n?.isValid) tentar(() => n.teleport(para), "bando"); esfera(d, acima(para, 1), 3, 0.3, { qtd: 60, tempo: 0.5, cor }); for (let i = 0; i < 4; i++) { const x = inimigos(p, para, 16)[i]; if (x) borboleta(p, acima(roda(de, 1, i * 1.6), 1), { alvo: x }); } });
}, 30);
poder(C, "i_tornado", "Tornado de Borboletas", "Uma coluna roxa anda para onde você olha, ergue e envenena", "i_enxame", (p) => {
  acao(p, "conjurar"); const d = p.dimension; let c = soma(p.location, frente(p), 4); const l = [0, 5, 10].map((y, i) => visual(d, "enxame_roxo", acima(c, y), 0, { escala: 1.2 + i * 0.7 })); som(d, "mob.enderdragon.flap", c, 1.3, 1.6);
  repetir(p, 60, 2, (i) => { const m = pontoMira(p, 32), w = { ...sub(m, c), y: 0 }, h = Math.hypot(w.x, w.z); if (h > 0.4) c = soma(c, w, Math.min(0.8, h) / h); c.y += Math.max(-0.6, Math.min(0.6, m.y - c.y)); l.forEach((e, k) => { if (e?.isValid) apontar(e, acima(c, k * 5), { x: 0, y: 0, z: 1 }); }); if (i % 4 === 0) { muralha(d, c, 2.6, { qtd: 40, tempo: 0.9, giro: 640, alto: 13, cor }); muralha(d, c, 5, { qtd: 20, tempo: 0.8, giro: 420, alto: 4, cor }); } if (i % 3 === 0) for (const e of inimigos(p, c, 7)) { puxar(e, acima(c, 5), 0.9, 1); ferir(p, e, 6); ef(e, "poison", 3, 1); } }, () => { l.forEach((e) => sumir(e, 4)); esfera(d, acima(c, 4), 0.5, 12, { qtd: 120, tempo: 1, cor }); });
}, 110);
poder(C, "i_vespas", "Vespeiro", "Dezesseis vespas furiosas, cada uma no seu alvo", "i_vespa", (p) => { acao(p, "apontar"); const d = p.dimension; som(d, "mob.bee.aggressive", p.location, 0.8, 2); repetir(p, 16, 2, (i) => { const l = inimigos(p, p.location, 32), v = p.getViewDirection(), o = acima(roda(p.location, 1.6, i * 0.8), sorte(0.8, 2.6)); atirar(p, { de: o, dir: { x: v.x + sorte(-0.7, 0.7), y: v.y + sorte(0, 0.7), z: v.z + sorte(-0.7, 0.7) }, alvo: l.length ? l[i % l.length] : naMira(p, 40), modelo: "vespa", escala: 1.2, vel: 1.05, vida: 60, dano: 11, raio: 1.3, curva: 0.34, trilha: "fagulha_trovao", ao: (e) => { ef(e, "poison", 5, 2); ef(e, "slowness", 2, 1); }, fim: () => {} }); }); }, 56);
poder(C, "i_vagalumes", "Noite dos Vagalumes", "Milhares de luzes: você enxerga tudo, e elas cegam e queimam quem é inimigo", "i_vagalume", (p) => { acao(p, "selo"); const d = p.dimension, c = { ...p.location }; ef(p, "night_vision", 60); som(d, "beacon.ambient", c, 1.6, 1); repetir(p, 16, 10, (i) => { if (i % 2 === 0) vagalumes(d, c, 16, 60); for (const e of inimigos(p, c, 16)) { ef(e, "blindness", 2); ef(e, "weakness", 2, 1); vagalumes(d, e.location, 1.4, 8); ferir(p, e, 5); } }, () => { for (const e of p.isValid ? inimigos(p, c, 16) : []) { fx(d, "clarao_trovao", peito(e)); ferir(p, e, 22); empurrar(e, norm(sub(e.location, c)), 0.8, 0.5); } }); }, 160);
poder(C, "i_jardim", "Jardim de Borboletas", "Um bando calmo cura você e os amigos por dez segundos", "i_borboleta", (p) => { acao(p, "selo"); const d = p.dimension, c = { ...p.location }, e0 = visual(d, "borboletas_roxas", c, 204, { escala: 0.9 }); void e0; som(d, "beacon.activate", c, 1.9, 0.8); repetir(p, 20, 10, (i) => { if (i % 3 === 0) esfera(d, acima(c, 1), 1, 7, { qtd: 40, tempo: 1.6, giro: 40, cor }); for (const q of d.getPlayers({ location: c, maxDistance: 9 })) if (q.id === p.id || q.hasTag("njsakura_amigo")) { curar(q, 2); for (const k of ["poison", "wither", "weakness", "blindness"]) q.removeEffect(k); } }); }, 160);
poder(C, "i_mundo", "Chamar os Insetos do Mundo", "Aranhas, abelhas, traças e endermites em volta passam a lutar por você", "i_aranha", (p) => chamarInsetos(p), 40);
poder(C, "servo_besouro", "Besouro Imperial", "Um besouro-rinoceronte gigante. Aguenta tudo e dá para montar", "i_besouro", (p) => invocar(p, "besouro"), 14);
poder(C, "servo_louva", "Louva-a-Deus Ceifador", "Duas foices rápidas que não erram", "i_louva", (p) => invocar(p, "louva"), 14);
poder(C, "servo_borboleta", "Borboleta Imperial", "Voa com você em cima. O cristal solta borboletas venenosas", "i_borboleta", (p) => invocar(p, "borboleta_imperial"), 14);
export { cabe, N };
