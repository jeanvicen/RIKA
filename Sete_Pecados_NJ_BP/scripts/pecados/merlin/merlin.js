// Merlin, o Pecado da Gula: chapéu, mana, o Morning Star Aldan flutuante, Infinity e a forma Infinity. As magias moram em magias.js.
import { world, system } from "@minecraft/server";
import { N, DIMS, registrar, tentar, cada, daqui, agora, est, jogadores, cabeca, mao, recarga, recarregar, segundos, aviso, fala, ef, tiraEf, ativo, treme, ladoDe, dist, podeAgir, peito } from "../../nucleo/base.js";
import { part, som, peca, gesto, CIRCULO } from "../../nucleo/efeitos.js";
import { portao, vida, depois, solta, preso } from "../../nucleo/combate.js";
import { veste } from "../../nucleo/itens.js";
import { daVoo } from "../../nucleo/voo.js";
import { menu } from "../../nucleo/painel.js";
import { ligada, alterna, chance } from "../../nucleo/esquiva.js";
import { MAGIAS, sustentadas, encerra, liga } from "./magias.js";

const VESTES = [N + "chapeu", N + "chapeu_infinity"], ALDAN = N + "aldan";
const MANA = 100, REGEN = 2.5, FORMA = 60, CANSA = 15, FORMA_CD = 120, CONSCIENCIA = 300;   // mana e segundos
const e_ = (p) => (est(p).merlin ??= { mana: MANA, sel: p.getDynamicProperty(N + "magia") ?? "random_ball", infinity: false });
export const emForma = (p) => cabeca(p)?.typeId === VESTES[1];
const custo = (p, m) => Math.ceil(m.custo * (emForma(p) ? 0.5 : 1));
daVoo((p) => (emForma(p) ? { k: 0.85, corre: 1.6, cor: "roxo" } : undefined));

// ---------- o orbe ----------
const orbes = new Map();                                // id do jogador -> { e, l, desde }
const meu = (e) => [...orbes.values()].some((o) => o.e.id === e.id);
function orbe(p) {
  let o = orbes.get(p.id); if (o && tentar(() => o.e.isValid && o.e.dimension.id === p.dimension.id, false)) return o;
  if (o) tentar(() => o.e.remove());
  return tentar(() => { const l = { x: p.location.x, y: p.location.y + 1.6, z: p.location.z }; o = { e: p.dimension.spawnEntity(ALDAN, l), l }; orbes.set(p.id, o); part(p.dimension, "explode", l, "roxo", 18, 0.9); return o; });
}
function guardaOrbe(id) { const o = orbes.get(id); if (!o) return; orbes.delete(id); tentar(() => { part(o.e.dimension, "suga", o.l, "roxo", 14, 0.9); o.e.remove(); }); }
/** de onde a magia sai */
export const boca = (p) => { const o = orbes.get(p.id); return o ? { x: o.l.x, y: o.l.y + 0.5, z: o.l.z } : p.getHeadLocation(); };
/** o orbe avança e gira rápido por um tempo */
export const ferve = (p, ticks) => { const s = e_(p); s.ferve = Math.max(s.ferve ?? 0, agora() + ticks); };
cada(1, () => {
  for (const p of jogadores()) {
    if (est(p).usava !== "merlin") { if (orbes.has(p.id)) guardaOrbe(p.id); continue; }
    const o = orbe(p); if (!o) continue;
    const s = e_(p), L = ladoDe(p), l = p.location, quente = (s.ferve ?? 0) > agora(), t = agora() * 0.05;
    const f = quente ? 0.9 : -0.15, d = quente ? 0.45 : 0.95, vai = { x: l.x + L.dx * d + L.fx * f + Math.sin(t) * 0.08, y: l.y + (quente ? 1.45 : 1.55) + Math.sin(t * 1.7) * 0.1, z: l.z + L.dz * d + L.fz * f + Math.cos(t * 0.8) * 0.08 };
    const longe = dist(vai, o.l), k = longe > 12 ? 1 : quente ? 0.45 : 0.2; o.l = { x: o.l.x + (vai.x - o.l.x) * k, y: o.l.y + (vai.y - o.l.y) * k, z: o.l.z + (vai.z - o.l.z) * k };
    if (longe > 0.02) tentar(() => o.e.teleport(o.l, { rotation: { x: 0, y: p.getRotation().y } }));
    if (quente !== o.quente) { o.quente = quente; tentar(() => o.e.setProperty(N + "fervor", quente)); }
    if (agora() % 7 === 0) part(p.dimension, "rastro", { ...o.l, y: o.l.y + 0.5 }, s.infinity ? "ouro" : "roxo", 1, 0.16);
  }
});
world.afterEvents.playerLeave.subscribe(({ playerId }) => guardaOrbe(playerId));
world.afterEvents.entityLoad.subscribe(({ entity: e }) => { if (e.typeId === ALDAN) system.run(() => { if (!meu(e)) tentar(() => e.remove()); }); });
world.afterEvents.worldLoad.subscribe(() => daqui(20, () => { for (const d of DIMS) for (const e of world.getDimension(d).getEntities({ type: ALDAN })) if (!meu(e)) e.remove(); }));

