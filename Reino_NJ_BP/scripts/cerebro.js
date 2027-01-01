// O cérebro: esquadrões com líder, memória e objetivo em comum, em três camadas de custo.
import { world, system, Difficulty } from "@minecraft/server";
import { NS, ZUMBI, RASTRO, VISTO, PERTO, SIMULA, VOLTA, ESQUADRAO_MAX, ORCAMENTO_MS, cfg, dif, noite, era } from "./config.js";
import { agora, dist, distH, jogadores, mais, maisPerto, som, sorteia, tentar } from "./util.js";
import { VIDROS, solido, livre } from "./blocos.js";
import { ficha, aoOuvir } from "./ruido.js";
import { vivos, modo, acao, ACAO, vidaDe, vivo, fichaNova, papelDe, pedeNascimento, nasceUm, vagas, naFila, esvaziaFila } from "./corpo.js";
import { tentaObra, tocaObras, larga } from "./construir.js";

/* esquadrão = { id, dim, membros, estado, centro, mem, isca, prox }
   estado: patrulha, investiga, caca. mem = { jid, pos, tick } é a última coisa que eles sabem de verdade. */
export const esquadroes = new Map();
/* longe demais: só números. { dim, pos, corpos: [{papel, vida, era}], alvo } */
export const frota = [];
export const conta = { ms: 0, pensou: 0, raios: 0, obras: 0, estouros: 0 };
let serie = 1, ligado = true, congelaFrota = false;
export const ligaCerebro = (v) => { ligado = v; };
export const seguraFrota = (v) => { congelaFrota = v; };

export function criaEsquadrao(dim, pos) { const s = { id: serie++, dim, membros: new Map(), estado: "patrulha", centro: pos, mem: null, isca: null, prox: agora() + (serie % 10), grito: 0, pulso: 0 }; esquadroes.set(s.id, s); return s; }
export function entra(s, m) { m.esq = s; s.membros.set(m.id, m); }

// ------------------------------------------------------------------ sentidos
const livreDeParede = (dim, a, b) => {
  const d = dist(a, b); if (d < 1) return true; conta.raios++;
  return !dim.getBlockFromRay(a, { x: (b.x - a.x) / d, y: (b.y - a.y) / d, z: (b.z - a.z) / d }, { maxDistance: d - 0.4, includePassableBlocks: false, includeLiquidBlocks: false, excludeTypes: VIDROS });
};
/* Enxerga quem está na frente, perto o bastante e sem parede no meio. Agachar, escuridão e invisibilidade encurtam a visão. */
export function enxerga(m, j) {
  const p = j.p, olho = m.e.getHeadLocation(), cab = p.getHeadLocation(), d = dist(olho, cab);
  let alcance = dif().visao;
  if (p.isSneaking) alcance *= 0.5;
  if (p.getEffect("invisibility")) alcance *= 0.2;
  if (d > 6 && d < alcance && tentar(() => p.dimension.getLightLevel(cab), 15) < 5) alcance *= 0.65;
  if (d > alcance) return false;
  if (d > 3.5 && m.modo !== "cacar") { const v = m.e.getViewDirection(); if ((v.x * (cab.x - olho.x) + v.y * (cab.y - olho.y) + v.z * (cab.z - olho.z)) / d < 0.25) return false; }
  return livreDeParede(p.dimension, olho, cab) || livreDeParede(p.dimension, olho, mais(j.pos, 0, 0.4, 0));
}

/* Ouvir: o raio vale inteiro em campo aberto e metade com parede no meio. */
aoOuvir(({ jid, dim, pos, raio, tick }) => {
  if (!ligado) return;
  for (const s of esquadroes.values()) {
    if (s.dim !== dim || s.estado === "caca") continue;
    const d = dist(s.centro, pos); if (d > raio) continue;
    const m = s.membros.values().next().value; if (!m || !vivo(m)) continue;
    if (d > raio * 0.5 && !tentar(() => livreDeParede(m.e.dimension, m.e.getHeadLocation(), mais(pos, 0, 0.5, 0)), false)) continue;
    /* ouvir não dá a posição exata: quanto mais longe, mais errado o palpite */
    const erro = Math.min(6, d * 0.18), al = () => (Math.random() * 2 - 1) * erro;
    s.mem = { jid, pos: mais(pos, al(), 0, al()), tick, certo: false }; investiga(s);
  }
  if (raio > 20) for (const f of frota) if (f.dim === dim && dist(f.pos, pos) < raio * 2) f.alvo = { ...pos };
});

