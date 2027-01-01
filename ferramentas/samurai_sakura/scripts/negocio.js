// Negócio de aldeão: para quem não é dono da vila, tudo tem preço. Cada morador tem ofertas próprias, estoque por dia e nível de freguês.
import { world, system } from "@minecraft/server";
import { N, tentar, inv, aviso, som, fx, acima, est } from "./nucleo.js";
import { tela } from "./tela.js";
import { OFICIOS } from "./dados.js";
import { oficioDe, DADIVAS, idDe, ganha, dizer, vilaDe } from "./vila.js";
import { gestoDe } from "./tecnicas.js";
// quanto vale em esmeraldas um punhado de cada coisa; o que não está aqui vale 2
const VALE = { netherite_ingot: 30, netherite_sword: 46, netherite_pickaxe: 46, netherite_axe: 44, netherite_shovel: 36, totem_of_undying: 40, diamond: 6, emerald: 1, emerald_block: 9, golden_apple: 8, enchanted_book: 14, enchanting_table: 24, saddle: 8, ender_pearl: 3, spyglass: 6, iron_ingot: 1, gold_ingot: 2, cristal_sakura: 5, iron_sword: 7, shield: 5, jukebox: 9, cake: 3, name_tag: 9, experience_bottle: 2 };
const valor = (x) => VALE[x.replace(N, "")] ?? 2;
const PT = { bread: "pão", wheat: "trigo", carrot: "cenoura", potato: "batata", iron_ingot: "barra de ferro", raw_iron: "ferro bruto", coal: "carvão", cod: "bacalhau", salmon: "salmão", cherry_log: "tronco de cerejeira", oak_log: "tronco de carvalho", cobblestone: "pedregulho", string: "linha", leather: "couro", paper: "papel", book: "livro", arrow: "flecha", emerald: "esmeralda", diamond: "diamante", beef: "carne crua", pink_wool: "lã rosa", stick: "graveto", rotten_flesh: "carne podre", bone: "osso", gold_ingot: "barra de ouro" };
const nome = (k) => PT[k] ?? k.replace(/^\w+:/, "").replaceAll("_", " ");
/** o que cada ofício compra: [item, quantos por 1 esmeralda] */
const COMPRA = { lider: [["diamond", 1]], minerador: [["coal", 15], ["raw_iron", 6]], agricultor: [["wheat", 20], ["carrot", 22], ["potato", 26]], lenhador: [["oak_log", 16], ["stick", 32]], ferreiro: [["iron_ingot", 4], ["coal", 15]], construtor: [["cobblestone", 40], ["oak_log", 16]], cozinheiro: [["beef", 10], ["wheat", 20]], pescador: [["cod", 12], ["salmon", 10]], curandeiro: [["rotten_flesh", 32], ["gold_ingot", 3]], alfaiate: [["string", 14], ["leather", 6]], mercador: [["leather", 6], ["paper", 24], ["bone", 20]], bibliotecario: [["paper", 24], ["book", 4]], professor: [["paper", 24], ["book", 4]] };
const contar = (p, k) => { let n = 0; const c = inv(p); for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it?.typeId === idDe(k)) n += it.amount; } return n; };
function tirar(p, k, n) { const c = inv(p); for (let i = 0; i < c.size && n > 0; i++) { const it = c.getItem(i); if (it?.typeId !== idDe(k)) continue; if (it.amount > n) { it.amount -= n; c.setItem(i, it); n = 0; } else { n -= it.amount; c.setItem(i); } } return n <= 0; }
const NIVEIS = ["Novato", "Freguês", "Amigo da casa", "Parceiro", "Mestre das trocas"], SOBE = [0, 6, 18, 40, 80];
const livro = (e) => tentar(() => JSON.parse(String(e.getDynamicProperty(N + "livro") ?? "{}")), "livro") ?? {};
/** troca de verdade: conta, tira, entrega. false se faltou alguma coisa */
export function trocarCom(p, e, da, nDa, quer, nQuer, chave) {
  const l = livro(e), dia = world.getDay(); if (l.dia !== dia) { l.dia = dia; l.usos = {}; } l.usos ??= {}; if ((l.usos[chave] ?? 0) >= 12) { dizer(e, "Acabou por hoje. Volte amanhã."); return false; }
  if (contar(p, da) < nDa) { dizer(e, `Faltou: preciso de ${nDa} de ${nome(da)}.`); som(p.dimension, "mob.villager.no", e.location); return false; } if (!tirar(p, da, nDa)) return false; ganha(p, quer, nQuer); l.usos[chave] = (l.usos[chave] ?? 0) + 1; (l.xp ??= {})[p.id] = (l.xp[p.id] ?? 0) + 1; e.setDynamicProperty(N + "livro", JSON.stringify(l)); tentar(() => p.addExperience(3), "xp"); gestoDe(e, "entregar"); som(p.dimension, "random.orb", p.location); fx(p.dimension, "petala", acima(e.location, 1.6)); return true;
}
/** as ofertas dele para essa pessoa: o nível de freguês abre mais, e a fama mexe no preço */
export function ofertas(p, e, fama = 0) {
  const k = oficioDe(e), l = livro(e), xp = l.xp?.[p.id] ?? 0, nivel = SOBE.filter((q) => xp >= q).length, taxa = Math.max(0.6, Math.min(2.2, 1 - fama / 160)), o = [];
  for (const [x, n] of COMPRA[OFICIOS[k][0]] ?? [["emerald", 0]].slice(1)) o.push({ da: x, nDa: n, quer: "emerald", nQuer: 1, chave: "c" + x });
  /** @type {any[][]} */ (DADIVAS()[k]).slice().sort((a, b) => valor(a[0]) - valor(b[0])).slice(0, 3 + nivel * 2).forEach(([x, n]) => { if (x === "emerald") return; const v = valor(x), q = v >= 6 ? Math.min(n, 1) : Math.min(n, Math.max(1, v >= 2 ? Math.ceil(n / 4) : Math.ceil(n / 3))); o.push({ da: "emerald", nDa: Math.min(64, Math.max(1, Math.round(v * taxa))), quer: x, nQuer: q, chave: "v" + x }); });
  o.sort((a, b) => (a.quer === "emerald" ? 0 : a.nDa) - (b.quer === "emerald" ? 0 : b.nDa)); return { lista: o, nivel, xp };
}
export function negocio(p, e, fama = 0) {
  const { lista, nivel, xp } = ofertas(p, e, fama), l = livro(e), usados = l.dia === world.getDay() ? l.usos ?? {} : {}, prox = SOBE[nivel];
  tela(p, `Trocas com ${e.getDynamicProperty(N + "nome")}`, `§d${NIVEIS[nivel - 1]}§r  ${prox ? `faltam ${prox - xp} trocas para o próximo nível` : "nível máximo"}\nVocê tem ${contar(p, "emerald")} esmeraldas.`, lista.map((o) => [`${o.nDa}x ${nome(o.da)} §d>>§r ${o.nQuer}x ${nome(o.quer)}\n${contar(p, o.da) < o.nDa ? "§cfalta material" : `estoque ${12 - (usados[o.chave] ?? 0)}`}`, () => { if (e.isValid) { trocarCom(p, e, o.da, o.nDa, o.quer, o.nQuer, o.chave); system.runTimeout(() => p.isValid && e.isValid && negocio(p, e, fama), 4); } }]));
}
export { contar, tirar, est, aviso, vilaDe };