// ---------- mana ----------
const barra = (p) => { const s = e_(p), k = Math.round(s.mana / 5), m = MAGIAS[s.sel], cd = recarga(p, "m_" + s.sel); return `§d${m.nome}${cd ? ` §8${segundos(cd)}s` : ""}  §5[${s.infinity ? "§6" : "§d"}${"|".repeat(k)}§8${"|".repeat(20 - k)}§5] §f${Math.floor(s.mana)}${s.infinity ? " §6∞" : ""}`; };
export const gasta = (p, n) => { const s = e_(p); n *= emForma(p) ? 0.5 : 1; if (s.mana < n) return false; s.mana -= n; return true; };
liga({ gasta, boca, ferve, infinity: (p) => e_(p).infinity, zera: (p) => { e_(p).mana = 0; } });
const MALDICOES = ["wither", "blindness", "darkness", "nausea", "levitation", "poison", "fatal_poison"];
cada(10, () => {
  for (const p of jogadores()) {
    if (est(p).usava !== "merlin") { const s = est(p).merlin; if (s) s.mana = Math.min(MANA, s.mana + REGEN / 2); continue; }
    const s = e_(p), forma = emForma(p);
    if (!sustentadas(p).length || !s.infinity) s.mana = Math.min(MANA, s.mana + REGEN / 2 * (forma ? 2 : 1) * (recarga(p, "exausta") ? 0.3 : 1));
    tiraEf(p, ...MALDICOES);                              // bênçãos dos deuses: maldição não gruda na Merlin
    if (mao(p)?.typeId === ALDAN && !est(p).canta && !preso(p)) aviso(p, barra(p));
    if (forma) { if (!s.formaFim) s.formaFim = agora() + FORMA * 20; if (agora() >= s.formaFim) acabaForma(p); else if (agora() % 40 < 10) { part(p.dimension, "infinito", peito(p), "roxo", 2, 1); part(p.dimension, "sobe", p.location, "roxo", 4, 0.8); } }
  }
});

// ---------- conjurar ----------
export function conjura(p, id) {
  const m = MAGIAS[id], s = e_(p); if (!m || !podeAgir(p) || est(p).canta) return false;
  const ja = sustentadas(p).find((x) => x.id === id); if (ja && s.infinity) { encerra(ja); aviso(p, `§7${m.nome} encerrada`); return true; }
  const cd = recarga(p, "m_" + id); if (cd) { aviso(p, `§8${m.nome}: ${segundos(cd)}s`); return false; }
  const c = custo(p, m); if (s.mana < c) { aviso(p, `§cMana insuficiente §7(${Math.floor(s.mana)}/${c})`); som(p.dimension, "random.fizz", p.location, 0.4, 1.6); return false; }
  const r = tentar(() => m.f(p), false); if (r === false) return false; if (typeof r === "string") { aviso(p, "§7" + r); return false; }
  s.mana = Math.max(0, s.mana - c); recarregar(p, "m_" + id, m.cd); if (m.gesto !== null) gesto(p, m.gesto ?? "conjura"); ferve(p, m.ferve ?? 14); return true;
}
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => { if (i?.typeId === ALDAN && !est(p).menu) system.run(() => conjura(p, e_(p).sel)); });

