// Expansão de Domínio: o Jardim Eterno. Chão todo florido, céu claro, centenas de cerejeiras e a Árvore-Mãe lá na frente.
import { world, system, StructureRotation } from "@minecraft/server";
import { N, JARDIM, est, bloco, tentar, desperto, cfg, setCfg, jogadores, cada, depois, repetir, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, remover, sumir, inimigos, ferir, area, curar, ef, aviso, tremer, FORCA, perto, vida, puxar, empurrar, sorte, escolha, cabe, registrar, naMira, linha, vazio, levar, achaChao } from "./nucleo.js";
import { DOMINIO, OBRAS } from "./dados.js";
import { acao, pose } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";
import { mudar } from "./viagem.js";
import { comArea } from "./construir.js";
import { voar } from "./voo.js";
import { soldados } from "./vila.js";
import { cena, rodear, soltarCamera } from "./camera.js";
const Y0 = 40, PASSO = 1024, Z0 = 2048, FEITO = N + "jardim_v3_", RAIO = 244;
/** de quem é o domínio: dele, ou da alma da lâmina que ele carrega */
const dono = (p) => est(p).alma ?? p.id, mandaAqui = (p) => p.getDynamicProperty(N + "jardim_de") === dono(p);
export const noJardim = (e) => e?.isValid && e.dimension.id === JARDIM;
const dim = () => world.getDimension(JARDIM);
/** cada dono tem o próprio jardim */
function origem(id) { const l = tentar(() => JSON.parse(String(world.getDynamicProperty(N + "jardins") ?? "{}")), "jardins") ?? {}; if (l[id] === undefined) { l[id] = Object.keys(l).length; world.setDynamicProperty(N + "jardins", JSON.stringify(l)); } return { x: l[id] * PASSO, y: Y0, z: Z0 }; }
const ponto = (id, /** @type {any} */ [x, y, z]) => { const o = origem(id); return { x: o.x + x, y: o.y + y, z: o.z + z }; };
const centro = (id) => ponto(id, [95.5, 10, 95.5]);
/** tudo que se planta, na ordem: [região, peça, x, y, z, voltas]. Primeiro o centro; depois os campos, rios e a serra em volta, um quarto girado quatro vezes */
const GIROS = [StructureRotation.None, StructureRotation.Rotate90, StructureRotation.Rotate180, StructureRotation.Rotate270], CENTRO = DOMINIO.partes.length;
const REGIOES = [[0, 0, 192, 192], [0, -160, 192, 160], [-160, 0, 160, 192], [192, 0, 160, 192], [0, 192, 192, 160], [-160, -160, 160, 160], [192, -160, 160, 160], [-160, 192, 160, 160], [192, 192, 160, 160]];
const PECAS = (() => {
  const l = /** @type {any[]} */ (DOMINIO.partes.map((q) => [0, q[0], q[1], 0, q[2], 0])), f = /** @type {any[]} */ ([]), onde = (x, z) => REGIOES.findIndex(([a, b, w, h], i) => i && x >= a && x < a + w && z >= b && z < b + h);
  for (const q of DOMINIO.vastidao) { let [i, j] = q; for (let k = 0; k < 4; k++) { const x = i * 32 - 160, z = j * 32 - 160; f.push([onde(x, z), `vastidao_${q[0]}_${q[1]}`, x, 0, z, k, Math.hypot(x - 80, z - 80)]); [i, j] = [15 - j, i]; } }
  for (const q of DOMINIO.marcos) { const [n, cx, cz, k] = /** @type {[string, number, number, number]} */ (/** @type {any} */ (q)), o = OBRAS[n], w = k % 2 ? o.tam[2] : o.tam[0], h = k % 2 ? o.tam[0] : o.tam[2], x = cx - 160 - Math.floor(w / 2), z = cz - 160 - Math.floor(h / 2); for (const p of o.partes) f.push([onde(cx - 160, cz - 160), p[0], x + p[1], 9, z + p[2], k, 9999]); }
  return [...l, ...f.sort((a, b) => a[0] - b[0] || a[6] - b[6])];
})();
const feitas = (id) => Number(world.getDynamicProperty(FEITO + id) ?? 0);
export const pronto = (id) => feitas(id) >= CENTRO;
/** até a serra do fim do mundo já nasceu? */
export const inteiro = (id) => feitas(id) >= PECAS.length;
let plantando = "";
/** espera o aparelho voltar ao ritmo normal antes do próximo pedaço (no máximo 5 segundos) */
function calma(f) { let u = Date.now(), bons = 0, n = 0; const id = system.runInterval(() => { const a = Date.now(), g = a - u; u = a; bons = g < 150 ? bons + 1 : 0; if (bons >= 5 || ++n > 50) { system.clearRun(id); f(); } }, 2); }
/** planta o jardim pedaço por pedaço, sem travar o celular; continua de onde parou */
export function plantar(id, fim) {
  if (pronto(id)) { fim?.(); fim = undefined; if (inteiro(id)) return; } if (plantando === id) { if (fim) esperas.push([id, fim]); return; } if (plantando) { if (!pronto(id)) espera = id; return void depois(40, () => plantar(id, fim)); }
  plantando = id; if (espera === id) espera = ""; if (fim) esperas.push([id, fim]); const o = origem(id), d = dim(), area = N + "plantio", g = world.tickingAreaManager; let falhas = 0, regiao = -1;
  const solta = () => tentar(() => g.hasTickingArea(area) && g.removeTickingArea(area), "soltar jardim"), acabar = () => { solta(); plantando = ""; };
  // cada região fica carregada uma vez só: carregar e soltar a cada pedaço travava o jogo
  const carregar = (r, f) => { solta(); regiao = r; const [x, z, w, h] = REGIOES[r], tudo = { dimension: d, from: { x: o.x + x, y: 0, z: o.z + z }, to: { x: o.x + x + w - 1, y: 0, z: o.z + z + h - 1 } }; let foi = false; const vai = () => { if (!foi) { foi = true; f(); } }; if (!tentar(() => g.hasCapacity(tudo), "capacidade")) return vai(); g.createTickingArea(area, tudo).then(vai).catch(vai); depois(160, vai); };
  const proximo = () => {
    const i = feitas(id), q = PECAS[i]; if (i >= CENTRO) for (let k = esperas.length - 1; k >= 0; k--) if (esperas[k][0] === id) tentar(esperas.splice(k, 1)[0][1], "jardim pronto");
    if (!q) return acabar(); if (i >= CENTRO && espera && espera !== id) { acabar(); return void depois(80, () => plantar(id)); } if (q[0] !== regiao) return carregar(q[0], proximo);
    const a = { x: o.x + q[2], y: o.y + q[3], z: o.z + q[4] }, por = (outra) => { try { world.structureManager.place(N + q[1], d, a, { rotation: GIROS[q[5]], includeEntities: false }); world.setDynamicProperty(FEITO + id, i + 1); calma(proximo); } catch (e) { if (++falhas > 60) { registrar("plantar jardim", e); return acabar(); } if (outra) comArea(d, a, { x: a.x + 63, y: a.y, z: a.z + 63 }, () => por(false), 10); else depois(10, proximo); } }; por(true);
  }; proximo();
}
let espera = "";
const esperas = [];
const guardarVolta = (e, dono) => { if (!e.getDynamicProperty(N + "volta")) e.setDynamicProperty(N + "volta", JSON.stringify({ d: e.dimension.id, x: e.location.x, y: e.location.y, z: e.location.z, g: e.getRotation().y })); e.setDynamicProperty(N + "jardim_de", dono); };
export function paraCasa(e) {
  const v = tentar(() => JSON.parse(String(e.getDynamicProperty(N + "volta") ?? "null")), "volta"); e.setDynamicProperty(N + "volta", undefined); e.setDynamicProperty(N + "jardim_de", undefined);
  if (e.typeId === "minecraft:player") { const p = e; nevoa(p, false); if (est(p).pose === "encostar") levantar(p); if (v) mudar(p, v, world.getDimension(v.d), v.g); else { const s = p.getSpawnPoint() ?? { ...world.getDefaultSpawnLocation(), dimension: world.getDimension("overworld") }, y = s.y > 320 ? 100 : s.y; mudar(p, { x: s.x + 0.5, y, z: s.z + 0.5 }, s.dimension); } ef(p, "slow_falling", 5); ef(p, "resistance", 4, 4); } else if (v) mudar(e, v, world.getDimension(v.d), v.g); else e.remove();
}
const nevoa = (p, liga) => tentar(() => p.runCommand(liga ? "fog @s push njsakura:jardim njs_jardim" : "fog @s remove njs_jardim"), "névoa do jardim");
const clarao = (p, segura = 0.5) => tentar(() => p.camera.fade({ fadeColor: { red: 1, green: 0.86, blue: 0.93 }, fadeTime: { fadeInTime: 0.35, holdTime: segura, fadeOutTime: 0.9 } }), "clarão");
export function expandir(p) {
  if (noJardim(p)) return fechar(p); const s = est(p); if (s.expandindo) return; if (s.cama) return aviso(p, "§dLevante do chapéu primeiro"); s.expandindo = true; const d = p.dimension, c = { ...p.location };
  acao(p, "selo"); s.intocavel = system.currentTick + 200; ef(p, "slowness", 3, 9); visual(d, "selo", acima(c, 0.06), 80, { escala: 12 }); const flor = visual(d, "flor_gigante", c, 80, { escala: 1.4 }); som(d, "beacon.activate", c, 0.6, 3); som(d, "music.overworld.cherry_grove", c, 1, 1); tremer(p, 0.4, 2.4);
  p.onScreenDisplay.setTitle("§dExpansão de Domínio", { subtitle: "§fJardim Eterno da Sakura", fadeInDuration: 8, stayDuration: 50, fadeOutDuration: 14 });
  repetir(p, 24, 2, (i) => { fx(d, "redemoinho_grande", c); for (let k = 0; k < 3; k++) { const a = Math.random() * 6.28; fx(d, "chuva_farta", { x: c.x + Math.cos(a) * i, y: c.y + 6, z: c.z + Math.sin(a) * i }); } if (flor?.isValid && i % 4 === 0) flor.setProperty("njsakura:escala", 1.4 + i * 0.35); });
  // um botão colossal nasce do chão, fecha em volta dele e só abre do outro lado
  let botao; const filma = cfg(p, "cinema", true); depois(8, () => { if (s.expandindo && p.isValid) { botao = visual(d, "botao", c, 0, { escala: 2.4 }); som(d, "item.trident.riptide_3", c, 0.5, 2); } }); depois(34, () => { if (p.isValid) { fx(d, "explosao", acima(c, 5)); fx(d, "onda", c); som(d, "random.explode", c, 0.5, 0.8); tremer(p, 0.6, 0.5); } });
  if (filma) { const a0 = ((p.getRotation().y + 90) * Math.PI) / 180; repetir(p, 44, 1, (i) => rodear(p, acima(c, 3.4), a0 + 0.6 + i * 0.045, 11 + i * 0.14, 4 + i * 0.07), () => { if (!noJardim(p)) soltarCamera(p); }); }
  const entrar = () => { s.expandindo = false; depois(9, () => remover(botao)); if (!p.isValid) return; const eu = dono(p), dd = dim(), leva = perto(p.dimension, p.location, Number(cfg(p, "raio_dominio", 40))).filter((e) => e.id === est(p).alma || e.id !== p.id && !e.matches({ families: ["njsakura_visual"] }) && !["minecraft:item", "minecraft:xp_orb", "minecraft:arrow", "minecraft:painting", "minecraft:leash_knot"].includes(e.typeId) && e.typeId !== N + "aldeao" && e.typeId !== N + "chapeu_voador" && (vida(e) || e.typeId === "minecraft:player") && !(e.typeId === "minecraft:player" && ["Creative", "Spectator"].includes(String(e.getGameMode())) && est(e).fora)).slice(0, 48);
    const cheg = ponto(eu, DOMINIO.chegada); guardarVolta(p, eu); for (const e of [p, ...leva]) if (e.typeId === "minecraft:player") clarao(e, 1);
    depois(9, () => comArea(dd, soma(cheg, { x: -36, y: 0, z: -92 }), soma(cheg, { x: 36, y: 0, z: 14 }), () => { if (!p.isValid) return; voar(p, false); mudar(p, acima(cheg, 0.2), dd, 180); nevoa(p, true); setCfg(p, "no_jardim", true); depois(4, () => chegada(p, eu, cheg, filma)); depois(14, () => leva.forEach((e, i) => { if (!e.isValid) return; guardarVolta(e, eu); const v = { x: cheg.x + ((i % 9) - 4) * 2.2, y: cheg.y + 1, z: cheg.z - 14 - Math.floor(i / 9) * 3 }; mudar(e, v, dd, 0, (n) => { if (n.typeId === "minecraft:player") nevoa(n, true); fx(dd, "junta", acima(n.location, 1)); }); })); depois(20, () => { if (!noJardim(p)) return; tremer(p, 0.2, 0.6); som(dd, "random.explode", p.location, 0.6, 0.6); fx(dd, "onda", p.location); aviso(p, "§d✿ Aqui tudo obedece a você ✿"); }); }, 400));
  };
  let foi = false; const ir = () => { if (!foi) { foi = true; entrar(); } }; const t0 = system.currentTick;
  if (!pronto(dono(p))) p.sendMessage("§dO Jardim está nascendo pela primeira vez. §7Isso leva cerca de um minuto e só acontece uma vez. Os campos, os rios e a serra em volta continuam nascendo depois que você entrar.");
  plantar(dono(p), () => depois(Math.max(1, 46 - (system.currentTick - t0)), ir)); const conta = system.runInterval(() => { if (foi || !p.isValid) return system.clearRun(conta); aviso(p, `§dO Jardim está florescendo §f${Math.floor((feitas(dono(p)) / CENTRO) * 100)}%`); }, 20); depois(4800, () => { if (!foi) { foi = true; s.expandindo = false; remover(botao); if (p.isValid) aviso(p, "§cO jardim não conseguiu nascer; tente de novo"); } });
}
/** o botão desabrocha, a câmera sobe até a Árvore-Mãe e o caminho floresce na frente dele */
function chegada(p, eu, cheg, filma) {
  if (!noJardim(p)) return; const dd = p.dimension; visual(dd, "botao", cheg, 110, { escala: 2.4, modo: 1 }); som(dd, "beacon.activate", cheg, 0.8, 2); depois(14, () => { if (!p.isValid || !noJardim(p)) return; for (const y of [2, 6, 10]) fx(dd, "explosao", acima(cheg, y)); fx(dd, "redemoinho_grande", cheg); som(dd, "break.cherry_leaves", cheg, 0.5, 3); });
  repetir(p, 13, 5, (i) => { if (!noJardim(p)) return false; for (const l of [-1, 1]) { const v = { x: cheg.x + l * (6 + (i % 2) * 3), y: cheg.y + 6, z: cheg.z - 10 - i * 6 }, y = achaChao(dd, v); if (y === undefined) continue; const q = { ...v, y }; visual(dd, "flor_gigante", q, 150 - i * 4, { escala: 0.8 + (i % 3) * 0.3 }); fx(dd, "estouro", acima(q, 1)); } });
  if (!filma) return; const m = ponto(eu, [96.5, 66, 72]), ainda = (f) => () => { if (p.isValid && noJardim(p)) f(); };
  cena(p, soma(cheg, { x: 7, y: 15, z: 15 }), acima(cheg, 5)); if (inteiro(eu)) { depois(26, ainda(() => cena(p, soma(cheg, { x: -46, y: 84, z: 58 }), m, 2.6))); depois(80, ainda(() => cena(p, soma(cheg, { x: 40, y: 46, z: -20 }), m, 2.8))); depois(138, ainda(() => cena(p, soma(cheg, { x: 0, y: 3.2, z: 5 }), soma(cheg, { x: 0, y: 6, z: -40 }), 1.6))); return void depois(172, () => p.isValid && soltarCamera(p)); } depois(26, ainda(() => cena(p, soma(cheg, { x: -5, y: 32, z: -26 }), m, 2.8))); depois(86, ainda(() => cena(p, soma(cheg, { x: 0, y: 3.2, z: 5 }), soma(cheg, { x: 0, y: 6, z: -40 }), 1.6))); depois(120, () => p.isValid && soltarCamera(p));
}
export function fechar(p) { if (!noJardim(p)) return; soltarCamera(p); const eu = dono(p), l = dim().getEntities().filter((e) => e.id !== p.id && e.getDynamicProperty(N + "jardim_de") === eu); som(p.dimension, "break.cherry_leaves", p.location, 0.5, 2); setCfg(p, "no_jardim", undefined); for (const e of l) { if (e.typeId === "minecraft:player") clarao(e); paraCasa(e); } clarao(p); acao(p, "conjurar"); depois(8, () => { if (!p.isValid) return; paraCasa(p); depois(10, () => { if (p.isValid) { fx(p.dimension, "explosao", acima(p.location, 1)); fx(p.dimension, "chuva_farta", acima(p.location, 6)); acao(p, "surgir"); } }); }); }

