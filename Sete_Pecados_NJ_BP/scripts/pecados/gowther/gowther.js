// Gowther, o Bode da Luxúria: Invasion entra na mente dos outros, e o arco duplo Herritt leva isso longe.
import { world, system } from "@minecraft/server";
import { N, tentar, cada, agora, est, aviso, ef, tiraEf, dist, norma, menos, peito, ladoDe, fala } from "../../nucleo/base.js";
import { part, som, peca, mexe, CIRCULO, COR } from "../../nucleo/efeitos.js";
import { mira, emVolta, prende, atira, depois, vivo, vida, portao, aliados, hostil, fere, marcaRival } from "../../nucleo/combate.js";
import { criaKit } from "../../nucleo/kit.js";
import { cratera } from "../../nucleo/estrago.js";
import { impacto, noChao, estoura, perto } from "../../nucleo/golpes.js";

const R = COR.rosa[0], jog = (e) => e.typeId === "minecraft:player", CHEFE = /dragon|wither$|warden|elder/;
const esqueceu = new Map();                              // id -> até quando não reconhece ninguém como inimigo
const marionetes = new Map();                            // id -> { e, p, ate }
const boca = (p) => { const h = p.getHeadLocation(), L = ladoDe(p); return { x: h.x + L.fx * 0.8 - L.dx * 0.3, y: h.y - 0.25, z: h.z + L.fz * 0.8 - L.dz * 0.3 }; };
const flecha = (p, o) => atira(p, { tipo: "flecha", cor: "rosa", corIdx: R, escala: 0.9, de: boca(p), vel: 2, vida: 34, gira: 0.3, ...o });
const arco = (p) => { const d = p.dimension, b = boca(p); peca(d, "selo", { ...b, y: b.y - 0.55 }, { escala: 0.45, vida: 0.7, cor: CIRCULO.rosa }); som(d, "random.bow", b, 1, 1.5); som(d, "block.amethyst_block.chime", b, 1, 1.3); part(d, "suga", b, "rosa", 16, 1); };
const mente = (e, vida_ = 1.6) => { const s = peca(e.dimension, "selo", { ...e.location, y: e.location.y + 0.9 }, { escala: 0.32, vida: vida_, cor: CIRCULO.rosa }); for (let t = 2; t < vida_ * 20; t += 2) system.runTimeout(() => { if (vivo(e)) mexe(s, { ...e.location, y: e.location.y + 0.9 }); }, t); };
const G = criaKit({
  id: "gowther", nome: "Gowther", cor: "rosa", circulo: "rosa", vestes: [N + "gowther", N + "gowther_armadura", N + "gowther_altruismo"], vesteNome: "§dÓculos do Gowther", titulo: "§dGowther", subtitulo: "§7Bode da Luxúria — o boneco que invade mentes",
  ensina: ["§d[Gowther] §fOs óculos e o arco Herritt agora são teus e não se perdem.", "§7Herritt na mão: agachar 2x escolhe a flecha, usar dispara.", "§7Sem o arco: agachar 2x abre invasões, armadura e roupas."],
  arma: { id: N + "herritt", nome: "§dArco Duplo Herritt" }, roupas: [["gowther", "Uniforme do Gowther"], ["gowther_viajante", "Manto de Viajante"]], energia: { nome: "Mente", max: 100, regen: 7, cor: "§d" }, forca: (p) => (G.qual(p) === 2 ? 1.6 : 1),
  formas: [
    { id: "armadura", nome: "Armadura do Gowther", desc: "Couraça que quase não sente golpe, 60s", qual: 1, dura: 60, cd: 45, gesto: "guarda", entra(p) { ef(p, "absorption", 1200, 4); } },
    { id: "altruismo", nome: "Mandamento do Altruísmo", desc: "Quem te ataca perde a vontade, 40s", qual: 2, dura: 40, cd: 80, cor: "roxo", sai(p, cansou) { if (cansou) ef(p, "weakness", 200, 0); } },
  ],
  passivo(p) { if (G.qual(p) === 1) { ef(p, "resistance", 20, 2); ef(p, "slowness", 20, 0); } if (G.qual(p) === 2 && agora() % 40 < 10) for (const e of emVolta(p, p.location, 6)) { ef(e, "weakness", 60, 2); ef(e, "slowness", 60, 1); part(e.dimension, "suga", peito(e), "roxo", 8, 0.8); } },
  poderes: {
    search: { nome: "Searchlight", desc: "Lê a mente: vida, alvo e quem está perto", custo: 5, cd: 3, gesto: "arco", f(p) {
      const m = mira(p, 40); arco(p); flecha(p, { dir: norma(menos(m.ponto, boca(p))), alvo: m.alvo, bate(e) { const h = vida(e), a = tentar(() => e.target); mente(e, 3); est(p).quieto = agora() + 80; aviso(p, `§d${e.nameTag || e.typeId.replace(/^.*:/, "").replace(/_/g, " ")} §c${Math.ceil(h.currentValue)}/${h.effectiveMax} §7— ${a?.id === p.id ? "§cquer te atacar" : a ? "pensa em outro" : "distraído"}`); G.fere(p, e, 1); } });
      for (const e of perto(p, 30).slice(0, 20)) mente(e, 5);
    } },
    rewrite: { nome: "Rewrite Light", desc: "Chuva de flechas: inimigos te esquecem 12s", custo: 28, cd: 12, gesto: "arco_alto", f(p) {
      arco(p); const l = perto(p, 26).slice(0, 14); if (!l.length) return "Nenhuma mente hostil por perto";
      l.forEach((e, i) => flecha(p, { dir: { x: Math.random() - 0.5, y: 1.4, z: Math.random() - 0.5 }, alvo: e, vel: 1.2, gira: 0.26, espera: 4 + i, vida: 70, fantasma: true, bate(v) { esqueceu.set(v.id, agora() + 240); G.fere(p, v, 2); prende(v, 12); mente(v, 2.4); estoura(v.dimension, peito(v), "rosa", 16, 0.8); som(v.dimension, "block.amethyst_block.chime", v.location, 1, 0.8); } }));
    } },
    nightmare: { nome: "Nightmare Teller", desc: "Prende a mente no pior pesadelo", custo: 26, cd: 10, gesto: "arco", f(p) {
      const m = mira(p, 32); if (!m.alvo) return "Mire em um inimigo"; arco(p); flecha(p, { dir: norma(menos(m.ponto, boca(p))), alvo: m.alvo, cor: "roxo", corIdx: 0, bate(e) {
        const d = e.dimension, s = CHEFE.test(e.typeId) ? 40 : jog(e) ? 40 : 100; prende(e, s); ef(e, "darkness", s + 20); ef(e, "nausea", s + 20); mente(e, s / 20); som(d, "mob.warden.heartbeat", e.location, 1.5, 0.6); som(d, "mob.ghast.moan", e.location, 0.8, 0.5);
        const vs = [0, 1, 2, 3].map((i) => peca(d, "clone", e.location, { escala: 1.2, vida: s / 20, cor: COR.treva[0] })); for (let t = 0; t < s; t += 2) depois(1 + t, p, () => { if (!vivo(e)) return; vs.forEach((v, i) => { const a = i * 1.571 + t * 0.06, r = 2.2 - (t % 20 < 6 ? 1.1 : 0); mexe(v, { x: e.location.x + Math.cos(a) * r, y: e.location.y, z: e.location.z + Math.sin(a) * r }, a * 57.3 + 90); }); if (t % 20 === 0) { G.fere(p, e, 3.5); part(d, "explode", peito(e), "treva", 18, 1); part(d, "fumaca", peito(e), "treva", 6, 0.8); } }); } });
    } },
    blackout: { nome: "Blackout", desc: "Apaga o pensamento de todos em volta", custo: 36, cd: 18, gesto: "ergue", f(p) {
      const d = p.dimension, l = p.location; peca(d, "circulo", l, { escala: 4, vida: 1.8, cor: CIRCULO.rosa }); peca(d, "impacto", l, { escala: 3, vida: 1, cor: R }); part(d, "anel", { ...l, y: l.y + 0.4 }, "rosa", 1, 14); part(d, "runa", l, "rosa", 40, 6); som(d, "mob.warden.sonic_boom", l, 0.8, 1.7); som(d, "beacon.deactivate", l, 1.2, 0.7);
      for (const e of emVolta(p, l, 13)) { prende(e, CHEFE.test(e.typeId) ? 24 : jog(e) ? 40 : 90); ef(e, "blindness", 100); G.fere(p, e, 3); mente(e, 3); }
    } },
    seta: { nome: "Blackout Arrow", desc: "Flecha certeira que desliga e explode", custo: 24, cd: 6, gesto: "arco", f(p) {
      const m = mira(p, 48); arco(p); flecha(p, { dir: norma(menos(m.ponto, boca(p))), alvo: m.alvo, escala: 1.9, vel: 2.4, raio: 1.2, bate(e) { prende(e, CHEFE.test(e.typeId) ? 24 : jog(e) ? 30 : 70); G.fere(p, e, 10); mente(e, 2.6); }, fim(q) { impacto(p, q, { raio: 3.6, dano: G.dano(p, 5), cor: "rosa", cratera: 2.4, achata: 0.9 }); } });
    } },
    jack: { nome: "Jack", desc: "Controla o alvo: ele luta por você 15s", custo: 32, cd: 14, gesto: "marionete", f(p) {
      const m = mira(p, 28); if (!m.alvo || jog(m.alvo)) return "Mire em uma criatura"; if (CHEFE.test(m.alvo.typeId)) return "Essa vontade é forte demais para o Jack"; const e = m.alvo; marionetes.set(e.id, { e, p, ate: agora() + 300 }); marcaRival(p, e); mente(e, 15); arco(p); part(e.dimension, "suga", peito(e), "rosa", 30, 1.6); som(e.dimension, "mob.elderguardian.curse", e.location, 0.4, 1.7); aviso(p, "§dJack! §7Agora ele luta por você"); est(p).quieto = agora() + 40;
    } },
    gatling: { nome: "Gatling Jack", desc: "Rajada de 16 flechas de luz", custo: 30, cd: 8, gesto: "arco_rajada", f(p) {
      for (let i = 0; i < 16; i++) depois(2 + i * 2, p, () => { const m = mira(p, 40), b = boca(p), q = norma(menos(m.ponto, b)); if (i % 3 === 0) som(p.dimension, "random.bow", b, 0.7, 1.8); flecha(p, { escala: 0.6, dir: norma({ x: q.x + (Math.random() - 0.5) * 0.14, y: q.y + (Math.random() - 0.5) * 0.14, z: q.z + (Math.random() - 0.5) * 0.14 }), alvo: m.alvo, vel: 2.3, bate(e, l) { G.fere(p, e, 2); estoura(p.dimension, l, "rosa", 10, 0.6); }, fim(l, bateu) { if (bateu) cratera(p.dimension, l, 1, { achata: 1, poupa: p }); } }); });
    } },
    chuva: { nome: "Herritt: Chuva de Luz", desc: "Centenas de flechas devastam a área", custo: 58, cd: 26, gesto: "arco_alto", f(p) {
      const d = p.dimension, l = noChao(p, mira(p, 40)); arco(p); for (const h of [15, 13]) peca(d, "circulo", { ...l, y: l.y + h }, { escala: h === 15 ? 4 : 2.4, vida: 4.6, cor: CIRCULO.rosa }); peca(d, "circulo", { ...l, y: l.y + 0.1 }, { escala: 3, vida: 4.4, cor: CIRCULO.rosa }); som(d, "beacon.power", l, 1.4, 1.4);
      for (let i = 0; i < 34; i++) depois(18 + i * 2, p, () => { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * 7, x = l.x + Math.cos(a) * r, z = l.z + Math.sin(a) * r; atira(p, { tipo: "flecha", cor: "rosa", corIdx: R, escala: 1.3, de: { x, y: l.y + 14, z }, dir: { x: 0.02, y: -1, z: 0 }, vel: 2.2, vida: 18, raio: 1.4, bate(e) { G.fere(p, e, 4); }, fim(q) { estoura(d, q, "rosa", 12, 0.9); if (i % 3 === 0) { cratera(d, q, 2, { achata: 0.7, poupa: p }); som(d, "random.explode", q, 0.5, 1.5); peca(d, "rachadura", q, { escala: 0.7, vida: 2, cor: 5 }); } } }); });
    } },
    ilusao: { nome: "Ilusão", desc: "Some da percepção de todos por 12s", custo: 22, cd: 20, gesto: "conjura", f(p) { const d = p.dimension, y = p.getRotation().y; ef(p, "invisibility", 240); ef(p, "speed", 240, 1); est(p).ilusao = agora() + 240; for (const e of emVolta(p, p.location, 24)) esqueceu.set(e.id, agora() + 240); peca(d, "clone", p.location, { escala: 1, vida: 6, cor: R, yaw: y }); part(d, "explode", peito(p), "rosa", 40, 1.2); som(d, "mob.illusion_illager.mirror_move", p.location, 1, 1.2); } },
    invasao: { nome: "Invasion Arrow", desc: "Destrava a mente do grupo: força e foco", custo: 34, cd: 30, gesto: "arco_alto", f(p) { arco(p); for (const a of [p, ...aliados(p, 20)]) { ef(a, "strength", 400, 1); ef(a, "haste", 400, 1); ef(a, "speed", 400, 0); ef(a, "night_vision", 400); tiraEf(a, "blindness", "darkness", "nausea", "weakness"); peca(p.dimension, "selo", { ...a.location, y: a.location.y + 0.4 }, { escala: 0.5, vida: 1.6, cor: CIRCULO.rosa }); part(p.dimension, "sobe", a.location, "rosa", 30, 0.8); fala(a, "§d[Gowther] §fMente destravada por 20s."); } } },
  },
});
// quem esqueceu, ou virou marionete, não consegue ferir o Gowther
portao(({ vitima: v, agressor: a }) => { if (!a || !jog(v)) return false; if ((esqueceu.get(a.id) ?? 0) > agora() || marionetes.get(a.id)?.p.id === v.id) return true; return G.ativo(v) && G.qual(v) === 2 && Math.random() < 0.5; }, 4);
cada(10, () => {
  for (const [id, t] of esqueceu) if (t < agora()) esqueceu.delete(id);
  for (const [id, m] of marionetes) {
    if (!vivo(m.e) || !tentar(() => m.p.isValid, false) || agora() > m.ate) { marionetes.delete(id); continue; }
    if (agora() % 20 >= 10) continue; const alvo = tentar(() => m.e.dimension.getEntities({ location: m.e.location, maxDistance: 14 }), []).filter((x) => x.id !== id && !marionetes.has(x.id) && hostil(m.p, x)).sort((a, b) => dist(a.location, m.e.location) - dist(b.location, m.e.location))[0];
    part(m.e.dimension, "rastro", m.e.getHeadLocation(), "rosa", 2, 0.3); if (!alvo) continue;
    const v = norma(menos(alvo.location, m.e.location)); if (dist(alvo.location, m.e.location) > 2.4) tentar(() => m.e.applyKnockback({ x: v.x * 0.9, z: v.z * 0.9 }, 0.22)); else { fere(m.p, alvo, 5); tentar(() => alvo.applyDamage(1, { cause: "entityAttack", damagingEntity: m.e })); part(m.e.dimension, "explode", peito(alvo), "rosa", 14, 0.8); }
  }
});
world.afterEvents.entityHurt.subscribe(({ damageSource: { damagingEntity: a } }) => tentar(() => { if (a && jog(a) && est(a).ilusao > agora()) { est(a).ilusao = 0; tiraEf(a, "invisibility"); } }));
export const poderes = G;