// ------------------------------------------------------------------ isca: o jeito de mandar um mob ir até um ponto
/* A API não tem "anda até aqui". O mob caça uma entidade invisível e o caminho continua sendo o do próprio jogo. */
function poeIsca(s, pos) {
  if (s.isca?.isValid) { tentar(() => s.isca.teleport(pos)); return; }
  s.isca = tentar(() => world.getDimension(s.dim).spawnEntity(RASTRO, pos), null, "isca");
}
function tiraIsca(s) { const i = s.isca; s.isca = null; if (i) tentar(() => i.remove()); }

function investiga(s) {
  if (s.estado !== "investiga") { s.estado = "investiga"; s.desde = agora(); }
  poeIsca(s, s.mem.pos);
  for (const m of s.membros.values()) if (m.modo !== "fugir") { modo(m, "investigar"); if (!m.obra) acao(m, ACAO.farejar); }
}
function patrulha(s) { s.estado = "patrulha"; s.mem = null; tiraIsca(s); for (const m of s.membros.values()) { larga(m); modo(m, "calmo"); acao(m, ACAO.nada); } }

function caca(s, j, direto = true) {
  const novo = s.estado !== "caca"; s.estado = "caca"; s.mem = { jid: j.id, pos: j.pos, tick: agora(), certo: direto };
  tentar(() => { if (!j.p.hasTag(VISTO)) j.p.addTag(VISTO); });
  if (!novo) return;
  s.desde = agora(); tiraIsca(s);
  const l = [...s.membros.values()].filter((m) => m.modo !== "fugir");
  /* cerco: com 4 ou mais, um terço dá a volta e chega pelas costas */
  const cerca = l.length >= 4 && dist(s.centro, j.pos) > 7 ? Math.floor(l.length / 3) : 0;
  if (cerca) { const v = tentar(() => j.p.getViewDirection(), { x: 1, z: 0 }), n = Math.hypot(v.x, v.z) || 1; poeIsca(s, mais(j.pos, (-v.x / n) * 7, 0, (-v.z / n) * 7)); }
  l.forEach((m, i) => { const vai = i < cerca && m.papel !== "bruto"; m.flanco = vai ? agora() + 140 : 0; modo(m, vai ? "investigar" : "cacar"); if (!m.obra) acao(m, ACAO.nada); });
  avisaAliados(s, j);
}
/* O recado leva 1 s pra chegar e vale menos que ver: quem recebe vai conferir o lugar, não ganha visão. */
function avisaAliados(s, j) {
  const g = [...s.membros.values()].find((m) => m.papel === "gritador" && vivo(m)), raio = g ? 56 : 26, pos = { ...j.pos };
  if (g && s.grito < agora()) { s.grito = agora() + 300; acao(g, ACAO.gritar); som(g.e.dimension, NS + "grito", g.e.location, 3); system.runTimeout(() => { if (g.acao === ACAO.gritar) acao(g, ACAO.nada); }, 30); }
  system.runTimeout(() => {
    for (const o of esquadroes.values()) if (o !== s && o.dim === s.dim && o.estado !== "caca" && dist(o.centro, s.centro) < raio) { o.mem = { jid: j.id, pos, tick: agora(), certo: true }; investiga(o); }
    for (const f of frota) if (f.dim === s.dim && dist(f.pos, s.centro) < raio * 1.6) f.alvo = pos;
  }, 20);
}

