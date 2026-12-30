// Acampamento de Sobreviventes: gente que chega sem nada e se vira como jogador. Corta árvore, faz ferramenta, cava,
// levanta casa bloco por bloco, planta, colhe, caça, cozinha, troca, luta, foge e dorme. O que sobra vai para o armazém do dono.
import { world, system, BlockPermutation } from "@minecraft/server";
import { N, est, tentar, cada, depois, repetir, fx, som, soma, dist, acima, chao, bloco, vazio, curar, vida, aviso, sorte, escolha, peito, visual, cabe, DIMENSOES, jogadores, liquido, norm, sub, subida, empurrar, enxerga } from "./nucleo.js";
import { acao } from "./passos.js";
import { terreno } from "./construir.js";
import { poder } from "./registro.js";
import { ID, nascer, vaga, ir, parar, fazer, dizer, gestoDe, segurar, olhar, procurar, papear, ocupado, produzir, ganha, vestirGente, FRASES } from "./vila.js";
const CHAVE = N + "colonias", TETO = 12;
/** @type {any[] | undefined} */
let memoria; let sujo = false;
const colonias = () => (memoria ??= tentar(() => JSON.parse(String(world.getDynamicProperty(CHAVE) ?? "[]")), "colônias") ?? []);
cada(40, () => { if (sujo) { sujo = false; world.setDynamicProperty(CHAVE, JSON.stringify(colonias())); } }, "guardar colônias");
const tem = (c, k) => c.tem[k] ?? 0, mais = (c, k, n) => { c.tem[k] = Math.max(0, Math.min(999, tem(c, k) + n)); sujo = true; };
const gasta = (c, k, n) => { if (tem(c, k) < n) return false; mais(c, k, -n); return true; };
const NIVEL = ["", "wooden", "stone", "iron", "diamond"], ferro = (c, k) => (c.nivel ? `${NIVEL[c.nivel]}_${k}` : "stick");
const empunha = (e, k) => { e.setDynamicProperty(N + "ferra", k); segurar(e, k); };
const TRONCO = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak"].map((k) => `minecraft:${k}_log`), CARNE = ["cow", "pig", "sheep", "chicken", "rabbit"];

// ---------- a casa, bloco por bloco: 7 x 6, telhado de duas águas ----------
/** @type {any[][]} */
const CASA = (() => { const l = [], P = "cherry_planks", T = "stripped_dark_oak_log", E = "dark_oak_stairs", V = new Set(["1,0", "5,0", "0,2", "0,3", "6,2", "6,3", "2,5", "4,5"]);
  for (let z = 0; z < 6; z++) for (let x = 0; x < 7; x++) l.push([x, -1, z, "spruce_planks"]);
  for (let y = 0; y < 3; y++) for (let z = 0; z < 6; z++) for (let x = 0; x < 7; x++) { if (x % 6 && z % 5) continue; if (x === 3 && z === 0 && y < 2) continue; l.push([x, y, z, x % 6 === 0 && z % 5 === 0 ? T : y === 1 && V.has(`${x},${z}`) ? "glass_pane" : P]); }
  l.push([3, 0, 0, "porta"]); for (let k = 0; k < 4; k++) { for (let x = -1; x < 8; x++) l.push([x, 3 + k, k - 1, E, 2], [x, 3 + k, 6 - k, E, 3]); if (k < 3) for (let z = k; z < 6 - k; z++) { l.push([0, 3 + k, z, P], [6, 3 + k, z, P]); if (k === 0 && z % 5 === 0) for (let x = 1; x < 6; x++) l.push([x, 3, z, P]); } }
  l.push([1, 0, 4, "crafting_table"], [2, 0, 4, "furnace"], [1, 0, 1, "chest"], [5, 0, 1, "cama"], [4, 0, 1, "cama"], [3, 2, 4, "lantern_parede"], [2, 0, -1, "lampiao"]); return l; })();
