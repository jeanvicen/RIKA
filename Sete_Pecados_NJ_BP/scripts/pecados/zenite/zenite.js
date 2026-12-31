// Zênite, o Ferreiro do Sol: a forja acende com a luz do dia. O corpo cresce até a altura de um Iron Golem; com a brasa cheia sob sol aberto, Sol a Pino.
import { world } from "@minecraft/server";
import { N, tentar, agora, est, aviso, ef, tiraEf, soma, menos, peito, fala, ladoDe } from "../../nucleo/base.js";
import { part, som, peca, mexe, apaga, gesto, CIRCULO, COR } from "../../nucleo/efeitos.js";
import { mira, emVolta, empurra, prende, depois, vivo, vida, fere, portao } from "../../nucleo/combate.js";
import { criaKit } from "../../nucleo/kit.js";
import { veste } from "../../nucleo/itens.js";
import { cratera } from "../../nucleo/estrago.js";
import { incha, normal } from "../../nucleo/gigante.js";
import { despe, revesteRoupa } from "../../nucleo/roupas.js";
import { impacto, corte, noChao, estoura, segue, investe, corre } from "../../nucleo/golpes.js";

const SOL = COR.sol[0], V = { noite: 0, dia: 1, unico: 2 };
const GOLEM = 2, MAIOR = 3;                                   // 1,5x = altura do Iron Golem; Sol a Pino passa disso
export const hora = () => tentar(() => world.getTimeOfDay(), 6000);
const noite = () => { const t = hora(); return t > 12800 && t < 23200; };
/** 0,85 à noite, 1 ao nascer do sol, 2,2 ao meio-dia */
export const sunshine = () => { const t = hora(); if (noite()) return 0.85; const x = t >= 23200 ? t - 24000 : t; return 1 + 1.2 * Math.max(0, Math.cos((x - 6000) / 6800 * Math.PI / 2)); };
const queima = (e) => tentar(() => e.setOnFire(8, true));
const relogio = () => { const t = (hora() / 1000 + 6) % 24, h = Math.floor(t); return `${String(h).padStart(2, "0")}:${String(Math.floor((t - h) * 60)).padStart(2, "0")}`; };
const X = criaKit({
  id: "zenite", nome: "Zênite", cor: "sol", circulo: "sol", vestes: [N + "zenite", N + "zenite_dia", N + "zenite_unico"], vesteNome: "§6Diadema do Zênite", titulo: "§6Zênite", subtitulo: "§7o Ferreiro do Sol",
  ensina: ["§6[Zênite] §fO diadema e o machado Alvorada agora são teus e não se perdem.", "§7De dia o corpo cresce, a roupa rasga e o machado pega fogo.", "§7Sol a Pino: brasa cheia e céu aberto em cima da cabeça."],
  arma: { id: N + "alvorada", nome: "§6Machado Alvorada" }, roupas: [["zenite", "Túnica de Ferreiro"], ["zenite_gala", "Manto do Poente"]], energia: { nome: "Brasa", max: 100, regen: 5, cor: "§6" },
  forca: (p) => (X.qual(p) === V.unico ? 3 : sunshine()), topo: (p) => `Hora: §6${relogio()}§r · Luz do dia: §6×${X.forca(p).toFixed(2)}§r`,
  formas: [{ id: "unico", nome: "Sol a Pino", desc: "Um minuto invencível: força ×3", qual: V.unico, dura: 60, cd: 180, minimo: 100, pode: (p) => (noite() ? "O sol já se pôs" : tentar(() => p.dimension.getTopmostBlock({ x: p.location.x, z: p.location.z }).location.y, -99) > p.location.y + 0.5 ? "Precisa de céu aberto" : undefined), gesto: "rasga", espera: 16, entra(p) { unico(p); }, sai(p, c) { tiraEf(p, "strength", "resistance", "regeneration"); if (c) { ef(p, "weakness", 400, 1); ef(p, "slowness", 400, 1); fala(p, "§7O minuto acabou. O corpo cobra."); } est(p).solQual = undefined; incha(p, GOLEM); } }],
  aoTirar(p) { normal(p); revesteRoupa(p); est(p).solQual = undefined; },
  passivo(p) {
    if (p.getComponent("minecraft:equippable")?.getEquipment("Mainhand")?.typeId === N + "alvorada" && X.qual(p) > 0) { const L = ladoDe(p), l = p.location, e = X.qual(p) === V.unico ? 1.75 : 1.5; part(p.dimension, "chama", { x: l.x + (L.fx * 0.9 + L.dx * 0.45) * e, y: l.y + 1.5 * e, z: l.z + (L.fz * 0.9 + L.dz * 0.45) * e }, "sol", 6, 0.45); }
    const q = X.qual(p), s = est(p), dia = p.getDynamicProperty(N + "sol_dia"), hoje = tentar(() => world.getDay(), 0), t = hora();
    if (q === V.unico) { ef(p, "strength", 20, 3); ef(p, "resistance", 20, 3); ef(p, "regeneration", 60, 2); ef(p, "fire_resistance", 40); part(p.dimension, "chama", p.location, "sol", 12, 0.9); part(p.dimension, "sobe", p.location, "sol", 6, 1.2); for (const e of emVolta(p, p.location, 6)) { fere(p, e, 2); queima(e); } return; }
    const vai = noite() ? V.noite : V.dia; if (q !== vai) { const primeira = s.solQual === undefined; s.solQual = vai; if (vai) { rasga(p, V.dia, GOLEM); fala(p, "§6O sol subiu. O ferreiro despertou."); } else { veste(p, X.pecado, vai); incha(p, 0); revesteRoupa(p); } if (!primeira && !vai) { part(p.dimension, vai ? "clarao" : "fumaca", peito(p), "sol", vai ? 1 : 14, vai ? 3 : 0.8); som(p.dimension, vai ? "beacon.activate" : "beacon.deactivate", p.location, 0.9, 0.8); fala(p, vai ? "§6O sol nasceu, e a forja acendeu." : "§7O sol se foi. A forja descansa."); } }
    if (vai === V.dia) { const k = sunshine(); ef(p, "strength", 20, k > 1.8 ? 2 : k > 1.3 ? 1 : 0); ef(p, "resistance", 20, k > 1.6 ? 1 : 0); ef(p, "fire_resistance", 40); X.enche(p, k); if (agora() % 20 < 10) part(p.dimension, "sobe", p.location, "sol", 3, 0.7); } else X.enche(p, 0.5);
  },
  poderes: {
    corta: { nome: "Racha-Chão", desc: "Machadada que parte o chão", custo: 14, cd: 3, gesto: "machado", f(p) { depois(7, p, () => { corte(p, { cor: "sol", escala: 2.2, dano: X.dano(p, 5), cava: 1.7, vida: 16, rola: 1, efeito: queima }); som(p.dimension, "mace.smash_air", p.location, 1.3, 0.6); }); } },
    cruel: { nome: "Sol de Bolso", desc: "Um sol em miniatura cai sobre o alvo", custo: 45, cd: 14, gesto: "ergue_peso", f(p) { cruel(p, 1); } },
    pride: { nome: "Estouro Solar", desc: "O sol explode e derrete a paisagem", custo: 80, cd: 40, gesto: "ergue_peso", f(p) { cruel(p, 2.1); } },
    carga: { nome: "Fornalha Aberta", desc: "Descarrega todo o calor guardado", custo: 30, cd: 12, gesto: "machado_gira", f(p) {
      const s = X.e(p), g = s.v - 30, d = p.dimension; s.v = 30; part(d, "suga", peito(p), "sol", 60, 3); som(d, "beacon.power", p.location, 1.4, 0.7);
      depois(12, p, () => { const L = ladoDe(p), v = p.getViewDirection(), q0 = peito(p); som(d, "mob.wither.shoot", p.location, 1.3, 0.5); for (let k = 1; k < 12; k++) depois(k, p, () => { const q = soma(q0, v, k * 2.2), r = 1.6 + k * 0.22 + g * 0.012; peca(d, "chamas", { ...q, y: q.y - 1 }, { escala: r * 0.8, vida: 0.9, cor: SOL }); part(d, "chama", q, "sol", 22, r); part(d, "explode", q, "sol", 16, r); cratera(d, q, r * 0.85, { achata: 1, borda: ["minecraft:magma", "minecraft:blackstone"], poupa: p }); for (const e of emVolta(p, q, r + 1)) { X.fere(p, e, 3 + g * 0.05); queima(e); empurra(e, L.fx, L.fz, 1.2, 0.3); } }); });
    } },
    espada: { nome: "Lâmina do Meridiano", desc: "A mão vira espada: um corte, fim", custo: 55, cd: 16, gesto: "espada_divina", f(p) {
      const d = p.dimension; peca(d, "selo", p.location, { escala: 0.9, vida: 1, cor: CIRCULO.sol }); part(d, "suga", { ...p.location, y: p.location.y + 2.6 }, "sol", 60, 2.6); som(d, "beacon.activate", p.location, 1.2, 0.6); if (X.qual(p) !== V.noite) est(p).intocavel = agora() + 14;
      depois(13, p, () => { corte(p, { cor: "sol", escala: 4.4, dano: X.dano(p, 15), cava: 3, vel: 2, vida: 22, rola: 1.9, forca: 2, efeito: queima }); corre(p, { passos: 11, de: 2, salto: 2.6, ritmo: 1 }, (q, i) => { peca(d, "rachadura", q, { escala: 1.2, vida: 4, cor: 1, yaw: p.getRotation().y }); if (i % 2) impacto(p, q, { raio: 3, dano: 0, cor: "sol", cratera: 2.4, achata: 0.8 }); }); som(d, "item.trident.thunder", p.location, 1.4, 0.7); });
    } },
    lanca: { nome: "Agulha de Luz", desc: "Lança solar que atravessa montanha", custo: 38, cd: 11, gesto: "arremessa", f(p) { depois(5, p, () => { corte(p, { tipo: "agulha", cor: "sol", escala: 3, dano: X.dano(p, 10), cava: 1.9, vel: 2.6, vida: 26, efeito: queima, alvo: mira(p, 50).alvo, gira: 0.1, final(l) { impacto(p, l, { raio: 5, dano: X.dano(p, 6), cor: "sol", cratera: 3.4, achata: 1, fogo: 6 }); } }); som(p.dimension, "item.trident.throw", p.location, 1.4, 0.6); }); } },
    prominencia: { nome: "Roda de Fogo", desc: "Línguas de fogo giram em volta de você", custo: 42, cd: 18, gesto: "giro_longo", f(p) {
      const d = p.dimension; som(d, "mob.ghast.fireball", p.location, 1.3, 0.5); const cs = [0, 1, 2, 3, 4].map(() => peca(d, "chamas", p.location, { escala: 1.7, vida: 6, cor: SOL })); for (let t = 0; t < 118; t++) depois(1 + t, p, () => { cs.forEach((c, i) => { const a = i * 1.257 + t * 0.16, r = 3 + Math.sin(t * 0.09) * 1.6, q = { x: p.location.x + Math.cos(a) * r, y: p.location.y, z: p.location.z + Math.sin(a) * r }; mexe(c, q); if ((t + i) % 5 === 0) { part(d, "chama", q, "sol", 8, 0.8); for (const e of emVolta(p, q, 1.9)) { X.fere(p, e, 2.4); queima(e); empurra(e, e.location.x - p.location.x, e.location.z - p.location.z, 0.8, 0.3); } } if (t % 20 === i * 4) cratera(d, { ...q, y: q.y + 0.6 }, 1.6, { achata: 0.8, borda: ["minecraft:magma"], poupa: p }); }); if (t % 14 === 0) som(d, "fire.fire", p.location, 1.4, 0.7); });
    } },
    orgulho: { nome: "Peso do Meio-Dia", desc: "Pura presença: todos caem de joelhos", custo: 20, cd: 15, gesto: "orgulho", f(p) { const d = p.dimension; depois(8, p, () => { peca(d, "impacto", p.location, { escala: 3.6, vida: 1.2, cor: SOL }); part(d, "anel", { ...p.location, y: p.location.y + 0.4 }, "sol", 1, 15); som(d, "mob.ravager.roar", p.location, 1.4, 0.5); for (const e of emVolta(p, p.location, 14)) { prende(e, /dragon|wither$|warden/.test(e.typeId) ? 14 : 50); ef(e, "weakness", 160, 1); queima(e); X.fere(p, e, 2); } }); } },
    leap: { nome: "Queda do Sol", desc: "Cai do céu em cima do alvo", custo: 26, cd: 9, gesto: "salto", f(p) { const d = p.dimension, m = mira(p, 30); est(p).semQueda = agora() + 80; tentar(() => p.applyKnockback({ x: 0, z: 0 }, 1.5)); part(d, "anel", p.location, "sol", 1, 3); depois(15, p, () => { if (vivo(m.alvo)) investe(p, m.alvo, 1.4, "sol"); else { const q = noChao(p, m, 30); tentar(() => p.tryTeleport({ ...q, y: q.y + 0.1 }, { checkForBlocks: true })); } gesto(p, "soco_baixo"); impacto(p, p.location, { raio: 6, dano: X.dano(p, 7), cor: "sol", cratera: 3.4, achata: 0.45, fogo: 5, sobe: 0.9 }); }); } },
  },
});
// o despertar: o corpo encolhe, incha e a roupa estoura em tiras
function rasga(p, qual, tam) {
  const d = p.dimension; gesto(p, "rasga", 0.25); est(p).quieto = agora() + 40; som(d, "mob.warden.heartbeat", p.location, 1.6, 0.7); part(d, "suga", peito(p), "sol", 50, 3); peca(d, "circulo", p.location, { escala: 1.5, vida: 2.6, cor: CIRCULO.sol });
  depois(8, p, () => { som(d, "mob.warden.heartbeat", p.location, 1.8, 0.9); som(d, "armor.equip_leather", p.location, 1.4, 0.6); part(d, "vapor", peito(p), "vapor", 14, 0.7); });
  depois(15, p, () => {
    if (!X.ativo(p)) return; const l = p.location, c = peito(p); if (X.qual(p) !== qual) veste(p, X.pecado, qual); despe(p); incha(p, tam); peca(d, "trapos", l, { escala: 1.2, vida: 2.4, yaw: p.getRotation().y }); peca(d, "impacto", l, { escala: 1.4, vida: 1, cor: SOL }); peca(d, "pilar", l, { escala: 1.5, vida: 1.4, cor: SOL });
    part(d, "explode", c, "sol", 70, 2.6); part(d, "clarao", c, "sol", 1, 4); part(d, "chama", l, "sol", 40, 1.4); part(d, "anel", { ...l, y: l.y + 0.3 }, "sol", 1, 9); som(d, "armor.equip_leather", l, 1.6, 0.4); som(d, "mob.ravager.roar", l, 1.3, 0.6); som(d, "beacon.activate", l, 1.2, 0.7); for (const e of emVolta(p, l, 5)) { empurra(e, e.location.x - l.x, e.location.z - l.z, 1.6, 0.4); queima(e); }
  });
}
// de dia, até o golpe comum da Alvorada sai pegando fogo
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => tentar(() => { if (p?.typeId !== "minecraft:player" || !X.ativo(p) || X.qual(p) < 1 || p.getComponent("minecraft:equippable").getEquipment("Mainhand")?.typeId !== N + "alvorada" || !vivo(e)) return; const s = est(p); if ((s.brasa ?? 0) > agora()) return; s.brasa = agora() + 9; queima(e); X.fere(p, e, 3); const q = peito(e), L = ladoDe(p); peca(p.dimension, "corte", { ...q, y: q.y - 0.6 }, { escala: 1.3, vida: 0.35, cor: SOL, yaw: p.getRotation().y, comp: 1.6 }); part(p.dimension, "chama", e.location, "sol", 16, 0.7); part(p.dimension, "explode", q, "sol", 20, 1.2); empurra(e, L.fx, L.fz, 1.1, 0.35); som(p.dimension, "mob.blaze.shoot", q, 0.8, 0.7); X.enche(p, 3); }));
function unico(p) { const d = p.dimension, l = p.location; rasga(p, V.unico, MAIOR); tentar(() => vida(p).setCurrentValue(vida(p).effectiveMax)); impacto(p, l, { raio: 9, dano: 12, cor: "sol", cratera: 4, achata: 0.3, fogo: 8, forca: 2 }); segue(p, peca(d, "sol", { ...l, y: l.y + 5 }, { escala: 0.9, vida: 6, cor: SOL }), 118, () => ({ x: 0, y: 5, z: 0 }), false); tentar(() => p.onScreenDisplay.setTitle("§6§lO ÚNICO", { subtitle: "§eMeio-dia", fadeInDuration: 4, stayDuration: 40, fadeOutDuration: 12 })); }
function cruel(p, k) {
  const d = p.dimension, l = noChao(p, mira(p, 44)), r = 1.1 * k * Math.min(1.5, Math.sqrt(X.forca(p))), alto = 4 + r * 3.2, s = peca(d, "sol", { ...p.location, y: p.location.y + alto }, { escala: r, vida: 4, cor: SOL }); som(d, "mob.blaze.breathe", p.location, 1.6, 0.4); som(d, "beacon.power", p.location, 1.4, 0.5); peca(d, "circulo", { ...l, y: l.y + 0.08 }, { escala: 2 + 1.6 * k, vida: 2.6, cor: CIRCULO.sol });
  let q = { ...p.location, y: p.location.y + alto }; const n = Math.round(20 + 8 * k);
  for (let t = 0; t < n; t++) depois(1 + t, p, () => { q = { ...p.location, y: p.location.y + alto }; mexe(s, q); if (t % 3 === 0) { part(d, "suga", q, "sol", 30, 3 + r * 2); for (const e of emVolta(p, q, 6 + r * 2)) queima(e); } });
  depois(n, p, () => { gesto(p, "arremessa"); som(d, "mob.ghast.fireball", p.location, 1.6, 0.4); });
  for (let t = 1; t <= 16; t++) depois(n + t, p, () => { const x = soma(q, menos({ ...l, y: l.y + r }, q), (t / 16) ** 1.5); mexe(s, x); part(d, "chama", x, "sol", 16, r * 1.4); part(d, "explode", x, "sol", 10, r); });
  depois(n + 17, p, () => { apaga(s); const R = 5.5 * k * Math.min(1.35, Math.sqrt(X.forca(p))); peca(d, "pilar", l, { escala: 2.2 * k, vida: 1.8, cor: SOL }); impacto(p, l, { raio: Math.min(15, R), dano: X.dano(p, 11 * Math.sqrt(k)), cor: "sol", cratera: Math.min(11, R * 0.72), achata: 0.6, forca: 1.8, fogo: 10, efeito: queima }); for (let i = 0; i < 6 * k; i++) { const a = i * 1.7, w = R * (0.4 + (i % 3) * 0.25); depois(3 + i * 2, p, () => { const g = { x: l.x + Math.cos(a) * w, y: l.y + 0.4, z: l.z + Math.sin(a) * w }; peca(d, "chamas", g, { escala: 1.3, vida: 3, cor: SOL }); estoura(d, g, "sol", 24, 1.8); }); } });
}
// o sol não queima o próprio dono
portao(({ vitima: p, causa }) => p.typeId === "minecraft:player" && X.ativo(p) && X.qual(p) > 0 && ["fire", "fireTick", "lava", "magma"].includes(causa), 2);
export const poderes = X;
