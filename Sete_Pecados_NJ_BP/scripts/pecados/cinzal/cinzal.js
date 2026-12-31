// Cinzal, a ave de cinzas: bebeu a Fonte da Juventude. Corpo que se refaz à vista de todos, Garra das Cinzas e o bastão Ceifa de Osso.
import { world, system } from "@minecraft/server";
import { N, tentar, cada, agora, est, aviso, ef, tiraEf, soma, menos, peito, ladoDe, jogadores, fala, tem, impede } from "../../nucleo/base.js";
import { part, som, peca, gesto, CIRCULO, COR } from "../../nucleo/efeitos.js";
import { mira, emVolta, empurra, prende, solta, depois, vivo, vida, portao, aliados } from "../../nucleo/combate.js";
import { criaKit } from "../../nucleo/kit.js";
import { veste, desbloqueia } from "../../nucleo/itens.js";
import { cratera } from "../../nucleo/estrago.js";
import { impacto, corte, investe, estoura, perto } from "../../nucleo/golpes.js";

import { daVoo } from "../../nucleo/voo.js";
const S = COR.sangue[0], V = { normal: 0, osso: 1, carne: 2, ferido: 3, fenix: 4, braco: 5 }, jog = (e) => e.typeId === "minecraft:player";
const cura = (p, n) => { const h = vida(p); if (h) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + n)); };
const garra = (p, q, escala = 1.5, rola = 0) => { const e = peca(p.dimension, "garras", q, { escala, vida: 0.45, cor: S, yaw: p.getRotation().y, comp: 1 + rola }); part(p.dimension, "caco", q, "sangue", 14, 1.6); return e; };
const rouba = (p, e) => { const d = p.dimension, a = peito(e); for (let t = 0; t < 10; t++) depois(1 + t, p, () => { const v = menos(peito(p), a); part(d, "rastro", soma(a, v, t / 9), "sangue", 3, 0.5); }); };
const B = criaKit({
  id: "cinzal", nome: "Cinzal", cor: "gelo", circulo: "maldicao", vestes: [N + "cinzal", N + "cinzal_osso", N + "cinzal_carne", N + "cinzal_ferido", N + "cinzal_fenix", N + "cinzal_braco"], vesteNome: "§3Capuz de Cinzas", titulo: "§3Cinzal", subtitulo: "§7o que sempre volta das cinzas",
  ensina: ["§3[Cinzal] §fVocê bebeu a Brasa Eterna: agora o corpo sempre volta, e nada disso se perde.", "§7Morreu? O corpo se refaz do osso para fora, na frente de todo mundo.", "§7Ceifa de Osso na mão: agachar 2x escolhe o golpe. Sem ela: poderes, purgatório e roupas."],
  arma: { id: N + "ceifa", nome: "§3Ceifa de Osso" }, roupas: [["cinzal", "Casaco de Penas"], ["cinzal_gala", "Manto da Brasa Fria"]], energia: { nome: "Brasa fria", max: 100, regen: 7, cor: "§c" },
  forca: (p) => (B.qual(p) === V.fenix ? 1.7 : 1) * (1 + (est(p).roubado ?? 0) * 0.08), topo: (p) => `Força roubada: §c+${(est(p).roubado ?? 0) * 8}%§r · Mortes vencidas: §c${p.getDynamicProperty(N + "cinzal_mortes") ?? 0}§r`,
  formas: [{ id: "fenix", nome: "Ave de Brasa", desc: "Asas de brasa fria, voo e corpo refeito sem parar, 60s", qual: V.fenix, dura: 60, cd: 60, entra(p) { ef(p, "speed", 1200, 1); }, sai(p) { tiraEf(p, "speed"); } }],
  passivo(p) {
    const h = vida(p), falta = h.effectiveMax - h.currentValue; if (falta > 0 && !est(p).refaz) { cura(p, B.qual(p) === V.fenix ? 4 : falta > h.effectiveMax / 2 ? 3 : 2); const c = peito(p); part(p.dimension, "vapor", c, "vapor", 5, 0.5); part(p.dimension, "gota", c, "sangue", 4, 0.6); if (agora() % 20 < 10) som(p.dimension, "bubble.pop", c, 0.5, 0.7); }
    if (B.qual(p) === V.fenix) { ef(p, "resistance", 20, 1); if (agora() % 20 < 10) part(p.dimension, "chama", p.location, "sangue", 6, 0.6); } if ((est(p).roubadoAte ?? 0) < agora()) est(p).roubado = 0;
  },
  aoTirar(p) { est(p).refaz = undefined; est(p).roubado = 0; },
  poderes: {
    snatch: { nome: "Garra das Cinzas", desc: "Arranca o alvo de longe e rouba a força", custo: 12, cd: 2.5, gesto: "agarra", f(p) {
      const m = mira(p, 26); if (!m.alvo) return "Mire em alguém"; const e = m.alvo, d = p.dimension, v = menos(p.location, e.location), t = Math.hypot(v.x, v.z); garra(p, { ...peito(e), y: e.location.y + 0.4 }, 1.3); rouba(p, e); som(d, "mob.ravager.bite", e.location, 1, 1.3); som(d, "mace.smash_air", p.location, 0.8, 1.6);
      empurra(e, v.x, v.z, Math.min(3.4, 0.7 + t * 0.15), 0.35); B.fere(p, e, 4); ef(e, "weakness", 160, 1); ef(e, "slowness", 100, 0); est(p).roubado = Math.min(10, (est(p).roubado ?? 0) + 1); est(p).roubadoAte = agora() + 400; cura(p, 3); aviso(p, `§cGarra das Cinzas! §7Força roubada +${est(p).roubado * 8}%`); est(p).quieto = agora() + 30;
    } },
    rasante: { nome: "Rasante", desc: "Avança e arranca num golpe só", custo: 22, cd: 5, gesto: "estocada", f(p) {
      const m = mira(p, 24); if (!m.alvo) return "Mire em um inimigo"; const e = m.alvo, d = p.dimension; if (!investe(p, e, 1.7, "sangue")) return "Sem espaço para chegar nele"; som(d, "mob.fox.aggro", p.location, 1.2, 0.7); peca(d, "selo", { ...e.location, y: e.location.y + 0.4 }, { escala: 0.5, vida: 0.9, cor: CIRCULO.maldicao });
      depois(4, p, () => { if (!vivo(e)) return; const q = peito(e); garra(p, { ...q, y: q.y - 0.7 }, 2.2); B.fere(p, e, 14); estoura(d, q, "sangue", 50, 1.8); part(d, "gota", q, "sangue", 30, 1.2); rouba(p, e); cura(p, 6); som(d, "mob.ravager.bite", q, 1.3, 0.7); });
    } },
    caca: { nome: "Sopro que Rouba", desc: "Suga a força física de todos em volta", custo: 34, cd: 14, gesto: "suga", f(p) {
      const d = p.dimension, l = emVolta(p, p.location, 13); if (!l.length) return "Ninguém por perto para caçar"; peca(d, "circulo", p.location, { escala: 3.4, vida: 2.4, cor: CIRCULO.maldicao }); som(d, "mob.warden.heartbeat", p.location, 2, 0.6); som(d, "beacon.power", p.location, 1, 0.5);
      for (let k = 0; k < 4; k++) depois(6 + k * 9, p, () => { for (const e of l) if (vivo(e)) { rouba(p, e); B.fere(p, e, 2.5); ef(e, "weakness", 240, 2); ef(e, "slowness", 240, 2); const v = menos(p.location, e.location); empurra(e, v.x, v.z, 0.5, 0.15); } part(d, "suga", peito(p), "sangue", 30, 2.6); }); est(p).roubado = Math.min(10, (est(p).roubado ?? 0) + Math.min(5, l.length)); est(p).roubadoAte = agora() + 500; ef(p, "strength", 400, 1); ef(p, "speed", 400, 1);
    } },
    festival: { nome: "Revoada", desc: "Caçada geral: cortes em todos os lados", custo: 48, cd: 20, gesto: "giro_longo", f(p) {
      const d = p.dimension; som(d, "mob.fox.screech", p.location, 1.4, 0.6); for (let k = 0; k < 14; k++) depois(3 + k * 3, p, () => { const a = Math.random() * 6.283, r = 2 + Math.random() * 6, l = p.location, al = perto(p, 9), e = al[k % Math.max(1, al.length)], q = e ? { ...e.location } : { x: l.x + Math.cos(a) * r, y: l.y + 0.3, z: l.z + Math.sin(a) * r }; peca(d, "garras", q, { escala: 2 + Math.random(), vida: 0.45, cor: S, yaw: a * 57.3, comp: 1 }); part(d, "caco", { ...q, y: q.y + 1 }, "sangue", 12, 2); som(d, "mace.smash_air", q, 0.7, 1.2 + Math.random() * 0.5); if (k % 2 === 0) cratera(d, q, 1.7, { achata: 0.8, poupa: p }); for (const v of emVolta(p, q, 2.6)) { B.fere(p, v, 3); cura(p, 1); } });
      depois(48, p, () => impacto(p, p.location, { raio: 7, dano: B.dano(p, 9), cor: "sangue", cratera: 4, achata: 0.4 }));
    } },
    assalto: { nome: "Três Colheitas", desc: "Três varridas da foice que abrem o chão", custo: 26, cd: 6, gesto: "bastao", f(p) {
      for (let k = 0; k < 3; k++) depois(4 + k * 8, p, () => { corte(p, { cor: "sangue", escala: 1.7 + k * 0.5, dano: B.dano(p, 6 + k), cava: 1.3 + k * 0.5, vida: 14 + k * 3, rola: k === 1 ? 0.2 : 0.8 }); som(p.dimension, "item.trident.riptide_1", p.location, 0.8, 1.2 + k * 0.1); });
    } },
    banimento: { nome: "Bicada Sem Fim", desc: "Barragem de golpes no mesmo ponto", custo: 30, cd: 9, gesto: "barragem", f(p) {
      const m = mira(p, 9); if (!m.alvo) return "Chegue perto e mire"; const e = m.alvo, d = p.dimension; investe(p, e, 2, "sangue"); prende(e, 30); for (let k = 0; k < 10; k++) depois(3 + k * 2, p, () => { if (!vivo(e)) return; const q = peito(e); garra(p, { x: q.x + (Math.random() - 0.5) * 0.8, y: q.y - 0.8 + Math.random() * 0.6, z: q.z + (Math.random() - 0.5) * 0.8 }, 0.9, k % 2); B.fere(p, e, 1.7); som(d, "game.player.attack.strong", q, 1, 0.9 + k * 0.05); });
      depois(26, p, () => { if (!vivo(e)) return; solta(e); const L = ladoDe(p); empurra(e, L.fx, L.fz, 2.6, 0.6); impacto(p, e.location, { raio: 4, dano: B.dano(p, 7), cor: "sangue", cratera: 2.6 }); });
    } },
    zero: { nome: "Toque Vazio", desc: "Palma sem intenção: ignora toda defesa", custo: 40, cd: 18, gesto: "palma", f(p) {
      const m = mira(p, 7); if (!m.alvo) return "Chegue perto e mire"; const e = m.alvo, d = p.dimension; prende(e, 14); part(d, "suga", peito(e), "luz", 30, 1.6); depois(9, p, () => { if (!vivo(e)) return; tiraEf(e, "resistance", "absorption"); const q = peito(e), L = ladoDe(p); B.fere(p, e, 22, { puro: true, causa: "override" }); estoura(d, q, "luz", 60, 2.4); for (let k = 1; k <= 3; k++) part(d, "onda", soma(q, { x: L.fx, y: 0, z: L.fz }, k * 1.4), "luz", 1, 1 + k); solta(e); empurra(e, L.fx, L.fz, 3.4, 0.5); som(d, "mob.warden.sonic_boom", q, 1, 1.4); for (let k = 2; k < 8; k++) cratera(d, soma(q, { x: L.fx, y: -0.05, z: L.fz }, k), 1.6, { achata: 1, poupa: p }); });
    } },
    dadiva: { nome: "Dádiva", desc: "Entrega a própria vida: cura todo o grupo", custo: 10, cd: 20, gesto: "ergue", f(p) { const l = aliados(p, 16), h = vida(p); if (!l.length) return "Ninguém por perto para receber a dádiva"; for (const a of l) { const x = vida(a); x.setCurrentValue(x.effectiveMax); ef(a, "regeneration", 200, 2); ef(a, "absorption", 600, 1); part(p.dimension, "sobe", a.location, "fada", 40, 0.9); fala(a, "§3[Cinzal] §fToma. Pra mim volta a crescer."); } h.setCurrentValue(1); som(p.dimension, "random.totem", p.location, 0.7, 1.2); } },
  },
});
// ---------- a taça ----------
world.afterEvents.itemCompleteUse.subscribe(({ source: p, itemStack: i }) => { if (i?.typeId === N + "taca") bebe(p); });
function bebe(p) {
  const d = p.dimension, l = p.location, c = peito(p); gesto(p, "bebe"); peca(d, "circulo", l, { escala: 1.8, vida: 3, cor: CIRCULO.flor }); peca(d, "pilar", l, { escala: 1.2, vida: 2, cor: COR.luz[0] }); part(d, "sobe", l, "fada", 60, 1.2); part(d, "gota", { ...c, y: c.y + 0.7 }, "ouro", 20, 0.4); som(d, "random.drink", l, 1, 0.8); som(d, "random.totem", l, 0.8, 0.9);
  const h = vida(p); h.setCurrentValue(h.effectiveMax); if (!tem(p, B.pecado)) depois(14, p, () => desbloqueia(p, B.pecado)); else { ef(p, "regeneration", 400, 2); ef(p, "absorption", 1200, 2); if (!B.ativo(p)) veste(p, B.pecado); aviso(p, "§eA brasa eterna acendeu dentro de ti"); }
}
// ---------- regeneração: a ferida aberta aparece e fecha; golpe fatal desmonta e remonta o corpo ----------
impede((p) => !!est(p).refaz);
portao(({ vitima: p, causa }) => jog(p) && !!est(p).refaz && causa !== "void" && causa !== "selfDestruct" && causa !== "override", 0);
portao(({ vitima: p, dano, causa }) => {
  if (!jog(p) || causa === "void" || causa === "selfDestruct" || (causa === "override" && dano > 1000) || !B.ativo(p) || dano < (vida(p)?.currentValue ?? 0)) return false;
  if (est(p).refaz) return true; est(p).refaz = { era: Math.max(0, B.qual(p)), l: { ...p.location } }; system.run(() => tentar(() => refaz(p))); return true;
}, 9);
function refaz(p) {
  const s = est(p), r = s.refaz; if (!r) return; const era = r.era === V.fenix ? V.fenix : 0, d = p.dimension, h = vida(p); h.setCurrentValue(1); tentar(() => p.extinguishFire(false)); solta(p);
  const n = (p.getDynamicProperty(N + "cinzal_mortes") ?? 0) + 1; p.setDynamicProperty(N + "cinzal_mortes", n); const f = (t, g) => depois(t, p, () => { if (s.refaz === r && B.ativo(p)) g(); else if (s.refaz === r) { s.refaz = undefined; tiraEf(p, "invisibility"); } });
  // 1) o corpo cai aos pedaços e sobra o esqueleto
  ef(p, "invisibility", 44); veste(p, B.pecado, V.osso); peca(d, "membros", p.location, { escala: 1, vida: 2.1, yaw: p.getRotation().y }); gesto(p, "refaz", 0.2, "nj7p_refaz"); const c = peito(p); part(d, "explode", c, "sangue", 60, 1.6); part(d, "gota", c, "sangue", 50, 1.4); part(d, "caco", c, "sangue", 30, 2.4); peca(d, "rachadura", { ...p.location, y: p.location.y + 0.05 }, { escala: 1.1, vida: 4, cor: 6 }); som(d, "mob.skeleton.hurt", c, 1.2, 0.6); som(d, "mob.slime.big", c, 1, 0.6); ef(p, "slowness", 60, 6);
  peca(d, "circulo", p.location, { escala: 1, vida: 3, cor: CIRCULO.maldicao });
  for (let t = 4; t < 42; t += 2) f(t, () => { const q = { ...p.location, y: p.location.y + 0.2 + (t / 42) * 1.7 }; part(d, "suga", q, "sangue", 14, 1.5); part(d, "vapor", q, "vapor", 7, 0.5); part(d, "gota", q, "sangue", 5, 0.5); if (t % 8 === 0) som(d, "mob.slime.small", q, 1, 0.5 + t / 60); });
  // 2) músculo sobe pelos ossos   3) a pele fecha
  f(22, () => { veste(p, B.pecado, V.carne); tiraEf(p, "invisibility"); part(d, "clarao", peito(p), "sangue", 1, 2); som(d, "mob.warden.heartbeat", p.location, 1.6, 0.9); h.setCurrentValue(h.effectiveMax * 0.4); });
  f(36, () => { veste(p, B.pecado, V.ferido); h.setCurrentValue(h.effectiveMax * 0.8); som(d, "mob.warden.heartbeat", p.location, 1.6, 1.2); });
  f(46, () => { s.refaz = undefined; veste(p, B.pecado, era); h.setCurrentValue(h.effectiveMax); tiraEf(p, "slowness", "wither", "poison"); s.intocavel = agora() + 20; gesto(p, "ri"); part(d, "vapor", peito(p), "vapor", 30, 1); part(d, "onda", peito(p), "sangue", 1, 3); part(d, "clarao", peito(p), "luz", 1, 2.4); for (const e of emVolta(p, p.location, 5)) empurra(e, e.location.x - p.location.x, e.location.z - p.location.z, 1.4, 0.4); aviso(p, `§cO corpo se refez. §7Morte vencida nº ${n}`); s.quieto = agora() + 50; });
}
world.afterEvents.entityHurt.subscribe(({ hurtEntity: p, damage }) => tentar(() => {
  if (!p || !jog(p) || damage < 2 || !B.ativo(p) || est(p).refaz) return; const s = est(p), c = peito(p), d = p.dimension; part(d, "gota", c, "sangue", 18, 0.9); part(d, "vapor", c, "vapor", 10, 0.6);
  if (B.qual(p) === V.fenix) return;
  if (damage >= 6 && (s.braco ?? 0) < agora()) { s.braco = agora() + 70; s.fecha = agora() + 40; veste(p, B.pecado, V.braco); peca(d, "membros", p.location, { escala: 1, vida: 2.1, comp: 2, yaw: p.getRotation().y }); part(d, "gota", c, "sangue", 34, 1.2); som(d, "mob.slime.big", c, 1, 0.7); depois(4, p, () => gesto(p, "braco_volta", 0.2)); for (let t = 6; t < 34; t += 3) depois(t, p, () => { const L = ladoDe(p), l = p.location, q = { x: l.x + L.dx * 0.4, y: l.y + 1.45 - (t / 34) * 0.7, z: l.z + L.dz * 0.4 }; part(d, "vapor", q, "vapor", 5, 0.25); part(d, "suga", q, "sangue", 7, 0.8); part(d, "gota", q, "sangue", 3, 0.4); if (t % 6 === 0) som(d, "mob.slime.small", q, 0.8, 0.6 + t / 50); }); return; }
  if (B.qual(p) !== 0) return; veste(p, B.pecado, V.ferido); s.fecha = agora() + 24;
}));
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (!s.refaz && B.qual(p) >= V.osso && B.qual(p) !== V.fenix) { part(p.dimension, "vapor", peito(p), "vapor", 3, 0.5); if ((s.fecha ?? 0) <= agora()) { if (B.qual(p) === V.braco) { veste(p, B.pecado, V.ferido); s.fecha = agora() + 12; continue; } veste(p, B.pecado, 0); part(p.dimension, "explode", peito(p), "luz", 10, 0.6); } } } });
export const poderes = B;

daVoo((p) => (B.qual(p) === V.fenix ? { k: 0.8, corre: 1.5, cor: "gelo" } : undefined));