// ---------- o jardim vive ----------
FORCA.push((p) => (noJardim(p) && mandaAqui(p) ? 2 : 1));
const ceus = new Map(), enfeites = new Map();
const ENFEITE = /** @type {[string, number[], number][]} */ ([["coroa_celeste", [96, 8, 72], 16], ...[[88, 12, 156], [104, 12, 132], [84, 12, 108], [110, 12, 96]].map((v) => ["borboletas", v, 1.6])]);
const carregado = (v) => { try { return !!dim().getBlock(v); } catch (e) { return false; } };
/** tamanho do céu: até onde o aparelho mais fraco que está lá enxerga (o horizonte some atrás dele) */
export const alcance = (l) => { if (cfg(l[0], "ceu_perto", false)) return 1.65; const n = Math.min(...l.map((p) => tentar(() => p.clientSystemInfo.maxRenderDistance, "alcance") || 12)), r = Math.max(105, Math.min(250, n * 16 * 0.85)) ; return Math.round((r / 64) * 20) / 20; };
cada(5, () => {
  const l = jogadores().filter(noJardim), donos = new Set(l.map((p) => String(p.getDynamicProperty(N + "jardim_de") ?? "")));
  for (const [id, l_] of enfeites) if (!donos.has(id)) { l_.forEach(remover); enfeites.delete(id); }
  for (const [id, c] of ceus) if (!donos.has(id)) { remover(c); ceus.delete(id); }
  for (const id of donos) { if (!id) continue;
    // o céu é só dele: enfeite longe demais para existir não pode fazer o céu nascer de novo
    if (!ceus.get(id)?.isValid) { remover(ceus.get(id)); ceus.set(id, visual(dim(), "ceu", acima((l.find((p) => p.id === id) ?? l.find((p) => p.getDynamicProperty(N + "jardim_de") === id) ?? l[0]).location, 2), 0, { escala: alcance(l) })); }
    const g = enfeites.get(id) ?? []; enfeites.set(id, g); ENFEITE.forEach(([n, q, escala], k) => { const v = ponto(id, q); if (g[k]?.isValid || !carregado(v)) return; remover(g[k]); g[k] = visual(dim(), n, v, 0, { escala }); }); }
  if (l.length) { const meus = new Set([...ceus.values()].map((c) => c?.id)); for (const e of dim().getEntities({ type: N + "ceu" })) if (!meus.has(e.id)) remover(e); }
  // o céu anda junto com ele: assim o jardim pode ser enorme e o horizonte nunca chega perto
  for (const [id, ceu] of ceus) { const p = l.find((q) => q.id === id) ?? l.find((q) => q.getDynamicProperty(N + "jardim_de") === id); if (!p || !ceu?.isValid) continue; if (dist(ceu.location, p.location) > 6) ceu.teleport(acima(p.location, 2)); const k = alcance(l); if (Math.abs(Number(ceu.getProperty("njsakura:escala")) - k) > 0.05) ceu.setProperty("njsakura:escala", k); }
  for (const p of l) { const id = String(p.getDynamicProperty(N + "jardim_de") ?? ""), dono = l.find((q) => q.id === id); if (!id || (!dono && id !== p.id)) { paraCasa(p); continue; } if (!pronto(id)) { if (plantando !== id) paraCasa(p); continue; } if (!inteiro(id) && !plantando) plantar(id);
    const c = centro(id), v = p.location, h = Math.hypot(v.x - c.x, v.z - c.z), lim = inteiro(id) ? RAIO : 92; if (h > lim || v.y < Y0 + 1 || v.y > Y0 + 200) { const q = ponto(id, DOMINIO.chegada); fx(p.dimension, "estouro", v); p.teleport(v.y < Y0 + 1 || h > lim + 10 ? acima(q, 0.5) : soma(v, norm({ x: c.x - v.x, y: 0, z: c.z - v.z }), 4)); }
    for (let i = 0; i < 3; i++) fx(p.dimension, i ? "chuva" : "chuva_farta", { x: v.x + sorte(-16, 16), y: v.y + sorte(7, 12), z: v.z + sorte(-16, 16) }); }
}, "jardim");
cada(40, () => { for (const p of jogadores()) { if (!noJardim(p) || !mandaAqui(p)) continue; curar(p, 2); if (!cfg(p, "jardim_corta", true)) continue; const l = inimigos(p, centro(dono(p)), RAIO).slice(0, 24); for (const [i, e] of l.entries()) { const h = vida(e); if (!h || h.currentValue <= Math.max(3, h.effectiveMax * 0.25)) continue; fx(p.dimension, "estouro", peito(e)); if (i < 8) visual(p.dimension, "corte", peito(e), 6, { dir: norm({ x: sorte(-1, 1), y: sorte(-0.5, 0.5), z: sorte(-1, 1) }), escala: 1 }); ferir(p, e, 4); } } }, "acerto garantido");
cada(100, () => { const d = tentar(dim, "jardim"); if (!d || !jogadores().some(noJardim)) return; for (const e of tentar(() => d.getEntities({ families: ["monster"] }), "invasores") ?? []) if (!e.getDynamicProperty(N + "jardim_de") && !e.nameTag && !e.hasTag("njs_corpo")) e.remove(); }, "ninguém nasce no jardim");
// nada quebra lá dentro
world.beforeEvents.playerBreakBlock.subscribe((ev) => { if (ev.block.dimension.id === JARDIM) { ev.cancel = true; const p = ev.player, v = ev.block.center(); system.run(() => { fx(dim(), "petalas", v); aviso(p, "§dO Jardim é indestrutível"); }); } });
world.beforeEvents.explosion.subscribe((ev) => { if (ev.dimension.id === JARDIM) ev.setImpactedBlocks([]); });
world.afterEvents.playerPlaceBlock.subscribe(({ block, player: p }) => { if (block.dimension.id !== JARDIM || est(p).bloco) return; tentar(() => { const it = block.getItemStack(1); block.setType("minecraft:air"); if (it && String(p.getGameMode()) !== "Creative") p.getComponent("minecraft:inventory").container.addItem(it); fx(block.dimension, "petalas", block.center()); }, "jardim intacto"); });