// ------------------------------------------------------------------ pensar
function pensaEsquadrao(s) {
  let soma = { x: 0, y: 0, z: 0 }, n = 0;
  for (const m of s.membros.values()) { if (!vivo(m)) { sai(m); continue; } m.pos = m.e.location; soma = mais(soma, m.pos.x, m.pos.y, m.pos.z); n++; }
  if (!n) { tiraIsca(s); esquadroes.delete(s.id); return; }
  s.centro = { x: soma.x / n, y: soma.y / n, z: soma.z / n };
  const { j, d } = maisPerto(s.centro, s.dim);
  if (d > SIMULA && !congelaFrota) return viraDados(s);
  const perto = d <= PERTO; s.camada = perto ? 1 : 2; s.prox = agora() + (perto ? 10 : 40);

  /* visão: perto, dois pares de olhos por vez, em rodízio; longe, um só */
  const l = [...s.membros.values()], alvo = j?.alvo ? j : maisPerto(s.centro, s.dim, true).j;
  let viu = false;
  if (alvo) for (let k = 0; k < (perto ? 2 : 1) && !viu; k++) { const m = l[s.pulso++ % l.length]; if (m.modo !== "fugir") viu = tentar(() => enxerga(m, alvo), false, "visao"); }
  if (viu) caca(s, alvo);
  else if (s.estado === "caca") { if (!alvo) patrulha(s); else if (agora() - s.mem.tick > 90) { s.mem.pos = { ...s.mem.pos }; investiga(s); } }
  else if (s.estado === "investiga") farejaTrilha(s);

  for (const m of l) if (vivo(m)) tentar(() => pensaMob(s, m, perto), undefined, "mob");
}

/* Perdeu de vista: vai até o último lugar e segue as pegadas, uma por vez, até a memória acabar. */
function farejaTrilha(s) {
  for (const m of s.membros.values()) if (m.obra) s.desde = agora();        // quem está cavando até você não desiste no meio
  const q = s.mem; if (!q || agora() - s.desde > dif().memoria * 4) return patrulha(s);
  if (distH(s.centro, q.pos) > 4.5) { return; }
  const f = ficha(q.jid), prox = f.trilha.find((t) => t.dim === s.dim && t.tick > q.tick - 40 && agora() - t.tick < dif().memoria * 4 && dist(t.pos, q.pos) > 2 && dist(t.pos, q.pos) < 14);
  if (prox) { s.mem = { jid: q.jid, pos: prox.pos, tick: prox.tick, certo: true }; poeIsca(s, prox.pos); }
  else if (agora() - s.desde > dif().memoria) patrulha(s);
}

function pensaMob(s, m, perto) {
  const t = agora();
  if (m.modo === "fugir") {
    /* regeneração não funciona em morto-vivo, então a cura é aqui: de volta a 90% no tempo da fuga */
    tentar(() => { const h = m.e.getComponent("minecraft:health"), teto = h.effectiveMax * 0.9; if (h.currentValue < teto) h.setCurrentValue(Math.min(teto, h.currentValue + (h.effectiveMax * 0.7 * (t - m.curou)) / dif().volta)); }); m.curou = t;
    if (t > m.foge) { modo(m, "calmo"); if (s.estado !== "patrulha") modo(m, s.estado === "caca" ? "cacar" : "investigar"); } return; }
  /* ferido e sem apoio: recua, cura e volta. O bruto não sabe recuar. */
  if (s.estado !== "patrulha" && m.papel !== "bruto" && !(m.fugiu > t) && vidaDe(m) < 0.35) {
    m.foge = t + dif().volta; m.curou = t; m.fugiu = t + 900; larga(m); modo(m, "fugir"); acao(m, ACAO.nada); return;
  }
  if (m.flanco && (t > m.flanco || (s.mem && distH(m.pos, s.mem.pos) < 6))) { m.flanco = 0; modo(m, "cacar"); }
  if (!perto || s.estado === "patrulha" || m.obra) return;
  const meta = m.modo === "cacar" ? maisPerto(m.pos, s.dim, true).j?.pos : s.mem?.pos; if (!meta) return;
  const longe = dist(m.pos, meta); if (longe < 2.2) { m.parado = 0; return; }
  /* empacado = não está chegando mais perto. Só "parou de andar" não serve: diante de um muro eles ficam zanzando. */
  if (!m.meta || dist(m.meta, meta) > 3) { m.meta = meta; m.melhor = Infinity; }
  if (longe < m.melhor - 0.6) { m.melhor = longe; m.parado = 0; } else m.parado++;
  if (m.parado >= (m.papel === "engenheiro" ? 3 : 6) && tentaObra(m, meta)) conta.obras++;
}

function sai(m) { larga(m); vivos.delete(m.id); m.esq?.membros.delete(m.id); }