const LARGO = 7, FUNDO = 6;
function colocar(d, o, i) {
  const [x, y, z, k, g] = CASA[i], vira = o.f, Z = vira ? FUNDO - 1 - z : z, b = bloco(d, { x: o.x + x, y: o.y + y, z: o.z + Z }); if (!b) return false; const poe = (q, t, s) => q?.setPermutation(BlockPermutation.resolve(/** @type {any} */ ("minecraft:" + t), s));
  tentar(() => { if (k === "porta") { const c = { "minecraft:cardinal_direction": vira ? "north" : "south" }; poe(b, "cherry_door", c); poe(b.above(), "cherry_door", { ...c, upper_block_bit: true }); } else if (k === "cama") { const n = vira ? 2 : 0; poe(b, "bed", { direction: n, head_piece_bit: false }); poe(vira ? b.north() : b.south(), "bed", { direction: n, head_piece_bit: true }); } else if (k === "lantern_parede") poe(b, "torch", { torch_facing_direction: vira ? "north" : "south" }); else if (k === "lampiao") { poe(b, "cherry_fence", {}); poe(b.above(), "lantern", {}); } else if (g) poe(b, k, { weirdo_direction: vira ? (g === 2 ? 3 : 2) : g }); else b.setType("minecraft:" + k); }, "colocar " + k);
  som(d, /glass/.test(k) ? "dig.glass" : "dig.wood", b.location, 0.9, 0.8); return true;
}
/** acha um terreno livre e quase plano em volta da fogueira */
function terra(d, c, w, z, longe = 0) {
  let bom, nota = 1e9; for (let i = 0; i < 20; i++) { const a = (i / 20) * 6.283 + 0.3, r = 11 + (i % 3) * 5 + longe, x0 = Math.floor(c.x + Math.cos(a) * r - w / 2), z0 = Math.floor(c.z + Math.sin(a) * r - z / 2); if (c.usado.some((u) => x0 < u[0] + u[2] + 3 && x0 + w + 3 > u[0] && z0 < u[1] + u[3] + 3 && z0 + z + 3 > u[1])) continue; if (Math.abs(x0 + w / 2 - c.x) < w / 2 + 4 && Math.abs(z0 + z / 2 - c.z) < z / 2 + 4) continue;
    const h = []; for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5]]) { const q = { x: x0 + Math.round(u * (w - 1)), z: z0 + Math.round(v * (z - 1)) }, y = terreno(d, q.x, q.z, c.y, 12, 16); if (y === undefined || liquido(bloco(d, { ...q, y: y - 1 }))) { h.length = 0; break; } h.push(y); } if (h.length < 5) continue; h.sort((m, n) => m - n); const k = (h[4] - h[0]) * 4 + r * 0.2 + Math.abs(h[2] - c.y); if (k < nota) { nota = k; bom = { x: x0, y: h[2], z: z0 }; } }
  if (bom) { c.usado.push([bom.x, bom.z, w, z]); sujo = true; } return bom;
}
function limpar(d, o, w, z, alto) { const v = (y, t, inc) => { for (let x = -1; x <= w; x++) for (let k = -1; k <= z; k++) { const b = bloco(d, { x: o.x + x, y, z: o.z + k }); if (b && inc(b)) b.setType(t); } }; tentar(() => { for (let y = 0; y < alto; y++) v(o.y + y, "minecraft:air", (b) => !b.isAir); for (let y = 1; y < 5; y++) v(o.y - y, "minecraft:dirt", (b) => vazio(b) || b.isLiquid); }, "limpar terreno"); }