// ---------- Infinity ----------
function infinity(p) {
  const s = e_(p); s.infinity = !s.infinity; const c = peito(p); part(p.dimension, "infinito", c, "ouro", 12, 1.2); part(p.dimension, "onda", c, "roxo", 1, 2.6); som(p.dimension, s.infinity ? "beacon.power" : "beacon.deactivate", p.location, 1, 1.4);
  aviso(p, s.infinity ? "§6Infinity ligada §7— as magias de duração seguem enquanto houver mana" : "§7Infinity desligada");
}
function forma(p) {
  const s = e_(p); if (emForma(p)) return acabaForma(p); if (recarga(p, "forma")) return aviso(p, `§7Forma Infinity volta em ${segundos(recarga(p, "forma"))}s`);
  recarregar(p, "forma", FORMA + FORMA_CD); const d = p.dimension, l = p.location, c = { ...l, y: l.y + 1.1 };
  gesto(p, "desperta"); peca(d, "circulo", l, { escala: 1.7, vida: 3, cor: CIRCULO.roxo }); part(d, "suga", c, "roxo", 50, 3); som(d, "mob.evocation_illager.prepare_attack", l, 1, 0.8);
  depois(10, p, () => { veste(p, MERLIN, 1); s.formaFim = agora() + FORMA * 20; s.mana = MANA; part(d, "clarao", c, "roxo", 1, 3.6); part(d, "explode", c, "roxo", 60, 2.4); part(d, "infinito", c, "ouro", 16, 1.6); part(d, "anel", l, "roxo", 1, 6); som(d, "item.trident.thunder", l, 0.8, 1.2); som(d, "beacon.activate", l, 1, 0.8); treme(p, 0.35, 0.4); aviso(p, "§dForma Infinity! §7Voo (pulo duplo) e magias pela metade do custo"); });
}
function acabaForma(p) {
  const s = e_(p); s.formaFim = 0; veste(p, MERLIN, 0); s.mana = 0; recarregar(p, "exausta", CANSA); ef(p, "weakness", CANSA * 20, 1); ef(p, "slowness", CANSA * 20, 1); ef(p, "slow_falling", 120);
  som(p.dimension, "beacon.deactivate", p.location, 1, 0.7); part(p.dimension, "fumaca", peito(p), "roxo", 14, 0.8); aviso(p, `§7A forma se desfez: ${CANSA}s de cansaço`);
}

// ---------- consciência no Aldan: um golpe fatal não a leva (uma vez a cada 5 min) ----------
portao(({ vitima: p, dano, causa }) => {
  if (p.typeId !== "minecraft:player" || causa === "void" || causa === "selfDestruct" || causa === "override" || ativo(p)?.id !== "merlin") return false;
  if ((est(p).intocavel ?? 0) > agora()) return true;
  if (recarga(p, "consciencia") || dano < (vida(p)?.currentValue ?? 0)) return false;
  recarregar(p, "consciencia", CONSCIENCIA); est(p).intocavel = agora() + 60;
  system.run(() => tentar(() => {
    solta(p); const h = vida(p), d = p.dimension, c = peito(p); h.setCurrentValue(Math.min(h.effectiveMax, 8)); ef(p, "regeneration", 100, 1); tentar(() => p.extinguishFire(false)); ferve(p, 60); gesto(p, "ergue");
    part(d, "suga", boca(p), "roxo", 40, 2.6); part(d, "clarao", boca(p), "ouro", 1, 2.4); part(d, "onda", c, "ouro", 1, 3); som(d, "random.totem", p.location, 0.7, 1.4); fala(p, "§d[Aldan] §fA consciência da Merlin se abrigou no orbe. §7Isso só se repete em 5 minutos.");
  }));
  return true;
}, 9);

