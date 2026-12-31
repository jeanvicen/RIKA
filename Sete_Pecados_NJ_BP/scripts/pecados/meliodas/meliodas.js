// Meliodas, o Dragão da Ira: a bainha nas costas, o Cabo do Dragão, Full Counter e o poder dos demônios.
import { N, tentar, agora, est, aviso, ef, tiraEf, dist, soma, norma, menos, peito, ladoDe } from "../../nucleo/base.js";
import { world, system } from "@minecraft/server";
import { part, som, peca, mexe, apaga, gesto, CIRCULO, COR } from "../../nucleo/efeitos.js";
import { mira, emVolta, depois, vivo, vida, portao, fere, cancelaTiros } from "../../nucleo/combate.js";
import { criaKit } from "../../nucleo/kit.js";
import { canta } from "../../nucleo/canto.js";
import { daVoo } from "../../nucleo/voo.js";
import { impacto, corte, investe, noChao, perto, segue, corre } from "../../nucleo/golpes.js";

const TR = COR.treva[0], jog = (e) => e.typeId === "minecraft:player", ARMA = N + "cabo_dragao";
const negro = (e) => { ef(e, "wither", 100, 1); tiraEf(e, "regeneration", "absorption"); tentar(() => e.setOnFire(4, true)); };      // chama negra: queima e não deixa curar
const M = criaKit({
  id: "meliodas", nome: "Meliodas", cor: "treva", circulo: "treva", vestes: [N + "meliodas", N + "meliodas_marca", N + "meliodas_assalto", N + "meliodas_rei"], vesteNome: "§2Bainha do Dragão", titulo: "§2Meliodas", subtitulo: "§7Dragão da Ira — capitão dos Sete Pecados",
  ensina: ["§2[Meliodas] §fA bainha nas costas e a espada agora são tuas e não se perdem.", "§7Puxe a espada para a mão: ela sai da bainha. Agachar 2x escolhe o golpe.", "§7Sem a espada: agachar 2x abre as transformações, os poderes e as roupas."],
  arma: { id: ARMA, nome: "§2Cabo do Dragão" }, roupas: [["meliodas", "Colete do Chapéu de Javali"], ["meliodas_demonio", "Traje do Clã dos Demônios"]], energia: { nome: "Ira", max: 100, regen: 7, cor: "§a" },
  forca: (p) => [1, 1.4, 1.9, 2.4][Math.max(0, M.qual(p))] ?? 1,
  formas: [
    { id: "marca", nome: "Marca do Demônio", desc: "Trevas despertas: força ×1,4 por 90s", qual: 1, dura: 90, cd: 25 },
    { id: "assalto", nome: "Modo Assalto", desc: "Asas de trevas, voo e força ×1,9 por 60s", qual: 2, dura: 60, cd: 70, sai(p, c) { if (c) { ef(p, "weakness", 200, 0); ef(p, "slowness", 200, 0); } } },
    { id: "rei", nome: "Rei Demônio", desc: "O poder inteiro: ×2,4 por 45s", qual: 3, dura: 45, cd: 150, pode: (p) => ((vida(p)?.currentValue ?? 20) > 14 || M.qual(p) === 2 ? undefined : "Fraco demais para segurar esse poder: fique com mais de 14 de vida ou entre pelo Modo Assalto"), entra(p) { impacto(p, p.location, { raio: 9, dano: 10, cor: "treva", cratera: 4, achata: 0.3 }); }, sai(p, c) { if (c) { ef(p, "weakness", 300, 1); ef(p, "slowness", 300, 1); } } },
  ],
  passivo(p) {
    const q = M.qual(p); if (q < 1) return; ef(p, "strength", 20, q - 1); ef(p, "resistance", 20, q - 1); ef(p, "regeneration", 60, q > 1 ? 1 : 0); ef(p, "speed", 20, q - 1); part(p.dimension, "chama", p.location, "treva", 3 + q * 2, 0.5 + q * 0.15);
    if (q === 3 && agora() % 20 < 10) for (const e of emVolta(p, p.location, 6)) { fere(p, e, 1); negro(e); }
  },
  aoTirar(p) { est(p).contra = undefined; },
  poderes: {
    contra: { nome: "Full Counter", desc: "Por 3s devolve todo golpe com o dobro", custo: 20, cd: 5, gesto: "contra", f(p) { guarda(p, "full", 60); } },
    vanish: { nome: "Counter Vanish", desc: "Apaga golpes e projéteis por 4s", custo: 14, cd: 8, gesto: "guarda", f(p) { guarda(p, "vanish", 80); const n = cancelaTiros(p.dimension, p.location, 12, p.id); if (n) aviso(p, `§7${n} magia${n > 1 ? "s" : ""} apagada${n > 1 ? "s" : ""}`); } },
    revide: { nome: "Revenge Counter", desc: "Absorve tudo por 5s e solta de uma vez", custo: 45, cd: 25, gesto: "aguenta", f(p) {
      guarda(p, "revide", 100); const d = p.dimension, b = segue(p, peca(d, "esfera", p.location, { escala: 1.2, vida: 5.2, cor: TR }), 100, () => ({ x: 0, y: 2.1, z: 0 })); depois(100, p, () => { const g = est(p).junto ?? 0; est(p).junto = 0; apaga(b); gesto(p, "estocada"); const r = Math.min(12, 6 + g * 0.12); impacto(p, p.location, { raio: r, dano: M.dano(p, 9) + g * 1.5, cor: "treva", cratera: r * 0.6, achata: 0.45, forca: 2.2 }); peca(d, "pilar", p.location, { escala: 2.4, vida: 1.2, cor: TR }); aviso(p, `§5Revenge Counter! §7${Math.round(g)} de dano devolvido`); });
    } },
    inferno: { nome: "Hellblaze", desc: "Corte de chamas negras que não apagam", custo: 18, cd: 3, gesto: "corte_h", f(p) { corte(p, { tipo: "corte", cor: "treva", escala: 2.2, dano: M.dano(p, 7), cava: 1.5, vida: 22, efeito: negro, rola: 0.9 }); som(p.dimension, "mob.blaze.shoot", p.location, 1.2, 0.5); part(p.dimension, "chama", p.location, "treva", 20, 1); } },
    mil: { nome: "Divine Thousand Slice", desc: "Mil cortes no alvo num piscar de olhos", custo: 34, cd: 10, gesto: "mil_cortes", f(p) {
      const m = mira(p, 22); if (!m.alvo) return "Mire em um inimigo"; const e = m.alvo, d = p.dimension; est(p).intocavel = agora() + 34; for (let k = 0; k < 14; k++) depois(2 + k * 2, p, () => { if (!vivo(e)) return; if (k % 4 === 0) investe(p, e, 2, "luz", k * 1.3); const q = peito(e); peca(d, "corte", { x: q.x, y: q.y - 0.6, z: q.z }, { escala: 1.1 + Math.random() * 0.8, vida: 0.35, cor: k % 3 ? COR.luz[0] : TR, yaw: Math.random() * 360, comp: 0.1 + Math.random() * 1.8 }); M.fere(p, e, 1.6); part(d, "caco", q, "luz", 8, 1.6); som(d, "item.trident.hit", q, 0.7, 1.4 + Math.random() * 0.4); });
      depois(34, p, () => { if (vivo(e)) { impacto(p, e.location, { raio: 4.5, dano: M.dano(p, 6), cor: "treva", cratera: 3 }); } });
    } },
    clones: { nome: "Lostvayne: Clones", desc: "4 corpos reais lutam ao lado por 14s", custo: 38, cd: 20, gesto: "selo_mao", f(p) {
      const d = p.dimension; som(d, "mob.illusion_illager.mirror_move", p.location, 1.2, 0.8); const cs = [0, 1, 2, 3].map((i) => { const a = i * 1.571 + 0.78, l = p.location; return { a, l: { x: l.x + Math.cos(a) * 1.8, y: l.y, z: l.z + Math.sin(a) * 1.8 }, e: peca(d, "clone", l, { vida: 14, cor: TR, yaw: p.getRotation().y }) }; });
      for (let t = 0; t < 278; t++) depois(1 + t, p, () => cs.forEach((c, i) => { if (p.dimension.id !== d.id) return; const al = t % 4 === 0 ? (c.al = perto(p, 14)[i % Math.max(1, Math.min(4, perto(p, 14).length))]) : c.al, foi = vivo(al), l = p.location, vai = foi ? { x: al.location.x + Math.cos(c.a + t * 0.05) * 1.7, y: al.location.y, z: al.location.z + Math.sin(c.a + t * 0.05) * 1.7 } : { x: l.x + Math.cos(c.a) * 1.9, y: l.y, z: l.z + Math.sin(c.a) * 1.9 }, k = foi ? 0.34 : 0.22; c.l = { x: c.l.x + (vai.x - c.l.x) * k, y: c.l.y + (vai.y - c.l.y) * k, z: c.l.z + (vai.z - c.l.z) * k }; const o = foi ? menos(al.location, c.l) : { x: ladoDe(p).fx, z: ladoDe(p).fz }; mexe(c.e, c.l, Math.atan2(-o.x, o.z) * 57.3); if (foi && (t + i * 4) % 16 === 0 && dist(c.l, al.location) < 3) { M.fere(p, al, 2.6); peca(d, "corte", { ...peito(al), y: al.location.y + 0.4 }, { escala: 1, vida: 0.35, cor: TR, yaw: Math.atan2(-o.x, o.z) * 57.3, comp: Math.random() * 1.8 + 0.1 }); som(d, "game.player.attack.sweep", c.l, 0.7, 1.1); } }));
      for (const c of cs) part(d, "explode", { ...c.l, y: c.l.y + 1 }, "treva", 24, 0.9);
    } },
    dragao: { nome: "Dragão da Ira", desc: "Dragão de trevas que rasga tudo", custo: 40, cd: 13, gesto: "corte_v", f(p) { som(p.dimension, "mob.enderdragon.growl", p.location, 1, 0.8); depois(4, p, () => corte(p, { tipo: "dragao", cor: "treva", escala: 2, dano: M.dano(p, 12), cava: 2.4, vel: 1.1, vida: 34, efeito: negro, alvo: mira(p, 40).alvo, gira: 0.1, final(l) { impacto(p, l, { raio: 5.5, dano: M.dano(p, 8), cor: "treva", cratera: 3.6, achata: 0.9 }); } })); } },
    fendas: { nome: "Enchant: Hellblaze", desc: "Golpe no chão: três fendas em chamas", custo: 30, cd: 9, gesto: "crava", f(p) { const d = p.dimension; depois(7, p, () => { impacto(p, p.location, { raio: 3.5, dano: M.dano(p, 5), cor: "treva", cratera: 0 }); for (const o of [-0.42, 0, 0.42]) corre(p, { passos: 9, de: 2.5, salto: 1.8, ritmo: 2, desvio: o }, (q, i) => { peca(d, "chamas", q, { escala: 0.8 + i * 0.05, vida: 2.4, cor: TR }); part(d, "chama", q, "treva", 14, 0.7); if (i % 2) impacto(p, q, { raio: 2.2, dano: M.dano(p, 5), cor: "treva", cratera: 1.5, efeito: negro }); }); }); } },
    trilhao: { nome: "Trillion Dark", desc: "Junta 2s de trevas e apaga a paisagem", custo: 85, cd: 50, gesto: null, f(p) {
      const d = p.dimension, l = noChao(p, mira(p, 48)), s = peca(d, "esfera", { ...p.location, y: p.location.y + 4 }, { escala: 3.4, vida: 2.4, cor: TR }), c = peca(d, "circulo", l, { escala: 5, vida: 3.6, cor: CIRCULO.treva }); som(d, "mob.wither.spawn", p.location, 0.8, 0.7);
      canta(p, { ticks: 40, nome: "Trillion Dark", limite: 14, cancela() { apaga(s); apaga(c); }, passo(k, n) { if (n % 4 === 0) { part(d, "suga", { ...p.location, y: p.location.y + 5.4 }, "treva", 30, 4); part(d, "chama", l, "treva", 14, 5); } }, fim() { apaga(s); gesto(p, "corte_v"); const de = { ...p.location, y: p.location.y + 5 }, q = peca(d, "esfera", de, { escala: 4.5, vida: 1.4, cor: TR }); for (let t = 0; t < 12; t++) depois(1 + t, p, () => { const x = soma(de, menos(l, de), (t + 1) / 12); mexe(q, x); part(d, "chama", x, "treva", 14, 2); }); depois(13, p, () => { apaga(q); peca(d, "pilar", l, { escala: 5, vida: 2.4, cor: TR }); impacto(p, l, { raio: 13, dano: M.dano(p, 26), cor: "treva", cratera: 9, achata: 0.6, forca: 2.6, sobe: 1, efeito: negro }); peca(d, "impacto", { ...l, y: l.y + 1 }, { escala: 5, vida: 1.6, cor: 0 }); }); } });
    } },
  },
});
daVoo((p) => (M.qual(p) >= 2 ? { k: 0.95, corre: 2, cor: "treva" } : undefined));
function guarda(p, tipo, ticks) {
  est(p).contra = { tipo, ate: agora() + ticks }; est(p).junto = 0; const d = p.dimension; segue(p, peca(d, "selo", p.location, { escala: 0.75, vida: ticks / 20, cor: tipo === "full" ? CIRCULO.flor : CIRCULO.treva }), ticks, () => { const L = ladoDe(p); return { x: L.fx * 0.9, y: 0.2, z: L.fz * 0.9 }; }); part(d, "suga", peito(p), tipo === "full" ? "fada" : "treva", 26, 1.6); som(d, "item.shield.block", p.location, 1, 0.8); som(d, "beacon.activate", p.location, 0.6, 1.8);
}
portao(({ vitima: p, agressor: a, dano, causa }) => {
  if (!jog(p)) return false; const c = est(p).contra; if (!c || c.ate < agora() || causa === "void" || causa === "selfDestruct" || causa === "override") return false;
  if (c.tipo === "revide") est(p).junto = Math.min(60, (est(p).junto ?? 0) + dano); system.run(() => tentar(() => {
    const d = p.dimension, q = soma(peito(p), a ? norma(menos(peito(a), peito(p))) : { x: 0, y: 0, z: 0 }); part(d, "onda", q, c.tipo === "full" ? "fada" : "treva", 1, 1.8); part(d, "explode", q, c.tipo === "full" ? "fada" : "treva", 24, 1.1); som(d, "item.trident.hit", q, 1, 0.7);
    if (c.tipo !== "full" || !a || !vivo(a) || a.id === p.id) return; const n = Math.min(60, Math.max(6, dano * (causa === "entityAttack" ? 2 : 3))); gesto(p, "contra_solta", 0.1); const v = norma(menos(peito(a), q)); corte(p, { cor: "treva", escala: 1.4 + n * 0.02, dir: v, alvo: a, gira: 0.5, vel: 2, dano: jog(a) ? n * 0.6 : M.dano(p, n / 2), vida: 20, cava: 0, final(l) { impacto(p, l, { raio: 3 + n * 0.05, dano: n * 0.25, cor: "treva", cratera: 1.8 + n * 0.04 }); } }); aviso(p, "§a§lFULL COUNTER!"); est(p).quieto = agora() + 24;
  })); return true;
}, 3);
// sacar a espada da bainha
world.afterEvents.playerHotbarSelectedSlotChange.subscribe(({ player: p, itemStack: i }) => tentar(() => { const s = est(p), tem = i?.typeId === ARMA; if (tem && !s.sacada && M.ativo(p)) { gesto(p, "saca", 0.12); som(p.dimension, "item.trident.return", p.location, 0.7, 1.4); part(p.dimension, "rastro", { ...peito(p), y: p.location.y + 1.7 }, "luz", 6, 0.4); } else if (!tem && s.sacada && M.ativo(p)) { gesto(p, "guarda_espada", 0.12); som(p.dimension, "item.trident.hit_ground", p.location, 0.5, 1.6); } s.sacada = tem; }));
export const poderes = M;