// ---------- encostado na Árvore-Mãe ----------
export function encostar(p) {
  const s = est(p); if (s.pose === "encostar") return levantar(p); if (!noJardim(p)) return aviso(p, "§dSó dentro do Jardim Eterno"); if (s.gigante || s.forma || s.fora) return aviso(p, "§dVolte ao normal primeiro"); voar(p, false);
  const v = ponto(String(p.getDynamicProperty(N + "jardim_de")), DOMINIO.assento); fx(p.dimension, "estouro", acima(p.location, 1)); p.teleport(v, { rotation: { x: 0, y: 0 } }); s.trono = v; pose(p, "encostar"); som(p.dimension, "place.cherry_leaves", v, 0.8, 1); aviso(p, "§dDescanse. §7Ande ou pule para levantar");
}
export function levantar(p) { const s = est(p); if (s.pose !== "encostar") return; s.trono = undefined; pose(p, undefined); acao(p, "surgir"); }
cada(4, () => { for (const p of jogadores()) { const s = est(p); if (s.pose !== "encostar") continue; if (!s.trono || dist(p.location, s.trono) > 0.45 || !noJardim(p)) { levantar(p); continue; } curar(p, 0.6); if (system.currentTick % 12 === 0) { fx(p.dimension, "petala", acima(p.location, 2.4)); fx(p.dimension, "petalas", acima(p.location, 3)); } } }, "encostado");