// ---------- painéis ----------
const I = (n) => "textures/nj7p/itens/" + n;
const linha = (p, id, m, sel) => ({ t: `§l${m.nome}${sel ? " §2(selecionada)" : ""}§r${m.opcional ? " §8*" : ""}\n§8${recarga(p, "m_" + id) ? `recarrega em ${segundos(recarga(p, "m_" + id))}s` : m.desc} · ${custo(p, m)} mana`, i: I("m_" + id) });
const topo = (p) => `Mana §d${Math.floor(e_(p).mana)}/${MANA}§r · Infinity ${e_(p).infinity ? "§6ligada" : "§8desligada"}§r`;
function escolhe(p) {
  const s = e_(p);
  return menu(p, "§5Morning Star Aldan", topo(p) + "\nEscolha a magia do orbe. Depois é só usar o item.\n§8* magia opcional, sem cena clara no anime", Object.entries(MAGIAS).map(([id, m]) => ({ ...linha(p, id, m, s.sel === id), f() { s.sel = id; p.setDynamicProperty(N + "magia", id); ferve(p, 16); som(p.dimension, "random.orb", p.location, 0.6, 0.8); part(p.dimension, "runa", p.location, "roxo", 10, 0.9); aviso(p, `§d${m.nome} §7pronta no Aldan`); } })));
}
function tudo(p) {
  const s = e_(p);
  return menu(p, "§5Merlin", topo(p) + `\nConsciência no Aldan: ${recarga(p, "consciencia") ? `§8volta em ${segundos(recarga(p, "consciencia"))}s` : "§2pronta"}§r\nAs magias daqui saem na hora, na direção do olhar.`, [
    { t: `§lInfinity: ${s.infinity ? "§2ligada" : "§4desligada"}§r\n§8Sustenta magias de duração gastando mana`, i: I("m_infinity"), f: () => infinity(p) },
    { t: `§lForma Infinity${emForma(p) ? " §2(ativa)" : ""}§r\n§8${recarga(p, "forma") && !emForma(p) ? `recarrega em ${segundos(recarga(p, "forma"))}s` : `Voo e magias pela metade, ${FORMA}s`}`, i: I("chapeu_infinity"), f: () => forma(p) },
    ...Object.entries(MAGIAS).map(([id, m]) => ({ ...linha(p, id, m), f: () => { conjura(p, id); } })),
    { t: `§lEsquiva: ${ligada(p) ? `§2ligada (${chance()}%)` : "§4desligada"}§r\n§8Toque para trocar`, i: I("m_esquiva"), f: () => aviso(p, alterna(p) ? "§aEsquiva ligada" : "§7Esquiva desligada") },
  ]);
}
const MERLIN = registrar({
  id: "merlin", nome: "Merlin", cor: "roxo", circulo: "roxo", vestes: VESTES, vesteNome: "§5Chapéu da Merlin", vesteLore: ["§7Item permanente", "§7Agachar 2x de mão vazia: todas as magias"], maoVazia: true,
  titulo: "§dMerlin", subtitulo: "§7Pecado da Gula — a maior maga da Britânia", controle: { id: ALDAN, nome: "§dMorning Star Aldan", lore: ["§7Usar: conjura a magia escolhida", "§7Agachar 2x: escolhe a magia"] },
  ensina: ["§d[Merlin] §fO chapéu e o Aldan agora são teus e não se perdem.", "§7Aldan na mão: agachar 2x escolhe a magia, usar conjura.", "§7De mão vazia: agachar 2x abre magias, Infinity e transformação."],
  painelControle: escolhe, painelGeral: tudo,
  aoTirar(p) { guardaOrbe(p.id); for (const x of [...sustentadas(p)]) encerra(x); const s = e_(p); s.infinity = false; s.formaFim = 0; },
  aoEsquivar(p) { const c = peito(p); part(p.dimension, "runa", p.location, "roxo", 8, 0.7); part(p.dimension, "explode", c, "roxo", 14, 0.7); som(p.dimension, "mob.endermen.portal", c, 0.3, 1.8); },
});
export const poderes = { infinity, forma, estado: e_, orbe: (p) => orbes.get(p.id) };