// ------------------------------------------------------------------ simulação em dados
function viraDados(s) {
  const l = [...s.membros.values()];
  frota.push({ dim: s.dim, pos: s.centro, corpos: l.map((m) => ({ papel: m.papel, era: m.era, vida: tentar(() => Math.max(1, Math.round(m.e.getComponent("minecraft:health").currentValue)), 10) })), alvo: s.mem ? { ...s.mem.pos } : null });
  while (frota.length > 40) frota.shift();
  for (const m of l) { sai(m); tentar(() => m.e.remove()); }
  tiraIsca(s); esquadroes.delete(s.id);
}
/* um lugar com chão e dois blocos de ar perto de (x, z) */
export function lugar(dim, x, z, y) {
  const d = world.getDimension(dim);
  const topo = tentar(() => d.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) })); if (!topo || topo.isLiquid) return;
  let b = topo; if (!solido(b)) b = b.below(); if (!solido(b)) return;
  const a = b.above(), c = b.above(2); if (!livre(a) || !livre(c)) return;
  if (y !== undefined && Math.abs(b.y - y) > 24) return;
  return { x: b.x + 0.5, y: b.y + 1, z: b.z + 0.5 };
}
function tocaFrota() {
  for (let i = frota.length - 1; i >= 0; i--) {
    const f = frota[i]; if (!f.alvo || distH(f.alvo, f.pos) < 4) f.alvo = mais(f.pos, (Math.random() - 0.5) * 60, 0, (Math.random() - 0.5) * 60);
    const d = distH(f.alvo, f.pos) || 1, passo = Math.min(6, d); f.pos = mais(f.pos, ((f.alvo.x - f.pos.x) / d) * passo, 0, ((f.alvo.z - f.pos.z) / d) * passo);
    const { d: q } = maisPerto(f.pos, f.dim); if (q > VOLTA || q < 20 || vagas() < f.corpos.length) continue;
    const onde = lugar(f.dim, f.pos.x, f.pos.z); if (!onde) continue;
    frota.splice(i, 1); nasceEsquadrao(f.dim, onde, f.corpos, f.alvo);
  }
}

// ------------------------------------------------------------------ nascer
export function nasceEsquadrao(dim, pos, corpos, alvo) {
  const s = criaEsquadrao(dim, pos);
  s.prox = agora() + corpos.length * 2 + 4;
  corpos.forEach((c, i) => { const q = lugar(dim, pos.x + (i % 3) - 1, pos.z + Math.floor(i / 3), pos.y) ?? pos; pedeNascimento(dim, q, c, (m) => { if (!esquadroes.has(s.id)) esquadroes.set(s.id, s); entra(s, m); if (alvo && s.estado !== "caca") { s.mem ??= { jid: maisPerto(pos, dim).j?.id, pos: alvo, tick: agora(), certo: false }; investiga(s); } }); });
  return s;
}
export function escala(n) { const l = ["soldado", "corredor", "engenheiro", "gritador", "soldado", "bruto"]; return Array.from({ length: n }, (_, i) => ({ papel: i < 6 && n >= 4 ? l[i] : sorteia(["soldado", "soldado", "corredor", "engenheiro", "bruto"]) })); }
/* em volta do jogador, fora da cara dele */
export function cerca(j, n, min = 24, max = 38, sabem = false) {
  for (let k = 0; k < 8; k++) { const a = Math.random() * 6.283, r = min + Math.random() * (max - min), q = lugar(j.dim, j.pos.x + Math.cos(a) * r, j.pos.z + Math.sin(a) * r, j.pos.y); if (q) return nasceEsquadrao(j.dim, q, escala(n), sabem ? { ...j.pos } : null); }
}
let horda = null;
export function comecaHorda(j, total) { horda = { jid: j.id, resta: total, total, prox: 0 }; }
export const hordaResta = () => horda?.resta ?? 0;
function tocaHorda() {
  if (!horda || agora() < horda.prox) return; const j = jogadores().find((x) => x.id === horda.jid); if (!j || horda.resta <= 0) { horda = null; return; }
  const n = Math.min(5, horda.resta, vagas()); if (n >= Math.min(3, horda.resta) && n > 0 && cerca(j, n, 20, 32, true)) { horda.resta -= n; horda.prox = agora() + 100; }
}

/* Limpa tudo: vivos, em dados e iscas perdidas. */
export function limpa() {
  horda = null; esvaziaFila(); frota.length = 0;
  for (const s of esquadroes.values()) tiraIsca(s);
  for (const m of vivos.values()) larga(m);
  let n = 0; for (const d of ["overworld", "nether", "the_end"]) for (const t of [ZUMBI, RASTRO]) tentar(() => { for (const e of world.getDimension(d).getEntities({ type: t })) { if (t === ZUMBI) n++; e.remove(); } });
  vivos.clear(); esquadroes.clear(); for (const j of jogadores()) tentar(() => j.p.removeTag(VISTO)); return n;
}