// ---------- poderes que só existem lá dentro ----------
const C = "Expansão de Domínio", J = { jardim: true };
poder(C, "expandir", "Expandir ou Fechar o Domínio", "Leva você e todos em volta para o Jardim Eterno, e traz de volta", "m_flor_gigante", expandir, 60);
const la = (id, nome, desc, ic, f, cd) => poder(C, "j_" + id, nome, desc, ic, (p) => { if (!noJardim(p) || !mandaAqui(p)) return aviso(p, "§dSó dentro do seu Jardim Eterno"); f(p, inimigos(p, centro(dono(p)), RAIO)); }, cd, J);
la("trono", "Encostar na Árvore-Mãe", "Senta encostado no tronco, relaxado, e continua mandando em tudo", "m_casulo", encostar, 8);
la("juizo", "Juízo das Flores", "Todo inimigo do jardim é cortado ao mesmo tempo, muitas vezes", "espada_sakura", (p, l) => { acao(p, "iai"); som(p.dimension, "item.trident.riptide_3", p.location, 1.6, 2); depois(14, () => repetir(p, 10, 2, () => { for (const e of l) if (e.isValid) { visual(p.dimension, "corte", peito(e), 6, { dir: norm({ x: sorte(-1, 1), y: sorte(-1, 1), z: sorte(-1, 1) }), escala: sorte(1.2, 2.2) }); ferir(p, e, 9); } }, () => { for (const e of l) if (e.isValid) fx(p.dimension, "explosao", peito(e)); tremer(p, 0.6, 0.5); })); }, 100);
la("parar", "O Vento Parou", "Ninguém se mexe por 10 segundos, só você", "petala", (p, l) => { acao(p, "conjurar"); som(p.dimension, "beacon.deactivate", p.location, 0.6, 2); for (const e of l) { const v = { ...e.location }; repetir(p, 100, 2, (i) => { if (!e.isValid) return false; ef(e, "weakness", 1, 9); ef(e, "slowness", 1, 9); if (dist(e.location, v) > 0.2) e.teleport(v); if (i % 12 === 0) fx(p.dimension, "petalas", peito(e)); }); } }, 260);
la("ceu", "O Céu Cai em Flor", "Todos sobem flutuando e despencam juntos", "m_meteoro", (p, l) => { acao(p, "conjurar"); for (const e of l) { ef(e, "levitation", 2.6, 6); fx(p.dimension, "redemoinho", e.location); } depois(54, () => { for (const e of l) if (e.isValid) { e.removeEffect("levitation"); empurrar(e, { x: 0, z: 0 }, 0, -3.4); depois(14, () => { if (!e.isValid || !p.isValid) return; fx(p.dimension, "onda", e.location); fx(p.dimension, "explosao", e.location); som(p.dimension, "random.explode", e.location, 0.9, 1); ferir(p, e, 44); }); } tremer(p, 0.7, 1); }); }, 120);
la("espadas", "Mil Espadas da Primavera", "Espadas de flor nascem no céu e caem em cada inimigo", "m_guardia", (p, l) => { acao(p, "selo"); repetir(p, 34, 2, (i) => { const a = l.length ? l[i % l.length] : undefined, q = a?.isValid ? a.location : soma(p.location, { x: sorte(-14, 14), y: 0, z: sorte(-14, 14) }); atirar(p, { de: { x: q.x + sorte(-3, 3), y: q.y + 16, z: q.z + sorte(-3, 3) }, dir: { x: 0, y: -1, z: 0 }, alvo: a, modelo: "espada_guardia", escala: 1.3, vel: 1.8, curva: 0.5, dano: 22, raio: 2, trilha: "rastro", fim: (v) => { fx(p.dimension, "estouro", v); } }); }); }, 120);
la("maos", "As Mãos da Árvore-Mãe", "Mãos colossais descem e esmagam cada um deles", "m_mao_gigante", (p, l) => { acao(p, "bater"); for (const [i, e] of l.slice(0, 10).entries()) depois(i * 4, () => { if (!e.isValid || !p.isValid) return; const c = { ...e.location }, m = visual(p.dimension, "mao_gigante", acima(c, 14), 34, { escala: 4, dir: { x: 0, y: -1, z: 0.01 } }); repetir(p, 10, 1, (k) => levar(m, acima(c, 14 - k * 1.2)), () => { fx(p.dimension, "explosao", acima(c, 1)); fx(p.dimension, "onda", c); som(p.dimension, "random.explode", c, 0.7, 1.4); tremer(p, 0.5, 0.4); area(p, c, 6, 48); }); }); }, 130);
la("reunir", "Venham Todos", "As pétalas arrastam todos os inimigos para a sua frente", "m_tornado", (p, l) => { acao(p, "apontar"); const c = soma(p.location, frente(p), 5); repetir(p, 24, 2, () => { for (const e of l) if (e.isValid) { puxar(e, c, 2.4, 2.5); fx(p.dimension, "petala", peito(e)); } }); }, 40);
la("perdao", "Primavera que Cura", "Cura você, os amigos e os servos por completo", "m_casulo", (p) => { acao(p, "conjurar"); for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 250 })) if (e.id === p.id || e.typeId.startsWith(N) || e.hasTag("njsakura_amigo")) { curar(e, 999); fx(p.dimension, "junta", acima(e.location, 1)); } }, 60);
la("legiao", "A Legião Desperta", "Doze guerreiros nascem das flores por 60 segundos", "m_servos", (p) => { acao(p, "bater"); soldados(p, 12, undefined, 1200, 6); }, 300);
la("expulsar", "Mandar Embora", "Quem você olha volta para o mundo dele", "petala", (p) => { const e = naMira(p, 60); if (!e) return aviso(p, "§7Mire em alguém"); linha(p.dimension, peito(p), peito(e), "petala"); fx(p.dimension, "explosao", peito(e)); paraCasa(e); }, 10);
la("lugar", "Onde Eu Quiser", "Aparece em qualquer canto do jardim que você olhar, até no céu", "petala", (p) => { const h = p.getBlockFromViewDirection({ maxDistance: 150 }), v = h ? cabe(p.dimension, acima(h.block.location, 1)) : soma(p.location, p.getViewDirection(), 40); fx(p.dimension, "estouro", p.location); p.teleport(v); fx(p.dimension, "junta", acima(v, 1)); acao(p, "surgir"); }, 6);
export { sumir, sub, escolha, vazio, desperto };

// afogado e náutilo nascem sozinhos na água do Jardim: aqui bicho ruim só entra se ele trouxer
world.afterEvents.entitySpawn.subscribe(({ entity: e }) => tentar(() => { if (!e.isValid || e.dimension.id !== JARDIM) return; if (/^minecraft:(drowned|zombie_nautilus|nautilus)$/.test(e.typeId)) return e.remove(); if (e.matches({ families: ["monster"] })) depois(10, () => { if (e.isValid && e.dimension.id === JARDIM && !e.getDynamicProperty(N + "jardim_de") && !e.nameTag && !e.hasTag("njs_corpo")) e.remove(); }); }, "jardim limpo"));