// ---------- cada serviço ----------
const golpear = (e, alvo, vezes, ao, ritmo = 9) => { olhar(e, alvo); e.setProperty(N + "acao", 1); e.setDynamicProperty(N + "ate", system.currentTick + vezes * ritmo + 4); repetir(e, vezes, ritmo, (i) => { if (!e.isValid) return false; ao(i); }, () => e.isValid && e.setProperty(N + "acao", 0)); };
const S = {
  madeira(e, c, d) {
    const b = procurar(e, 26, 5, 7, TRONCO); if (!b) { c.semArvore = (c.semArvore ?? 0) + 1; if (c.semArvore > 3) { mais(c, "madeira", 6); c.semArvore = 0; } return passear(e, c, 22); } c.semArvore = 0;
    let q = b; for (let i = 0; i < 12; i++) { const n = q.below(); if (!n || !TRONCO.includes(n.typeId)) break; q = n; } const pe = q.location; empunha(e, ferro(c, "axe"));
    ir(e, { x: pe.x + 0.5, y: pe.y, z: pe.z + 0.5 }, () => { const l = [], vistos = new Set(), fila = [pe], tipo = bloco(d, pe)?.typeId; if (!TRONCO.includes(tipo)) return; while (fila.length && l.length < 34) { const v = fila.shift(), k = `${v.x},${v.y},${v.z}`; if (vistos.has(k)) continue; vistos.add(k); if (bloco(d, v)?.typeId !== tipo) continue; l.push(v); for (let x = -1; x < 2; x++) for (let z = -1; z < 2; z++) for (const y of [0, 1]) fila.push(soma(v, { x, y, z })); } l.sort((m, n) => m.y - n.y);
      const passos = Math.min(9, 3 + Math.ceil(l.length / 4)), cada_ = Math.ceil(l.length / (passos - 2)); golpear(e, acima(pe, 0.8), passos, (i) => { som(d, "dig.wood", pe, 0.8, 0.9); if (i < 2) return; for (const v of l.splice(0, cada_)) { const w = bloco(d, v); if (w?.typeId === tipo) { w.setType("minecraft:air"); mais(c, "madeira", 1); } } if (!l.length) { const chao_ = bloco(d, { ...pe, y: pe.y - 1 }), vazio_ = bloco(d, pe); if (chao_ && /dirt|grass/.test(chao_.typeId) && vazio_?.isAir) tentar(() => vazio_.setType(tipo === "minecraft:mangrove_log" ? "minecraft:oak_sapling" : tipo.replace("_log", "_sapling")), "replantar"); if (Math.random() < 0.4) mais(c, "maca", 2); } }); }, 2.3);
  },
  pedra(e, c, d) {
    c.mina ??= abrirMina(c, d); const m = c.mina; if (!m) return passear(e, c); const n = m.n, pe = { x: m.x + m.dx * n + 0.5, y: m.y - n, z: m.z + 0.5 }; empunha(e, ferro(c, "pickaxe"));
    ir(e, n ? { ...pe, x: pe.x - m.dx, y: pe.y + 1 } : { ...pe, x: pe.x - m.dx * 1.5 }, () => { if (!c.mina || c.mina.n !== n) return; c.mina.n++; sujo = true; golpear(e, acima(pe, 0.5), 7, (i) => { som(d, "dig.stone", pe, 0.9, 0.8); if (i < 2 || i > 5) return; const b = bloco(d, { ...pe, y: pe.y + 5 - i }); if (!b) return; if (b.isLiquid) { b.setType("minecraft:cobblestone"); c.mina = undefined; return; } const k = b.typeId; if (/bedrock|barrier/.test(k)) { c.mina = undefined; return; } if (!vazio(b)) { b.setType("minecraft:air"); if (/stone|deepslate|andesite|diorite|granite|tuff/.test(k)) mais(c, "pedra", 3); }
      if (i === 5) { for (const z of [-1, 1]) for (const y of [0, 1]) { const o = bloco(d, { ...pe, y: pe.y + y, z: pe.z + z }), t = o?.typeId ?? ""; if (o?.isLiquid) o.setType("minecraft:cobblestone"); if (/_ore$|minerio/.test(t)) { o.setType("minecraft:stone"); mais(c, /iron/.test(t) ? "ferro" : /coal/.test(t) ? "carvao" : /diamond/.test(t) ? "diamante" : "joia", 3); dizer(e, "Achei minério!"); } } if (n > 5 && Math.random() < 0.45) mais(c, "ferro", 1); if (Math.random() < 0.4) mais(c, "carvao", 1); if (n % 5 === 2) tentar(() => bloco(d, { ...pe, y: pe.y + 1 })?.setPermutation(BlockPermutation.resolve("minecraft:torch", { torch_facing_direction: "top" })), "tocha"); if (n > 26 && c.mina) c.mina = undefined; } }); }, 1.8);
  },
  obra(e, c, d) {
    if (!c.obra) { const o = terra(d, c, LARGO, FUNDO); if (!o) { c.semTerra = true; return; } c.obra = { ...o, i: -1, f: o.z + 3 < c.z }; sujo = true; } const o = c.obra, i0 = Math.max(0, o.i), [bx, by, bz] = CASA[Math.min(i0, CASA.length - 1)], alvo = { x: o.x + bx + 0.5, y: o.y + by, z: o.z + (o.f ? FUNDO - 1 - bz : bz) + 0.5 };
    empunha(e, o.i < 0 ? ferro(c, "shovel") : /stairs/.test(CASA[i0][3]) ? "dark_oak_stairs" : "cherry_planks"); const lado = { x: o.x + LARGO / 2 + sorte(-3, 3), y: o.y, z: o.f ? o.z + FUNDO + 1.6 : o.z - 1.6 };
    ir(e, lado, () => { if (c.obra !== o) return; if (o.i < 0) { olhar(e, alvo); return void golpear(e, alvo, 5, (i) => { som(d, "dig.grass", lado, 0.8, 0.9); if (i === 4 && o.i < 0) { limpar(d, o, LARGO, FUNDO, 8); o.i = 0; sujo = true; } }); }
      golpear(e, alvo, 10, () => { if (c.obra !== o || o.i >= CASA.length) return; if (o.i % 3 === 0 && !gasta(c, "madeira", 1)) { if (!o.falta) { o.falta = true; dizer(e, "Acabou a madeira. Alguém corta mais?"); } return; } o.falta = false; colocar(d, o, o.i++); sujo = true; if (o.i >= CASA.length) pronta(e, c, d, o); }, 6); }, 2.6);
  },
  roca(e, c, d) {
    if (!c.roca) { const o = terra(d, c, 7, 7); if (!o) return passear(e, c); c.roca = { ...o, i: -1 }; sujo = true; } const o = c.roca, cel = (i) => ({ x: o.x + (i % 7), y: o.y - 1, z: o.z + Math.floor(i / 7) }); empunha(e, ferro(c, "hoe"));
    if (o.i < 49) { const v = cel(Math.max(0, o.i)); return ir(e, { x: v.x + 0.5, y: o.y, z: v.z + 0.5 }, () => { if (o.i < 0) { return void golpear(e, v, 4, (i) => { som(d, "dig.grass", v); if (i === 3 && o.i < 0) { limpar(d, o, 7, 7, 3); o.i = 0; sujo = true; } }); } e.setProperty(N + "acao", 5); e.setDynamicProperty(N + "ate", system.currentTick + 48); repetir(e, 7, 6, () => { if (o.i >= 49) return; const i = o.i++, q = cel(i), b = bloco(d, q); sujo = true; if (!b) return; if (i === 24) b.setType("minecraft:water"); else { b.setType("minecraft:farmland"); bloco(d, acima(q, 1))?.setType(i % 7 === 3 ? "minecraft:carrots" : "minecraft:wheat"); } som(d, "dig.grass", q, 1.1, 0.8); }, () => { if (e.isValid) e.setProperty(N + "acao", 0); if (o.i >= 49) dizer(e, "A roça está plantada!"); }); }, 2.6); }
    const l = []; for (let i = 0; i < 49; i++) { const b = bloco(d, acima(cel(i), 1)); if (b && /wheat|carrots/.test(b.typeId)) l.push(b); } const m = l.filter((b) => Number(b.permutation.getState("growth")) >= 7);
    if (m.length) { const b = escolha(m); return ir(e, b.center(), () => fazer(e, 5, 34, () => { for (const q of m) { if (dist(q.location, b.location) > 2.3 || !/wheat|carrots/.test(q.typeId)) continue; mais(c, q.typeId.endsWith("wheat") ? "trigo" : "cenoura", 2); q.setPermutation(q.permutation.withState("growth", 0)); } som(d, "dig.grass", b.location); }), 1.8); }
    const s = l.length ? escolha(l) : undefined; ir(e, s ? s.center() : { x: o.x + 3, y: o.y, z: o.z - 1 }, () => fazer(e, 5, 44, () => { for (const q of l) if (s && dist(q.location, s.location) < 2.6 && /wheat|carrots/.test(q.typeId)) q.setPermutation(q.permutation.withState("growth", Math.min(7, Number(q.permutation.getState("growth")) + 1))); }), 1.8);
  },
  caca(e, c, d) {
    const x = d.getEntities({ location: e.location, maxDistance: 26 }).filter((q) => CARNE.includes(q.typeId.replace("minecraft:", "")) && !q.nameTag && !q.hasTag("njsakura_amigo") && !q.getComponent("minecraft:is_baby")).sort((a, b) => dist(a.location, e.location) - dist(b.location, e.location))[0]; if (!x) return passear(e, c, 16); empunha(e, ferro(c, "sword"));
    ir(e, x.location, () => { if (!x.isValid) return; if (dist(x.location, e.location) > 3.6) return; golpear(e, x.location, 3, () => { if (!x.isValid) return; olhar(e, x.location); if (dist(x.location, e.location) < 4) { const v = { ...x.location }; x.applyDamage(6, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: e }); depois(1, () => { if (!x.isValid || (vida(x)?.currentValue ?? 1) <= 0) { mais(c, "carne", 2); if (/sheep/.test(x.isValid ? x.typeId : "")) mais(c, "la", 1); fx(d, "petalas", acima(v, 0.5)); } }); } }, 11); }, 2.6, true);
  },
  oficina(e, c) {
    const alvo = c.casas[0] ? centro(c.casas[0], 1, 3) : { x: c.x + 2.5, y: c.y, z: c.z + 0.5 };
    ir(e, alvo, () => fazer(e, 6, 60, () => { const d = e.dimension; som(d, "random.anvil_use", e.location, 1.4, 0.4); if (c.nivel === 0 && gasta(c, "madeira", 8)) return subiu(e, c, 1, "Ferramentas de madeira prontas!"); if (c.nivel === 1 && tem(c, "madeira") >= 4 && gasta(c, "pedra", 14)) { mais(c, "madeira", -4); return subiu(e, c, 2, "Agora sim, ferramenta de pedra!"); } if (c.nivel === 2 && gasta(c, "ferro", 10)) return subiu(e, c, 3, "Ferro forjado! Ninguém segura a gente."); if (c.nivel === 3 && gasta(c, "diamante", 6)) return subiu(e, c, 4, "Diamante! Olha esse brilho.");
      while (tem(c, "trigo") >= 3) { mais(c, "trigo", -3); mais(c, "pao", 1); } while (tem(c, "carne") >= 1) { mais(c, "carne", -1); mais(c, "assado", 1); } fx(d, "nevoa", acima(e.location, 1.5)); }), 2.2);
  },
};
const centro = (o, x, z) => ({ x: o.x + x + 0.5, y: o.y, z: o.z + (o.f ? FUNDO - 1 - z : z) + 0.5 });
function subiu(e, c, n, t) { c.nivel = n; sujo = true; dizer(e, t); gestoDe(e, "aparar"); fx(e.dimension, "estouro", peito(e)); for (const o of gente(c)) { o.setProperty(N + "acao", 7); depois(40, () => o.isValid && o.setProperty(N + "acao", 0)); empunha(o, ferro(c, "sword")); } const p = dono(c); if (p) aviso(p, `§d${t}`); }
function pronta(e, c, d, o) {
  c.casas.push({ x: o.x, y: o.y, z: o.z, f: o.f }); c.obra = undefined; sujo = true; dizer(e, "Terminamos a casa!"); som(d, "random.levelup", o, 1.2, 0.8); for (const q of gente(c)) if (dist(q.location, e.location) < 30) { q.setProperty(N + "acao", 7); depois(50, () => q.isValid && q.setProperty(N + "acao", 0)); }
  const p = dono(c); if (p) aviso(p, `§dO acampamento terminou a casa ${c.casas.length}`); if (gente(c).length < TETO) depois(80, () => { const v = vaga(d, { x: c.x + 3, y: c.y, z: c.z + 3 }), n = nascer(d, v, "sobrevivente", c.dono, -1, v); alistar(n, c); dizer(n, "Vi a fumaça. Tem lugar para mais um?"); });
}
function abrirMina(c, d) { const lado = Math.random() < 0.5 ? 1 : -1; for (let i = 0; i < 8; i++) { const x = Math.floor(c.x + lado * (16 + i * 3)), z = Math.floor(c.z + sorte(-14, 14)), y = terreno(d, x, z, c.y, 12, 16); if (y === undefined || liquido(bloco(d, { x, y: y - 1, z })) || c.usado.some((u) => (lado > 0 ? u[0] + u[2] > x - 3 : u[0] < x + 3) && Math.abs(u[1] + u[3] / 2 - z) < u[3] / 2 + 3)) continue; sujo = true; return { x, y: y - 1, z, dx: lado, n: 0 }; } return undefined; }
const passear = (e, c, r = 9) => { const a = sorte(0, 6.28), k = sorte(4, r); ir(e, { x: c.x + Math.cos(a) * k, y: c.y, z: c.z + Math.sin(a) * k }, () => e.isValid && fazer(e, escolha([0, 0, 3, 7, 13]), 60)); };

