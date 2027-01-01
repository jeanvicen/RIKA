// As folhas viram casa, castelo, ponte, muralha: sobem em camadas e dá para desfazer.
import { world, system, StructureRotation, StructureAnimationMode, StructureSaveMode, BlockVolume } from "@minecraft/server";
import { N, JARDIM, ESPACO, est, tentar, registrar, fx, som, soma, acima, chao, frente, bloco, vazio, achaChao, aviso, mao, visual, depois, pontoMira, repetir, cfg, setCfg, tremer } from "./nucleo.js";
import { OBRAS } from "./dados.js";
import { acao } from "./passos.js";
import { poder } from "./registro.js";
/** para que lado virar: a porta fica de frente para quem constrói. 0 norte, 1 leste, 2 sul, 3 oeste */
export const lado = (p) => { const f = frente(p); return Math.abs(f.x) > Math.abs(f.z) ? (f.x > 0 ? 1 : 3) : f.z > 0 ? 2 : 0; };
const GIRO = [StructureRotation.None, StructureRotation.Rotate90, StructureRotation.Rotate180, StructureRotation.Rotate270], FRENTE = [[0, -1], [1, 0], [0, 1], [-1, 0]];
let conta = 0;
/** carrega a área, roda f e solta. chama f mesmo se a área já estiver perto */
export function comArea(dim, a, b, f, segura = 60) {
  const id = `njs_${system.currentTick}_${conta++}`, g = world.tickingAreaManager, op = { dimension: dim, from: a, to: b }; let foi = false; const vai = () => { if (foi) return; foi = true; tentar(f, "área"); system.runTimeout(() => tentar(() => g.hasTickingArea(id) && g.removeTickingArea(id), "soltar área"), segura); };
  if (!tentar(() => g.hasCapacity(op), "capacidade")) return vai(); system.runTimeout(vai, 120); g.createTickingArea(id, op).then(vai).catch((e) => { registrar("carregar área", e); vai(); });
}
/** guarda como estava, para poder desfazer (até 12 vezes) */
function lembrar(p, dim, a, t) { if (p.semTela) return; const id = `njsakura:antes_${p.id.replace(/\W/g, "")}_${conta++}`; if (!tentar(() => { world.structureManager.createFromWorld(id, dim, a, { x: a.x + t[0] - 1, y: a.y + t[1] - 1, z: a.z + t[2] - 1 }, { includeEntities: false, saveMode: StructureSaveMode.Memory }); return true; }, "guardar o antes")) return; const l = (est(p).desfaz ??= []); l.push({ id, dim, a, t }); while (l.length > 12) tentar(() => world.structureManager.delete(l.shift().id), "esquecer"); }
export function desfazer(p) { const x = est(p).desfaz?.pop(); if (!x) return aviso(p, "§7Nada para desfazer"); comArea(x.dim, x.a, { x: x.a.x + x.t[0], y: x.a.y, z: x.a.z + x.t[2] }, () => { world.structureManager.place(x.id, x.dim, x.a); world.structureManager.delete(x.id); fx(x.dim, "explosao", soma(x.a, { x: x.t[0] / 2, y: 2, z: x.t[2] / 2 })); som(x.dim, "break.cherry_leaves", x.a, 0.6, 2); }); aviso(p, "§dAs folhas foram embora"); }
/** o chão de verdade, sem contar copa de árvore nem telhado de folha */
const COPA = /leaves|_log$|_wood$|bamboo|mushroom|vine|petalas/;
export function terreno(d, x, z, y, sobe = 22, desce = 40) { for (let k = Math.min(d.heightRange.max - 1, Math.floor(y) + sobe); k > y - desce; k--) { const b = bloco(d, { x, y: k, z }); if (b && ((!vazio(b) && !COPA.test(b.typeId)) || b.isLiquid)) return k + 1; } return undefined; }
/** o jogo só troca 32768 blocos por vez: vai em fatias */
function encher(d, a, b, tipo, op) { const alt = Math.max(1, Math.floor(32000 / ((b.x - a.x + 1) * (b.z - a.z + 1)))); for (let y = a.y; y <= b.y; y += alt) d.fillBlocks(new BlockVolume({ ...a, y }, { ...b, y: Math.min(b.y, y + alt - 1) }), tipo, op); }
const ARVORES = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak"].flatMap((k) => [`minecraft:${k}_log`, `minecraft:${k}_leaves`]).concat("minecraft:azalea_leaves", "minecraft:azalea_leaves_flowered", "minecraft:vine", "minecraft:snow_layer");
const FIRME = new Set(["casa", "sobrado", "dojo", "ferraria", "mercado", "fazenda", "poco", "templo", "pagode", "castelo", "arena", "muralha", "torre", "jardim", "escola", "biblioteca", "casa_cha", "banho", "taverna", "sede", "oni_casa", "oni_forja", "oni_armazem", "oni_templo", "oni_torre", "oni_portao"]);
/** ergue uma obra. op: {onde, r, aoFim({a,tam,c,r,y}), calado, plano: abre espaço no terreno} */
export function erguer(p, k, op = {}) {
  const o = OBRAS[k]; if (!o) return; const d = p.dimension, r = op.r ?? lado(p), [w, h, z] = o.tam, gw = r % 2 ? z : w, gz = r % 2 ? w : z, [fx_, fz] = FRENTE[r]; let c;
  if (op.onde) c = chao(op.onde); else { const m = (r % 2 ? gw : gz) / 2 + 3; c = chao({ x: p.location.x + fx_ * m, y: p.location.y, z: p.location.z + fz * m }); }
  const a = { x: c.x - Math.floor(gw / 2), y: c.y, z: c.z - Math.floor(gz / 2) }, s = Math.min(9, 2 + h / 9), py = p.location.y; if (!op.calado) aviso(p, `§d${o.nome}§7: as folhas estão trabalhando`);
  comArea(d, a, { x: a.x + gw, y: a.y, z: a.z + gz }, () => {
    if (!p.isValid) return; if (op.falhou && !bloco(d, { x: c.x, y: Math.floor(py), z: c.z })) return op.falhou(); let y = Math.floor(py), baixo;
    if (op.plano) { const l = [[0.5, 0.5], [0.15, 0.15], [0.85, 0.15], [0.15, 0.85], [0.85, 0.85]].map(([u, v]) => terreno(d, Math.floor(a.x + u * gw), Math.floor(a.z + v * gz), c.y, 60)).filter((q) => q !== undefined).sort((m, n) => m - n); y = l.length ? l[Math.floor(l.length / 2)] : c.y; if (op.nivel !== undefined) y = Math.max(op.nivel - 6, Math.min(op.nivel + 7, y)); baixo = l[0] ?? y; } else y = achaChao(d, { x: c.x, y: py, z: c.z }, 4, 8) ?? Math.floor(py);
    if (y - 1 + h > d.heightRange.max) return aviso(p, "§cNão cabe: alto demais"); a.y = y - 1; const meio = { x: c.x + 0.5, y: y + 0.1, z: c.z + 0.5 }, fundo = FIRME.has(k) && !naoCava(d) ? Math.max(5, Math.min(18, y - (baixo ?? y) + 3)) : 0;
    lembrar(p, d, { x: a.x, y: a.y - fundo, z: a.z }, [gw, h + fundo, gz]);
    if (op.plano) tentar(() => { encher(d, { x: a.x, y, z: a.z }, { x: a.x + gw - 1, y: y + Math.min(h, 24) - 2, z: a.z + gz - 1 }, "minecraft:air", { ignoreChunkBoundErrors: true }); encher(d, { x: a.x - 3, y: y + 1, z: a.z - 3 }, { x: a.x + gw + 2, y: Math.min(d.heightRange.max - 1, y + Math.max(h, 34)), z: a.z + gz + 2 }, "minecraft:air", { ignoreChunkBoundErrors: true, blockFilter: { includeTypes: ARVORES } }); }, "abrir espaço");
    if (fundo) tentar(() => encher(d, { x: a.x, y: a.y - fundo, z: a.z }, { x: a.x + gw - 1, y: a.y - 1, z: a.z + gz - 1 }, "minecraft:dirt", { ignoreChunkBoundErrors: true, blockFilter: { includeTypes: ["minecraft:air", "minecraft:water", "minecraft:short_grass", "minecraft:tall_grass"] } }), "alicerce");
    visual(d, "selo", meio, s * 20 + 30, { escala: Math.min(14, gw / 2.4) }); if (w > 30 && !op.calado) visual(d, "tornado", meio, s * 20, { escala: Math.min(6, w / 12) });
    for (const [n, px, pz] of o.partes) world.structureManager.place(N + n, d, { x: a.x + px, y: a.y, z: a.z + pz }, { rotation: GIRO[r], animationMode: StructureAnimationMode.Layers, animationSeconds: s });
    // subindo em camadas, a lanterna pendurada nasce antes do teto e cai: no fim a obra é posta de novo, inteira, e elas acendem
    if (o.pend) depois(s * 20 + 6, () => tentar(() => { for (const [n, px, pz] of o.partes) world.structureManager.place(N + n, d, { x: a.x + px, y: a.y, z: a.z + pz }, { rotation: GIRO[r], includeEntities: false }); for (const e of d.getEntities({ type: "minecraft:item", location: a, volume: { x: gw, y: h, z: gz } })) if (e.getComponent("minecraft:item")?.itemStack.typeId === "minecraft:lantern") e.remove(); }, "acender lanternas"));
    if (op.aoFim) depois(s * 20 + 10, () => op.aoFim({ a, tam: [gw, h, gz], c, r, y }));
    repetir(p, Math.ceil(s * 5), 4, (i) => { const yy = a.y + (i / (s * 5)) * h; for (let q = 0; q < 5; q++) { const e = Math.floor(Math.random() * 4), u = Math.random(); fx(d, q ? "petalas" : "redemoinho", { x: a.x + (e < 2 ? u * gw : e === 2 ? 0 : gw), y: yy, z: a.z + (e < 2 ? (e ? gz : 0) : u * gz) }); } if (i % 5 === 0) som(d, "place.cherry_wood", { x: c.x, y: yy, z: c.z }, 0.8 + Math.random() * 0.5, 2); }, () => !op.calado && p.isValid && aviso(p, `§d✿ ${o.nome} pronto ✿`));
  }, s * 20 + 80);
}
const naoCava = (d) => d.id === JARDIM || d.id === ESPACO;
for (const [k, o] of Object.entries(OBRAS)) poder("Construir", "obra_" + k, o.nome, `${o.tam[0]} x ${o.tam[2]} de base, ${o.tam[1]} de altura`, "m_flor_gigante", (p) => { acao(p, "conjurar"); erguer(p, k); }, 30, { grupo: o.grupo });