/* Quem voltou com o chunk ou com o mundo entra no esquadrão mais próximo. */
export function adota(e) {
  if (e.typeId === RASTRO) { if (![...esquadroes.values()].some((s) => s.isca?.id === e.id)) e.remove(); return; }
  if (e.typeId !== ZUMBI || vivos.has(e.id)) return;
  const m = fichaNova(e, papelDe(e)); m.era = Math.max(0, era()); m.modo = "?"; modo(m, "calmo"); vivos.set(m.id, m);
  let s; for (const q of esquadroes.values()) if (q.dim === e.dimension.id && q.membros.size < ESQUADRAO_MAX && dist(q.centro, m.pos) < 16) { s = q; break; }
  entra(s ?? criaEsquadrao(e.dimension.id, m.pos), m);
}
world.afterEvents.entityLoad.subscribe((ev) => tentar(() => adota(ev.entity), undefined, "adota"));
world.afterEvents.entityDie.subscribe((ev) => { const m = vivos.get(ev.deadEntity.id); if (m) sai(m); }, { entityTypes: [ZUMBI] });
/* apanhou: sabe de onde veio, mesmo sem ter visto */
world.afterEvents.entityHurt.subscribe((ev) => { const m = vivos.get(ev.hurtEntity.id), a = ev.damageSource.damagingEntity; if (!ligado || !m?.esq || a?.typeId !== "minecraft:player") return; const j = jogadores().find((x) => x.id === a.id); if (j?.alvo) caca(m.esq, j); }, { entityTypes: [ZUMBI] });

/* 0 escondido, 1 procurando, 2 visto */
export function situacao(jid) { let r = 0; for (const s of esquadroes.values()) if (s.mem?.jid === jid) { if (s.estado === "caca") return 2; if (s.estado === "investiga") r = 1; } return r; }

function etiquetas() { for (const j of jogadores()) tentar(() => { const v = j.alvo && situacao(j.id) === 2; if (v !== j.p.hasTag(VISTO)) v ? j.p.addTag(VISTO) : j.p.removeTag(VISTO); }); }

/* Noite natural: um esquadrão por vez, e só até metade do limite. O resto da vaga é das hordas. */
function natural() {
  if (!cfg.natural || !noite() || world.getDifficulty() === Difficulty.Peaceful || vivos.size + naFila() > cfg.limite / 2) return;
  const l = jogadores().filter((j) => j.alvo && j.dim === "minecraft:overworld"); if (l.length) cerca(sorteia(l), Math.min(vagas(), 3 + Math.floor(Math.random() * 3)));
}

// ------------------------------------------------------------------ o relógio único
export function tique() {
  const t = agora(), ini = Date.now();
  if (t % 2 === 0) nasceUm();
  if (ligado) {
    tocaObras();
    for (const s of esquadroes.values()) {
      if (s.prox > t) continue;
      if (Date.now() - ini >= ORCAMENTO_MS) { conta.estouros++; break; }       // o resto fica pro próximo tick
      conta.pensou++; tentar(() => pensaEsquadrao(s), undefined, "esquadrao");
      if (esquadroes.delete(s.id) && s.membros.size) esquadroes.set(s.id, s);  // vai pro fim da fila: ninguém passa fome
    }
    if (t % 10 === 0) etiquetas();
    if (t % 20 === 0) tocaHorda();
    if (t % 30 === 0 && !congelaFrota) tocaFrota();
    if (t % 500 === 0 && !congelaFrota) natural();
  }
  conta.ms += Date.now() - ini;
}

/* a frota sobrevive ao fechar o mundo; quem está com corpo já é salvo pelo jogo */
export function salvaFrota() { world.setDynamicProperty(NS + "frota", JSON.stringify(frota.map((f) => ({ ...f, pos: { x: Math.round(f.pos.x), y: Math.round(f.pos.y), z: Math.round(f.pos.z) }, alvo: null })))); }
export function carregaFrota() { tentar(() => { const l = JSON.parse(String(world.getDynamicProperty(NS + "frota") ?? "[]")); if (Array.isArray(l)) frota.push(...l); }); }