// ---------- a cabeça de cada um ----------
const dono = (c) => jogadores().find((p) => p.id === c.dono);
function alistar(e, c) { e.setDynamicProperty(N + "colonia", c.i); e.setDynamicProperty(N + "fome", 20); e.setDynamicProperty(N + "coragem", Math.random()); empunha(e, ferro(c, "sword")); tentar(() => e.triggerEvent(N + "trabalhar"), "alistar"); }
/** @type {Map<number, any[]>} */
const turma = new Map(); const gente = (c) => (turma.get(c.i) ?? []).filter((e) => e.isValid);
/** o que mais falta agora: cada um pega um serviço diferente */
function servico(e, c) {
  const l = gente(c), faz = (k) => l.filter((o) => o.id !== e.id && o.getDynamicProperty(N + "faz") === k).length, q = [], quer = (k, peso, max) => { if (faz(k) < max) q.push([k, peso + Math.random() * 1.5]); }, m = tem(c, "madeira"), comida = tem(c, "pao") + tem(c, "assado") + tem(c, "maca");
  if (m < 30) quer("madeira", m < 8 ? 9 : 6, m < 8 ? 3 : 2); if (c.nivel >= 1) quer("pedra", c.nivel === 1 ? 7 : 3.5, 2); if ((c.nivel === 0 && m >= 8) || (c.nivel === 1 && tem(c, "pedra") >= 14 && m >= 4) || (c.nivel === 2 && tem(c, "ferro") >= 10) || (c.nivel === 3 && tem(c, "diamante") >= 6) || tem(c, "trigo") >= 6 || tem(c, "carne") >= 1) quer("oficina", 9.5, 1);
  if (c.nivel >= 1 && c.casas.length < 6 && !c.semTerra && (m >= 6 || c.obra?.i < 0)) quer("obra", 8, 3); if (c.nivel >= 1) quer("roca", !c.roca || c.roca.i < 49 ? 7.5 : 4.5, 2); if (comida < l.length * 2) quer("caca", comida < 3 ? 8 : 5, 2); quer("madeira", 2, 2); q.sort((a, b) => b[1] - a[1]); return q[0]?.[0] ?? "madeira";
}
function lutar(e, c, mau) {
  const t = system.currentTick; if (Number(e.getDynamicProperty(N + "luta") ?? 0) > t) return; e.setDynamicProperty(N + "luta", t + 16); const h = dist(mau.location, e.location), v = vida(e), fraco = v && v.currentValue < v.effectiveMax * 0.35, foge = fraco || (!c.nivel && Number(e.getDynamicProperty(N + "coragem") ?? 1) < 0.6) || (/creeper/.test(mau.typeId) && h < 4.5); parar(e.id); empunha(e, ferro(c, "sword"));
  if (foge) { if (Math.random() < 0.3) dizer(e, escolha(["Corre!", "Me ajuda aqui!", "Recua!"])); const f = norm({ ...sub(e.location, mau.location), y: 0 }); return ir(e, h > 9 ? c : soma(e.location, f, 8), () => {}, 2, true); }
  if (h > 2.9) return ir(e, mau.location, () => {}, 2.4, true); olhar(e, mau.location); gestoDe(e, escolha(["corte1", "corte2", "corte3"])); som(e.dimension, "item.trident.throw", e.location, 1.7, 0.4); depois(4, () => { if (mau.isValid && e.isValid) { mau.applyDamage(4 + c.nivel * 3, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: e }); if (mau.isValid) empurrar(mau, norm({ ...sub(mau.location, e.location), y: 0 }), 0.5, 0.2); } });
}
/** @type {Map<string, any>} */
const lugarDe = new Map();
function pensar(e, c) {
  const d = e.dimension, t = system.currentTick, rei = dono(c), hora = world.getTimeOfDay(), noite = hora > 13000 && hora < 23000, l = gente(c), v = vida(e); if (Number(e.getDynamicProperty(N + "atras") ?? 0) > t) return;
  // travou num canto (buraco, caverna, água funda)? volta para a fogueira em pétalas
  const w = lugarDe.get(e.id); if (!w || dist(w.v, e.location) > 1.2 || noite || e.getDynamicProperty(N + "ordem")) lugarDe.set(e.id, { v: { ...e.location }, t }); else if (t - w.t > 700) { lugarDe.delete(e.id); parar(e.id); e.setProperty(N + "acao", 0); fx(d, "estouro", peito(e)); e.teleport(cabe(d, soma(c, { x: sorte(-3, 3), y: 0, z: sorte(-3, 3) }))); fx(d, "junta", peito(e)); return; }
  const mau = d.getEntities({ location: e.location, maxDistance: 11, families: ["monster"] }).filter((x) => !x.hasTag("njsakura_amigo") && !x.typeId.startsWith(N) && enxerga(e, x)).sort((a, b) => dist(a.location, e.location) - dist(b.location, e.location))[0]; if (mau) return lutar(e, c, mau);
  const ordem = e.getDynamicProperty(N + "ordem"); if (ordem === "segue" || ordem === "guarda") return; if (ocupado(e)) return; if (ordem === "fica") return; if (dist(e.location, c) > 70) return ir(e, c, () => {}, 4);
  // fome de verdade: trabalha, gasta, senta e come
  const fome = Number(e.getDynamicProperty(N + "fome") ?? 20) - (noite ? 0.1 : 0.35); e.setDynamicProperty(N + "fome", Math.max(0, fome)); if (fome < 9 || (v && v.currentValue < v.effectiveMax * 0.6)) { const k = ["assado", "pao", "cenoura", "maca"].find((x) => tem(c, x) > 0); if (k) { mais(c, k, -1); segurar(e, { assado: "cooked_beef", pao: "bread", cenoura: "carrot", maca: "apple" }[k]); return fazer(e, 4, 46, () => { e.setDynamicProperty(N + "fome", 20); curar(e, 12); som(d, "random.burp", e.location, 1, 0.5); segurar(e, String(e.getDynamicProperty(N + "ferra") ?? "air")); }); } if (fome <= 0 && Math.random() < 0.1) dizer(e, "Que fome..."); }
  if (rei && rei.dimension.id === d.id && dist(rei.location, e.location) < 7 && Number(e.getDynamicProperty(N + "oi") ?? 0) < t) { e.setDynamicProperty(N + "oi", t + 1800); olhar(e, rei.location); return presente(e, c, rei); }
  if (noite) { const i = l.findIndex((o) => o.id === e.id); if (i % 4 === 0 && c.nivel) { empunha(e, ferro(c, "sword")); return ir(e, soma(c, { x: Math.cos(t / 90 + i) * 9, y: 0, z: Math.sin(t / 90 + i) * 9 }), () => fazer(e, 10, 60), 2); } const o = c.casas.length ? c.casas[i % c.casas.length] : undefined, q = o ? centro(o, 2 + (i % 3), 2 + (i % 2)) : soma(c, { x: Math.cos(i) * 2.6, y: 0, z: Math.sin(i) * 2.6 }); if (dist(q, e.location) > 1.9) return ir(e, q, () => {}, 1.4); segurar(e); return fazer(e, o ? 8 : i % 2 ? 8 : 3, 260, () => segurar(e, String(e.getDynamicProperty(N + "ferra") ?? "air"))); }
  if (hora > 11200 && dist(e.location, c) > 12 && Math.random() < 0.5) return ir(e, soma(c, { x: sorte(-4, 4), y: 0, z: sorte(-4, 4) }), () => fazer(e, 3, 120), 2); if (Math.random() < 0.13 && papear(e, l)) return;
  const k = servico(e, c); e.setDynamicProperty(N + "faz", k); S[k](e, c, d); if (Math.random() < 0.12) dizer(e, escolha(FALA[k] ?? FRASES));
}
const FALA = { madeira: ["Vou buscar lenha.", "Essa árvore é das boas."], pedra: ["Vou descer na mina.", "Cuidado com o buraco!"], obra: ["Passa a madeira aí!", "Vai ficar bonita, confia."], roca: ["Se chover, colhe dobrado.", "Trigo não cresce no grito."], caca: ["Hoje tem churrasco.", "Quieto... lá está."], oficina: ["Deixa comigo na bancada.", "Fogo aceso!"] };
/** entrega na mão do dono o que eles mais têm */
function presente(e, c, p) {
  const T = { madeira: ["oak_log", "lenha"], pedra: ["cobblestone", "pedra"], ferro: ["iron_ingot", "ferro"], pao: ["bread", "pão"], assado: ["cooked_beef", "carne assada"], cenoura: ["carrot", "cenoura"], maca: ["apple", "maçã"], carvao: ["coal", "carvão"], diamante: ["diamond", "diamante"], joia: [N + "cristal_sakura", "cristal"] }, l = Object.keys(T).filter((k) => tem(c, k) >= 6).sort((a, b) => tem(c, b) - tem(c, a)); if (!l.length) { fazer(e, 12, 44); return dizer(e, escolha(["Mestre! A gente está se virando.", "Bem-vindo ao acampamento!"])); }
  const k = l[0], n = Math.min(16, Math.floor(tem(c, k) / 3)), [id, nome] = T[k]; mais(c, k, -n); segurar(e, id); gestoDe(e, "entregar"); e.setDynamicProperty(N + "ate", system.currentTick + 40); dizer(e, `Separei ${n} de ${nome} para você!`); depois(14, () => { if (p.isValid) { ganha(p, id, n); som(p.dimension, "random.pop", p.location, 1.3, 0.7); } }); depois(36, () => e.isValid && segurar(e, String(e.getDynamicProperty(N + "ferra") ?? "air")));
}
// o que passa do necessário vai para o armazém do dono
cada(400, () => { for (const c of colonias()) for (const [k, id, max] of /** @type {any[][]} */ ([["madeira", "oak_log", 90], ["pedra", "cobblestone", 90], ["pao", "bread", 24], ["assado", "cooked_beef", 24], ["carvao", "coal", 30], ["ferro", "iron_ingot", 30], ["trigo", "wheat", 40], ["cenoura", "carrot", 24], ["joia", N + "cristal_sakura", 6]])) if (tem(c, k) > max) { produzir(c.dono, id, tem(c, k) - max); mais(c, k, max - tem(c, k)); } }, "sobras");
let vez = 0;
cada(8, () => {
  if (!colonias().length) return; const todos = []; turma.clear(); for (const d of DIMENSOES) try { for (const e of world.getDimension(d).getEntities({ type: ID })) { const i = e.getDynamicProperty(N + "colonia"); if (i === undefined) continue; const c = colonias().find((x) => x.i === i); if (!c) continue; (turma.get(c.i) ?? turma.set(c.i, []).get(c.i)).push(e); todos.push([e, c]); } } catch (x) { /* dimensão fechada */ }
  for (let i = 0; i < Math.min(4, todos.length); i++) { const [e, c] = todos[vez++ % todos.length]; tentar(() => pensar(e, c), "sobrevivente"); }
}, "sobreviventes");
export function acampar(p) {
  const d = p.dimension; if (d.id.startsWith(N)) return aviso(p, "§dO acampamento precisa do mundo de fora"); const b = chao(p.location), y = terreno(d, b.x, b.z, b.y, 4, 12) ?? b.y; if (colonias().some((c) => c.d === d.id && Math.hypot(c.x - b.x, c.z - b.z) < 60)) return aviso(p, "§dJá tem um acampamento aqui perto");
  const c = { i: colonias().reduce((m, x) => Math.max(m, x.i + 1), 0), dono: p.id, d: d.id, x: b.x + 0.5, y, z: b.z + 0.5, nivel: 0, tem: { maca: 6 }, casas: [], usado: [[b.x - 3, b.z - 3, 7, 7]] }; colonias().push(c); sujo = true; acao(p, "selo"); subida(d, c, 5, { qtd: 70, tempo: 2, alto: 5 }); visual(d, "selo", acima(c, 0.06), 60, { escala: 5 }); som(d, "beacon.activate", c, 1, 1.4);
  tentar(() => { bloco(d, { x: b.x, y, z: b.z })?.setType("minecraft:campfire"); bloco(d, { x: b.x + 2, y, z: b.z })?.setType("minecraft:crafting_table"); bloco(d, { x: b.x - 2, y, z: b.z + 1 })?.setType("minecraft:chest"); }, "fogueira");
  for (let i = 0; i < 6; i++) depois(20 + i * 8, () => { const a = (i / 6) * 6.283, v = cabe(d, { x: c.x + Math.cos(a) * 3.4, y, z: c.z + Math.sin(a) * 3.4 }), e = nascer(d, v, "sobrevivente", c.dono, -1, v); e.setProperty(N + "mulher", i % 2 === 0); e.setDynamicProperty(N + "pele", undefined); vestirGente(e); alistar(e, c); olhar(e, c); if (i === 0) dizer(e, "A gente começa do zero, mas começa."); });
  aviso(p, "§dSeis sobreviventes chegaram§7: agora eles se viram sozinhos");
}
export function relatorio(p) { const l = colonias().filter((c) => c.dono === p.id); if (!l.length) return aviso(p, "§7Você ainda não tem acampamento"); const c = l.sort((a, b) => Math.hypot(a.x - p.location.x, a.z - p.location.z) - Math.hypot(b.x - p.location.x, b.z - p.location.z))[0]; aviso(p, `§d${gente(c).length} pessoas, ${c.casas.length} casas §7| lenha ${tem(c, "madeira")}, pedra ${tem(c, "pedra")}, ferro ${tem(c, "ferro")}, pão ${tem(c, "pao")}, carne ${tem(c, "assado")}`); }
poder("Vila", "colonia", "Acampamento de Sobreviventes", "Seis pessoas começam do zero: cortam, mineram, constroem casa, plantam, caçam e lutam", "m_servos", acampar, 60);
poder("Vila", "colonia_rel", "Como está o acampamento", "Gente, casas e estoque", "cristal_sakura", relatorio, 6);
export { est, colonias, CASA };
