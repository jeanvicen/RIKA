// O caminho de um golpe: confere, anima, toca, treme, conta recarga e maestria, e entrega um contexto "c" com as ferramentas.
import { world } from "@minecraft/server";
import { J, roda, tenta, agora, depois, durante, soma, sobe, vezes, menos, norma, plano, dist, distH, ponto, lim, suja, golpeDe, giro, vira } from "./base.js";
import { fere, perto, hostil, empurra, prende, semPoder, sangra, defende, anula } from "./dano.js";
import { peca, tira, leva, ajusta, part, som, treme, gesto, risco, estouro } from "./fx.js";
import { buraco, chaoEm, temp } from "./estrago.js";
import { FRUTAS, EXTRAS } from "../dados/golpes.js";
export const MAX = 100, custo = (n) => 30 + 6 * n;
export const MODULOS = {};                                   // preenchido pelo main: fruta -> { golpes, tick, soco }
/** ganha maestria */
export function ganha(p, xp) {
  const j = J(p), d = j.d; if (!d.f || d.n >= MAX) return; d.xp += xp; let subiu = 0; while (d.n < MAX && d.xp >= custo(d.n)) { d.xp -= custo(d.n); d.n++; subiu++; } suja(p); if (!subiu) return;
  const novos = FRUTAS[d.f].golpes.filter((g) => g.nivel > d.n - subiu && g.nivel <= d.n); som(p.dimension, "nivel", p.location, 0.8); part(p.dimension, "sobe", p.location, FRUTAS[d.f].corNome, 14, 0.8);
  tenta(() => p.sendMessage(`§6Maestria ${d.n}§r${novos.length ? " · §aliberou: " + novos.map((g) => g.nome).join(", ") : ""}`));
}
export const resta = (p, id) => Math.max(0, ((J(p).cd[id] ?? 0) - agora()) / 20);
/** ferramentas de golpe, para frutas, espadas e Haki */
export function contexto(p, mult, corNome) {
  const dim = p.dimension, j = J(p), dir = norma(p.getViewDirection()), olho = p.getHeadLocation(), frente = plano(dir), pes = { ...p.location };
  const c = {
    p, j, dim, dir, olho, frente, pes, mult, cor: corNome, yaw: p.getRotation().y, desp: !!j.desp, forma: j.forma?.id,
    vale: () => p.isValid && p.dimension.id === dim.id,
    depois: (t, f) => depois(t, () => { if (c.vale()) f(); }, c.nome), durante: (tot, passo, f, fim) => durante(tot, passo, (i, t) => c.vale() ? f(i, t) : false, fim, c.nome),
    fere: (e, d, op = {}) => { const ok = fere(p, e, d * mult, op); if (ok) { c.xp(d * 0.12); } return ok; }, xp: (x) => { if (c.fruta) ganha(p, Math.min(4, x)); },
    perto: (pos, raio, op) => perto(p, pos, raio, op),
    /** fere todos numa bola; op.de = centro do empurrão */
    area: (pos, raio, d, op = {}) => { const l = perto(p, pos, raio); for (const e of l) { const v = plano(menos(e.location, pos)), k = op.joga ?? 0; c.fere(e, d, { ...op, emp: k ? { x: v.x * k, y: 0, z: v.z * k } : op.emp }); op.em?.(e); } return l; },
    cone: (alc, graus, d, op = {}) => { const l = perto(p, p.location, alc).filter((e) => { const v = menos(sobe(e.location, 0.8), p.getHeadLocation()); return ponto(plano(v), frente) > Math.cos(graus * Math.PI / 180) || distH(e.location, p.location) < 1.6; }); for (const e of l) { const v = op.joga ?? 0; c.fere(e, d, { ...op, emp: v ? { x: frente.x * v, y: 0, z: frente.z * v } : op.emp }); op.em?.(e); } return l; },
    /** todos numa linha com largura, a partir de `de` */
    linha: (de, d, alc, larg) => perto(p, soma(de, d, alc / 2), alc / 2 + larg).filter((e) => { const v = menos(sobe(e.location, 0.9), de), k = ponto(v, d); return k > -1 && k < alc + 1 && dist(v, vezes(d, k)) < larg + 0.6; }),
    /** para onde estou olhando: inimigo (com folga para o dedo no celular) ou bloco */
    mira: (alc, folga = 2.2) => { const o = p.getHeadLocation(), d = p.getViewDirection(), h = tenta(() => dim.getBlockFromRay(o, d, { maxDistance: alc, includePassableBlocks: false })), lim_ = h ? dist(o, h.block.location) + 1.5 : alc; let m, q = 1e9; for (const e of c.linha(o, d, lim_, folga)) { const v = menos(sobe(e.location, 0.9), o), k = ponto(v, d), s = dist(v, vezes(d, k)) * 2 + k * 0.12; if (k > 0 && s < q) { q = s; m = e; } } return { e: m, pos: m ? { ...m.location } : h ? soma(soma(h.block.location, { x: 0.5, y: 0.5, z: 0.5 }), d, -0.9) : soma(o, d, alc), bloco: h?.block }; },
    chao: (pos, cima, baixo) => chaoEm(dim, pos, cima, baixo), frenteEm: (n, y = 0) => soma(sobe(p.location, y), frente, n),
    peca: (n, pos, o = {}) => peca(dim, n, pos, { cor: corNome, ...o }), leva, tira, ajusta, giro, vira,
    part: (id, pos, n, raio, cor = corNome) => part(dim, id, pos, cor, n, raio), risco: (a, b, id, passos, n, raio, cor = corNome) => risco(dim, a, b, id, cor, passos, n, raio), estouro: (pos, raio, cor = corNome, cor2) => estouro(dim, pos, cor, raio, cor2),
    som: (id, pos = p.location, vol, tom) => som(dim, id, pos, vol, tom), treme: (pos, f, d, raio) => treme(dim, pos, f, d, raio), buraco: (pos, raio, achata, viraBl) => buraco(dim, pos, raio, achata, viraBl), temp: (pos, tipo, seg, serve) => temp(dim, pos, tipo, seg, serve),
    empurra, prende, anula, sangra: (e, d, n, op) => sangra(p, e, d * mult, n, op), defende: (seg, o) => defende(p, seg, o), hostil: (e) => hostil(p, e),
    /** projétil: { peca, escala, vel (bloco/tick), alc, raio, dano, op, pos, dir, fura, rastro, chao, aoBater(pos, e), cada(pos, i) } */
    projetil: (o) => {
      const d = norma(o.dir ?? dir); let pos = { ...(o.pos ?? soma(p.getHeadLocation(), d, 1)) }; const e = c.peca(o.peca, pos, { dir: d, escala: o.escala ?? 1, vida: o.alc / o.vel / 20 + 0.5, cor: o.cor ?? corNome, essencial: o.essencial }), ja = new Set(); let andou = 0, fim = false;
      const acaba = (em, alvo) => { if (fim) return; fim = true; tira(e); o.aoBater?.(em, alvo); };
      durante(o.alc / o.vel + 2, 1, (i) => {
        if (!c.vale() || fim) { acaba(pos); return false; } const n = Math.min(o.vel, o.alc - andou); if (n <= 0.01) { acaba(pos); return false; }
        const h = o.atravessa ? null : tenta(() => dim.getBlockFromRay(pos, d, { maxDistance: n + 0.3, includePassableBlocks: false })); pos = soma(pos, d, n); andou += n; if (o.chao) pos.y = chaoEm(dim, pos, 2, 3).y + (o.alto ?? 0.2); leva(e, pos);
        if (o.rastro && i % 2 === 0) part(dim, o.rastro, pos, o.cor ?? corNome, 3, 0.25 * (o.escala ?? 1)); o.cada?.(pos, i);
        for (const a of perto(p, pos, o.raio ?? 1)) { if (ja.has(a.id)) continue; ja.add(a.id); c.fere(a, o.dano, { emp: { x: d.x * (o.joga ?? 0.5), y: 0, z: d.z * (o.joga ?? 0.5) }, ...(o.op ?? {}) }); if (!o.fura) { acaba(pos, a); return false; } o.em?.(a); }
        if (h && !o.chao) { acaba(pos); return false; }
      }, () => { if (!fim) acaba(pos); }, c.nome); return e;
    },
    /** feixe instantâneo: acerta a linha toda até a parede */
    feixe: (o) => { const de = o.de ?? soma(p.getHeadLocation(), { x: 0, y: -0.25, z: 0 }), d = norma(o.dir ?? p.getViewDirection()), h = o.atravessa ? null : tenta(() => dim.getBlockFromRay(de, d, { maxDistance: o.alc, includePassableBlocks: false })), n = h ? Math.max(1, dist(de, soma(h.block.location, { x: 0.5, y: 0.5, z: 0.5 }))) : o.alc, ate = soma(de, d, n); c.peca("feixe", de, { dir: d, escala: o.escala ?? 1, comp: n / (o.escala ?? 1), vida: o.vida ?? 0.4, cor: o.cor ?? corNome }); const l = c.linha(de, d, n, o.raio ?? 1); for (const e of l) c.fere(e, o.dano, { emp: { x: d.x * (o.joga ?? 0.3), y: 0, z: d.z * (o.joga ?? 0.3) }, ...(o.op ?? {}) }); return { ate, alvos: l, parede: !!h }; },
    /** joga o próprio corpo; em ticks seguintes fere quem encostar */
    investe: (forca, y, ticks, raio, d, op, cada_) => { const v = p.getViewDirection(), f = plano(v); p.applyKnockback({ x: f.x * forca, z: f.z * forca }, y); j.semQueda = agora() + ticks + 60; const ja = new Set(); c.durante(ticks, 2, (i) => { if (d) for (const e of perto(p, sobe(p.location, 0.8), raio)) if (!ja.has(e.id)) { ja.add(e.id); c.fere(e, d, op); } cada_?.(p.location, i); }); },
    /** pousa o corpo num lugar livre perto do ponto */
    vai: (pos) => { for (const [dx, dy, dz] of [[0, 0, 0], [0, 1, 0], [0, 2, 0], [dir.x * -1, 0, dir.z * -1], [dir.x * -1, 1, dir.z * -1], [dir.x * -2, 1, dir.z * -2], [0, -1, 0]]) if (p.tryTeleport({ x: pos.x + dx, y: pos.y + dy, z: pos.z + dz }, { checkForBlocks: true, keepVelocity: false })) { j.semQueda = agora() + 80; return true; } return false; },
    cura: (e, n) => tenta(() => { const h = e.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + n)); }),
  }; return c;
}
export function multDe(p) { const j = J(p); return (1 + j.d.n * 0.02) * (j.forma?.dano ?? 1) * (j.sala && dist(p.location, j.sala.pos) < j.sala.raio ? 1.25 : 1); }
/** solta um golpe da fruta. Devolve "" se saiu, ou o motivo de não sair. */
export function solta(p, id, livreDeRecarga = false) {
  const j = J(p), f = j.d.f, g = golpeDe(f, id), t = agora(); if (!g) return "Escolha um golpe no menu (agache e use o orbe)"; const m = semPoder(p); if (m) return "Sem poder: " + m;
  if (j.cena > t) return " "; if (j.d.n < g.nivel && !livreDeRecarga) return `${g.nome} libera na maestria ${g.nivel}`; const primeiro = FRUTAS[f].golpes.find((x) => x.aba === "despertar"); if (g.aba === "despertar" && g !== primeiro && !j.desp) return `Só desperto. Use antes: ${primeiro.nome}`; if (g === primeiro && j.desp) return "Você já está desperto";
  if (!livreDeRecarga && resta(p, id) > 0) return `${g.nome}: ${resta(p, id).toFixed(1)} s`; const fn = MODULOS[f]?.golpes[id]; if (!fn) return "golpe sem função: " + id;
  const c = contexto(p, multDe(p), FRUTAS[f].corNome); c.nome = `${f}_${id}`; c.g = g; c.fruta = f; let ok; try { ok = fn(p, c); } catch (e) { console.warn(`[frutasnj] ERRO golpe ${f}.${id}: ${e} ${e?.stack}`); return "Esse golpe falhou"; } if (ok === false) return " ";
  const sala = j.sala && dist(p.location, j.sala.pos) < j.sala.raio; j.cd[id] = t + g.cd * 20 * (j.desp && g !== primeiro || sala && id !== "room" ? 0.5 : 1); gesto(p, c.nome); som(p.dimension, c.nome, p.location, 1); treme(p.dimension, p.location, g.tremor[0], g.tremor[1]); if (!ok?.semXp) ganha(p, 4); return "";
}
/** solta um golpe que não é de fruta (espada, Haki, canhão) */
export function extra(p, chave, mult, cor, fn) { const j = J(p), g = EXTRAS[chave]; if (resta(p, chave) > 0) return `${g.nome}: ${resta(p, chave).toFixed(1)} s`; const c = contexto(p, mult, cor); c.nome = chave; if (fn(p, c) === false) return " "; j.cd[chave] = agora() + g.cd * 20; gesto(p, chave); som(p.dimension, chave, p.location, 1); treme(p.dimension, p.location, g.tremor[0], g.tremor[1]); return ""; }
world.afterEvents.entityDie.subscribe(({ damageSource: s, deadEntity: e }) => { const a = s.damagingEntity; if (a?.typeId === "minecraft:player" && a.isValid && e.id !== a.id) roda("maestria por vitória", () => ganha(a, 10)); });