// ---------- formas livres ----------
const MATERIAIS = [["Pétalas", N + "petalas"], ["Pétalas claras", N + "petalas_claras"], ["Cristal Sakura", N + "cristal"], ["Tábuas de cerejeira", "minecraft:cherry_planks"], ["Tronco de cerejeira", "minecraft:cherry_log"], ["Folhas de cerejeira", "minecraft:cherry_leaves"], ["Quartzo", "minecraft:quartz_block"], ["Concreto preto", "minecraft:black_concrete"], ["Vidro rosa", "minecraft:pink_stained_glass"], ["O bloco da minha mão", "mao"]];
export { MATERIAIS };
export const material = (p) => { const m = String(cfg(p, "material", N + "petalas")); if (m !== "mao") return m; const it = mao(p)?.typeId ?? ""; return tentar(() => { const b = bloco(p.dimension, { ...p.location, y: p.dimension.heightRange.max - 2 }), a = b.permutation; b.setType(it); b.setPermutation(a); return it; }, "material da mão") ?? N + "petalas"; };
export const porMaterial = (p, m) => setCfg(p, "material", m);
/** f(x,y,z) diz se o ponto entra; a obra sobe aos poucos, sem travar o celular */
export function moldar(p, a, t, dentro, so = true) {
  const d = p.dimension, tipo = material(p); a = chao(a); acao(p, "conjurar"); som(d, "place.cherry_leaves", a, 0.6, 1.5);
  comArea(d, a, { x: a.x + t[0], y: a.y, z: a.z + t[2] }, () => { if (t[0] <= 64 && t[2] <= 64) lembrar(p, d, a, t); system.runJob((function* () { let n = 0; for (let y = 0; y < t[1]; y++) { for (let x = 0; x < t[0]; x++) for (let z = 0; z < t[2]; z++) { if (!dentro(x, y, z)) continue; const b = bloco(d, { x: a.x + x, y: a.y + y, z: a.z + z }); if (!b || (so && !vazio(b))) continue; try { b.setType(tipo); } catch (e) { return; } if (++n % 6 === 0) yield; if (n % 40 === 0) fx(d, "petalas", b.location); } yield; } som(d, "place.cherry_wood", a, 0.7, 2); })()); }, 400);
}
const livre = (id, nome, desc, f) => poder("Construir", "livre_" + id, nome, desc, "petala", f, 14, { grupo: "livre" });
const noChao = (p, m) => { const f = frente(p), c = soma(p.location, f, m); return chao({ ...c, y: achaChao(p.dimension, c, 6, 10) ?? p.location.y }); };
livre("muro", "Muralha", "21 de largura, 6 de altura", (p) => { const c = noChao(p, 4), r = lado(p) % 2; moldar(p, { x: c.x - (r ? 0 : 10), y: c.y, z: c.z - (r ? 10 : 0) }, r ? [2, 7, 21] : [21, 7, 2], (x, y, z) => y < 6 || ((r ? z : x) % 2 === 0)); });
livre("cupula", "Cúpula", "Uma redoma de 21 em volta de você", (p) => { const c = chao(p.location); moldar(p, { x: c.x - 10, y: c.y - 1, z: c.z - 10 }, [21, 12, 21], (x, y, z) => { const k = Math.hypot(x - 10, y - 1, z - 10); return y > 0 && k <= 10.4 && k > 9.4; }); });
livre("esfera", "Esfera Flutuante", "Uma bola oca no céu", (p) => { const c = noChao(p, 16); moldar(p, { x: c.x - 8, y: c.y + 8, z: c.z - 8 }, [17, 17, 17], (x, y, z) => { const k = Math.hypot(x - 8, y - 8, z - 8); return k <= 8.3 && k > 7.3; }); });
livre("piramide", "Pirâmide", "25 de base", (p) => { const c = noChao(p, 16); moldar(p, { x: c.x - 12, y: c.y, z: c.z - 12 }, [25, 13, 25], (x, y, z) => { const k = Math.max(Math.abs(x - 12), Math.abs(z - 12)); return k === 12 - y && !(y < 3 && Math.abs(x - 12) < 1.5) || (y === 0 && k < 12); }); });
livre("torre", "Torre Redonda", "11 de base, 24 de altura", (p) => { const c = noChao(p, 9); moldar(p, { x: c.x - 5, y: c.y, z: c.z - 5 }, [11, 26, 11], (x, y, z) => { const k = Math.hypot(x - 5, z - 5); if (y % 6 === 0 && k < 4.6) return Math.abs(x - 5) > 0.5 || Math.abs(z - 5) > 0.5; return y > 23 ? k > 4.4 && k <= 5.4 && (x + z) % 2 === 0 : k > 4.4 && k <= 5.4 && !(y < 3 && (Math.abs(x - 5) < 1 || Math.abs(z - 5) < 1)) && !(y % 6 === 3 && (x === 5 || z === 5)); }); });
livre("ponte", "Ponte Reta", "40 blocos para a frente", (p) => { const c = chao(acima(p.location, -1)), r = lado(p), [a, b] = FRENTE[r], n = 40; moldar(p, { x: c.x + (a ? (a > 0 ? 1 : -n) : -1), y: c.y, z: c.z + (b ? (b > 0 ? 1 : -n) : -1) }, a ? [n, 2, 3] : [3, 2, n], (x, y, z) => { const u = a ? z : x, k = a ? x : z; return y === 0 || (u !== 1 && k % 4 === 0); }); });
livre("escada", "Escadaria para o Céu", "Sobe 24 blocos para a frente", (p) => { const c = chao(p.location), r = lado(p), [a, b] = FRENTE[r], n = 24; moldar(p, { x: c.x + (a ? (a > 0 ? 1 : -n) : -1), y: c.y, z: c.z + (b ? (b > 0 ? 1 : -n) : -1) }, a ? [n, n, 3] : [3, n, n], (x, y, z) => { const k = a ? (a > 0 ? x : n - 1 - x) : b > 0 ? z : n - 1 - z; return y === k; }); });
livre("ilha", "Ilha Flutuante", "Uma ilha no céu, em cima de onde você olha", (p) => { const c = noChao(p, 18); moldar(p, { x: c.x - 11, y: c.y + 16, z: c.z - 11 }, [23, 10, 23], (x, y, z) => Math.hypot(x - 11, z - 11) <= 3 + y * 0.9 + Math.sin(x * 1.3 + z * 0.7) * 0.7); });
livre("coluna", "Pilar", "Sobe com você em cima", (p) => { const c = chao(p.location); est(p).pilar = true; repetir(p, 14, 2, (i) => { const b = bloco(p.dimension, { x: c.x, y: c.y + i, z: c.z }); if (!b || !vazio(b)) return false; p.teleport({ x: c.x + 0.5, y: c.y + i + 1.05, z: c.z + 0.5 }); tentar(() => b.setType(material(p)), "pilar"); fx(p.dimension, "petalas", b.location); }); });
livre("caixa", "Sala", "15 x 15 com porta e teto", (p) => { const c = noChao(p, 10); moldar(p, { x: c.x - 7, y: c.y - 1, z: c.z - 7 }, [15, 7, 15], (x, y, z) => { const e = x === 0 || x === 14 || z === 0 || z === 14; return y === 0 || y === 6 || (e && !(y < 4 && Math.abs(x - 7) < 2 && Math.abs(z - 7) > 6) && !(y === 3 && (x % 4 === 2 || z % 4 === 2) && !(x === z))); }, false); });
poder("Construir", "desfazer", "Desfazer", "Tira a última coisa que você construiu e põe o mundo como estava", "petala", desfazer, 10, { grupo: "raiz" });
export { BlockVolume, pontoMira, tremer };
