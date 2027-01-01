// Criação Absoluta, Manipulação da Realidade, do Espaço e da Matéria, Teletransporte e a dimensão Gênesis.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { N, JOG, GENESIS, T, V, tentar, soma, sobe, dist, sorte, chao, meio, plano, part, som, barra, repete, depois, alvos, efeito, mirado, blocoMirado, pontoMirado, piso, cena, some, treme, clarao, neblina, semNeblina, voz, linha, bum } from "./base.js";
import { escreve, podeQuebrar, firme } from "./terreno.js";

// ---------------------------------------------------------------- planetas de bloco
const TIPOS = [
  { nome: "Terra", casca: (y) => (y > .1 ? "grass_block" : "dirt"), miolo: "stone", nucleo: "diamond_ore", verde: ["oak_sapling", "poppy", "short_grass", "dandelion"] },
  { nome: "Fogo", casca: () => (Math.random() < .3 ? "magma" : "netherrack"), miolo: "blackstone", nucleo: "ancient_debris" },
  { nome: "Gelo", casca: () => (Math.random() < .3 ? "blue_ice" : "packed_ice"), miolo: "snow", nucleo: "lapis_block" },
  { nome: "Dourado", casca: () => (Math.random() < .2 ? "raw_gold_block" : "yellow_terracotta"), miolo: "gold_ore", nucleo: "gold_block" },
  { nome: "Cristal", casca: () => (Math.random() < .35 ? "amethyst_block" : "purple_stained_glass"), miolo: "calcite", nucleo: "emerald_ore" },
  { nome: "Lua", casca: () => (Math.random() < .25 ? "tuff" : "end_stone"), miolo: "andesite", nucleo: "iron_ore" }
];
function esfera(c, r, t) {
  const l = [], R = Math.ceil(r);
  for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) for (let z = -R; z <= R; z++) { const D = Math.hypot(x, y, z); if (D > r + .2) continue; l.push([V(c.x + x, c.y + y, c.z + z), "minecraft:" + (D > r - 1.1 ? t.casca(y / r) : D < 1.8 ? t.nucleo : t.miolo)]); }
  if (t.verde) for (let i = 0; i < 26; i++) { const x = Math.round(sorte(-r * .6, r * .6)), z = Math.round(sorte(-r * .6, r * .6)), y = Math.floor(Math.sqrt(Math.max(0, (r + .2) ** 2 - x * x - z * z))); l.push([V(c.x + x, c.y + y + 1, c.z + z), "minecraft:" + t.verde[i % t.verde.length]]); }
  return l;
}
function planetaDeBloco(d, c, r, i) { return escreve(d, esfera(chao(c), r, TIPOS[i]), { porVez: 30, sempre: true, so: (b) => b.isAir || b.isLiquid || b.typeId.includes("grass") }); }

const BLOCOS = [["Pedra", "stone"], ["Terra", "grass_block"], ["Madeira", "oak_log"], ["Vidro", "glass"], ["Ferro", "iron_block"], ["Ouro", "gold_block"], ["Diamante", "diamond_block"], ["Esmeralda", "emerald_block"], ["Netherita", "netherite_block"], ["Obsidiana", "obsidian"], ["Quartzo", "quartz_block"], ["Luz", "sea_lantern"], ["Água", "water_bucket"], ["Lava", "lava_bucket"]];
export const criacao = {
  async materia(p) {
    const f = new ActionFormData().title("Criar matéria").body("O que você quer que exista?"); for (const [n] of BLOCOS) f.button(n);
    const r = await f.show(p); if (r.canceled || !p.isValid) return false; criaMateria(p, r.selection);
  },
  planeta(p) {
    const d = p.dimension, r = 6.5, alvo = soma(p.getHeadLocation(), p.getViewDirection(), 24), H = d.heightRange, c = V(alvo.x, Math.min(H.max - 9, Math.max(H.min + 9, Math.max(alvo.y, p.location.y + 11))), alvo.z), i = Math.floor(Math.random() * TIPOS.length);
    som(d, "cria", p.location, 1.6); const mao = cena(d, "planeta", sobe(soma(p.location, plano(p), 1.6), 1.2), { tam: .25, cor: i, seg: 1.6 }); repete(30, 1, (n) => tentar(() => { const a = sobe(soma(p.location, plano(p), 1.6), 1.2), k = (n / 30) ** 2; mao?.isValid && mao.teleport(V(a.x + (c.x - a.x) * k, a.y + (c.y - a.y) * k, a.z + (c.z - a.z) * k)); }));
    depois(28, () => { const e = cena(d, "planeta", V(c.x, c.y, c.z), { tam: 7.4, cor: i, seg: 4.5 }); part(d, "suga", c, { raio: 12 }); treme(d, c, .6, 2); depois(30, () => { planetaDeBloco(d, c, r, i); som(d, "impacto", c, 2, .7); }); return e; });
    barra(p, `§bNasce um planeta: §f${TIPOS[i].nome}`);
  },
  estrela(p) {
    const d = p.dimension, c = sobe(soma(p.location, p.getViewDirection(), 20), 16); som(d, "cria", p.location, 2, 1.3); part(d, "suga", c, { raio: 9 }); const e = cena(d, "estrela", c, { tam: 4, seg: 40 }); depois(20, () => { clarao(d, c, 60, [1, .9, .6], .8); bum(d, c, 6); });
    repete(38, 20, () => { if (!e?.isValid) return true; for (const q of alvos(p, d, sobe(c, -14), 26)) { part(d, "faisca", meio(q), { raio: .6, qtd: 5 }); tentar(() => q.matches({ families: ["undead"] }) && q.setOnFire(4)); } for (const q of d.getPlayers({ location: c, maxDistance: 32 })) efeito(q, "night_vision", 12); });
    /* luz de verdade embaixo dela, que apaga junto */
    const luz = []; for (let x = -12; x <= 12; x += 6) for (let z = -12; z <= 12; z += 6) for (const y of [-6, -12]) luz.push(chao(V(c.x + x, c.y + y, c.z + z)));
    const postas = luz.filter((l) => tentar(() => { const b = d.getBlock(l); if (!b?.isAir) return false; b.setType("minecraft:light_block_15"); return true; }, false)); repete(1, 800, () => { for (const l of postas) tentar(() => { const b = d.getBlock(l); if (b?.typeId.startsWith("minecraft:light_block")) b.setType("minecraft:air"); }); });
  },
  universo(p) { const d = p.dimension, c = sobe(soma(p.location, plano(p), 3), 1.5); som(d, "cria", p.location, 2, .6); part(d, "suga", c, { raio: 6 }); cena(d, "galaxia", c, { tam: 3, seg: 3 }); treme(d, c, .5, 2); depois(44, () => { if (!p.isValid) return; clarao(d, c, 24, [.9, .8, 1], .8); viaja(p); }); }
};
export function criaMateria(p, i) { const [n, id] = BLOCOS[i], item = new ItemStack("minecraft:" + id, 1); item.amount = item.maxAmount; const sobra = p.getComponent("minecraft:inventory").container.addItem(item); if (sobra) p.dimension.spawnItem(sobra, p.location); som(p.dimension, "cria", p.location, 1, 1.5); part(p.dimension, "faisca", sobe(soma(p.location, plano(p), 1), 1.2), { raio: .5, qtd: 20 }); barra(p, `§bCriado: §f${n} x${item.amount}`); }

// ---------------------------------------------------------------- Gênesis: a dimensão do Criador
const CENTRO = V(0, 100, 0), SAIDA = N + "saida"; let ceu = [];
/* segura o centro da dimensão carregado enquanto a ilha e os planetas nascem; depois solta */
const AREA = N + "nasce"; let vence = 0;
function carrega(d) {
  const areas = world.tickingAreaManager; vence = T() + 600; if (tentar(() => areas.hasTickingArea(AREA))) return;
  tentar(() => areas.createTickingArea(AREA, { dimension: d, from: V(-56, 80, -56), to: V(56, 130, 56) }).catch((e) => console.warn("[Criador] área da Gênesis: " + e)));
  const id = system.runInterval(() => { if (T() < vence) return; system.clearRun(id); tentar(() => areas.removeTickingArea(AREA)); }, 40);
}
const noGenesis = (p) => p.dimension.id === GENESIS;
export function viaja(p) {
  if (noGenesis(p)) return volta(p);
  p.setDynamicProperty(SAIDA, JSON.stringify([p.dimension.id, ...Object.values(p.location).map((v) => Math.round(v * 10) / 10)]));
  const d = world.getDimension(GENESIS); carrega(d); efeito(p, "slow_falling", 12); p.teleport(sobe(CENTRO, 3), { dimension: d }); som(d, "portal", CENTRO, 2, .7);
  /* o chão só pode nascer depois que o pedaço carrega: até lá a pessoa fica parada no ar */
  repete(200, 2, () => {
    if (!p.isValid || !noGenesis(p)) return true; if (!tentar(() => d.getBlock(CENTRO), undefined)) { p.teleport(sobe(CENTRO, 3)); return; }
    if (tentar(() => d.getBlock(V(0, 99, 0)).typeId) !== "minecraft:sea_lantern") nasce(d); return true;
  });
  p.sendMessage("§d[Gênesis] §fEsta dimensão é sua e começa vazia. §7Use Criar planeta pra encher. Pra voltar: Dimensão Gênesis de novo.");
}
function nasce(d) {
  const ilha = []; for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) d.setBlockType(V(x, 99, z), x || z ? "minecraft:end_stone" : "minecraft:sea_lantern");
  for (let x = -13; x <= 13; x++) for (let z = -13; z <= 13; z++) { const D = Math.hypot(x, z); if (D > 13) continue; const fundo = Math.round((13 - D) * .8 + Math.random() * 1.5); for (let y = 0; y <= fundo; y++) if (y || Math.abs(x) > 3 || Math.abs(z) > 3) ilha.push([V(x, 99 - y, z), "minecraft:" + (y === 0 ? (Math.abs(D - 8) < .6 ? "gold_block" : Math.abs(D - 11.5) < .5 ? "sea_lantern" : Math.random() < .15 ? "purpur_block" : "end_stone") : y > 5 ? "amethyst_block" : "obsidian")]); }
  for (let i = 0; i < 8; i++) { const a = i * .7854, x = Math.round(Math.cos(a) * 11.4), z = Math.round(Math.sin(a) * 11.4); for (let y = 0; y < 5 + (i % 2) * 3; y++) ilha.push([V(x, 100 + y, z), "minecraft:" + (y === 4 + (i % 2) * 3 ? "sea_lantern" : "quartz_block")]); }
  escreve(d, ilha, { porVez: 60, sempre: true });
  TIPOS.forEach((_, i) => { const a = i * 1.047; depois(40 + i * 30, () => planetaDeBloco(d, V(Math.cos(a) * (30 + i * 3), 100 + (i % 3) * 9 - 5, Math.sin(a) * (30 + i * 3)), 5 + (i % 3), i)); });
}
function volta(p) {
  const s = tentar(() => JSON.parse(String(p.getDynamicProperty(SAIDA)))), d = tentar(() => world.getDimension(s[0])); let l = s && V(s[1], s[2], s[3]);
  semNeblina(p, "genesis"); if (!d || !l) { const w = world.getDefaultSpawnLocation(); l = V(w.x, w.y > 300 ? 120 : w.y, w.z); efeito(p, "slow_falling", 20); }
  p.teleport(l, { dimension: d ?? world.getDimension("overworld") }); som(p.dimension, "portal", l, 1.5);
}
export function expulsa(dono) { let n = 0; for (const q of tentar(() => world.getDimension(GENESIS).getPlayers(), [])) { if (q.id !== dono.id && !world.gameRules.pvp) continue; n++; tentar(() => volta(q)); } return n; }
const comNeblina = new Set();
system.runInterval(() => {
  const gente = tentar(() => world.getDimension(GENESIS).getPlayers(), []), d = gente.length ? world.getDimension(GENESIS) : undefined;
  for (const p of world.getAllPlayers()) { const la = noGenesis(p); if (la && !comNeblina.has(p.id)) { comNeblina.add(p.id); neblina(p, "genesis"); } else if (!la && comNeblina.delete(p.id)) semNeblina(p, "genesis"); if (la && p.location.y < 20) { efeito(p, "slow_falling", 8); tentar(() => p.teleport(sobe(CENTRO, 4))); } }
  if (!d) { for (const e of ceu) some(e); ceu = []; return; }
  if (!ceu.some((e) => e?.isValid) && tentar(() => d.getBlock(CENTRO))) ceu = [["galaxia", V(0, 138, 30), 15, 0], ["galaxia", V(-34, 126, -26), 8, 1], ["estrela", V(36, 128, -22), 5, 0], ["planeta", V(-36, 116, 24), 6, 3], ["planeta", V(22, 120, 40), 4, 4]].map(([t, l, tam, cor]) => cena(d, t, l, { tam, cor, seg: 0 }));
}, 20);
export const esqueceGenesis = (id) => comNeblina.delete(id);

// ---------------------------------------------------------------- portais ligados
const portais = [];   // no máximo um par: o terceiro apaga o mais antigo
export function fechaPortais() { const n = portais.length; for (const q of portais.splice(0)) some(q.e); return n; }
const passou = new Map();
system.runInterval(() => {
  for (let i = portais.length - 1; i >= 0; i--) if (T() > portais[i].ate) some(portais.splice(i, 1)[0].e);
  if (portais.length < 2) return;
  for (const [a, b] of [portais, [portais[1], portais[0]]]) tentar(() => { for (const e of a.d.getEntities({ location: sobe(a.l, 1), maxDistance: 1.7 })) { if (e.typeId.startsWith(N) && !/guardiao/.test(e.typeId)) continue; if ((passou.get(e.id) ?? 0) > T()) continue; passou.set(e.id, T() + 40); som(a.d, "portal", a.l); e.teleport(soma(b.l, b.f, 1.2), { dimension: b.d }); system.run(() => som(b.d, "portal", b.l)); } });
  if (T() % 400 < 4) for (const [k, t] of passou) if (t < T()) passou.delete(k);
}, 4);
export const espaco = {
  portal(p) {
    const d = p.dimension, l = piso(d, pontoMirado(p, 48), 48), f = plano(p), q = { d, l: V(l.x, l.y + .05, l.z), f: V(-f.x, 0, -f.z), ate: T() + 2400 }; q.l = soma(q.l, q.f, .4); q.e = cena(d, "portal", q.l, { tam: 1, seg: 0, cor: portais.length % 2, yaw: p.getRotation().y + 180 }); if (!q.e) return false;
    if (portais.length > 1) some(portais.shift().e); portais.push(q); passou.set(p.id, T() + 30); som(d, "portal", l, 1.5); barra(p, portais.length < 2 ? "§5Portal aberto. §7Use de novo em outro lugar pra ligar os dois" : "§5Os dois portais estão ligados por 2 minutos");
  },
  trocar(p) { const e = mirado(p, 64); if (!e) return false; const d = p.dimension, a = { ...p.location }, b = { ...e.location }; e.teleport(a); p.teleport(b); for (const l of [a, b]) { part(d, "rasgo", sobe(l, 1), { raio: 1 }); som(d, "portal", l, 1, 1.5); } },
  puxar(p) { const d = p.dimension, f = soma(p.location, plano(p), 4), l = alvos(p, d, p.location, 40).slice(0, 24); if (!l.length) return false; l.forEach((e, i) => { const q = V(f.x + Math.cos(i) * .3 * i ** .5, f.y + .2, f.z + Math.sin(i) * .3 * i ** .5); part(d, "rasgo", meio(e), { raio: 1 }); tentar(() => e.tryTeleport(q, { checkForBlocks: true })); }); cena(d, "onda", f, { tam: 5, seg: 1.2, cor: 2 }); som(d, "portal", f, 1.5, .6); treme(d, f, .6, .4); },
  genesis(p) { const d = p.dimension; part(d, "rasgo", meio(p), { raio: 2 }); clarao(d, p.location, 6, [.5, .2, .8], .6); viaja(p); }
};

// ---------------------------------------------------------------- teletransporte
function salta(p, l, d = p.dimension) { const a = { ...p.location }, da = p.dimension; part(da, "rasgo", sobe(a, 1), { raio: 1 }); som(da, "salto", a, 1.2); p.teleport(l, { dimension: d }); p.setDynamicProperty(N + "antes", JSON.stringify([da.id, a.x, a.y, a.z])); system.run(() => { part(p.dimension, "rasgo", meio(p), { raio: 1 }); som(p.dimension, "salto", p.location, 1.2, 1.2); }); }
const ids = { "minecraft:overworld": "Mundo", "minecraft:nether": "Nether", "minecraft:the_end": "End", [GENESIS]: "Gênesis" };
const lugares = (p) => tentar(() => JSON.parse(String(p.getDynamicProperty(N + "lugares") ?? "[]")), []), salvaLugares = (p, l) => p.setDynamicProperty(N + "lugares", JSON.stringify(l));
export const teleporte = {
  olhar(p) {
    const d = p.dimension, b = blocoMirado(p, 160); if (!b) return false; const f = b.face, c = b.block.location; let l = V(c.x + .5, c.y, c.z + .5); const n = { Up: V(0, 1, 0), Down: V(0, -2, 0), North: V(0, 0, -1), South: V(0, 0, 1), East: V(1, 0, 0), West: V(-1, 0, 0) }[f] ?? V(0, 1, 0); l = soma(l, n);
    const livre = (q) => tentar(() => [0, 1].every((y) => { const k = d.getBlock(sobe(q, y)); return k && (k.isAir || k.isLiquid || !k.isSolid); }), false); for (const y of [0, 1, -1, 2, 3, 4, 5, 6]) { const q = sobe(l, y); if (livre(q)) { salta(p, q); return; } } return false;
  },
  async lugar(p) {
    const l = lugares(p), antes = tentar(() => JSON.parse(String(p.getDynamicProperty(N + "antes")))), morte = tentar(() => JSON.parse(String(p.getDynamicProperty(N + "morte")))), cama = tentar(() => p.getSpawnPoint()), ops = [["Guardar este lugar", "salva"]];
    if (antes) ops.push(["Voltar pra onde eu estava", antes]); if (cama) ops.push(["Minha cama", [cama.dimension.id, cama.x + .5, cama.y + 1, cama.z + .5]]); if (morte) ops.push(["Onde eu morri", morte]); for (const x of l) ops.push([`${x[0]}\n§8${ids[x[1]] ?? x[1]}: ${Math.round(x[2])}, ${Math.round(x[3])}, ${Math.round(x[4])}`, x.slice(1)]); if (l.length) ops.push(["Apagar um lugar", "apaga"]);
    const f = new ActionFormData().title("Teletransporte Absoluto").body("Pra onde?"); for (const [n] of ops) f.button(n); const r = await f.show(p); if (r.canceled || !p.isValid) return false; const o = ops[r.selection][1];
    if (o === "salva") { const q = await new ModalFormData().title("Guardar este lugar").textField("Nome do lugar", "Minha casa").show(p); if (q.canceled || !p.isValid) return false; const a = p.location; l.push([String(q.formValues[0]).trim().slice(0, 30) || "Lugar " + (l.length + 1), p.dimension.id, a.x, a.y, a.z]); salvaLugares(p, l.slice(-20)); barra(p, "§bLugar guardado"); return false; }
    if (o === "apaga") { const g = new ActionFormData().title("Apagar um lugar"); for (const x of l) g.button(x[0]); const q = await g.show(p); if (!q.canceled && p.isValid) { l.splice(q.selection, 1); salvaLugares(p, l); barra(p, "§7Lugar apagado"); } return false; }
    const d = tentar(() => world.getDimension(o[0])); if (!d) return false; salta(p, V(o[1], o[2], o[3]), d);
  },
  async pessoa(p) { const l = world.getAllPlayers().filter((q) => q.id !== p.id); if (!l.length) { barra(p, "§7Não tem mais ninguém no mundo"); return null; } const f = new ActionFormData().title("Ir até alguém"); for (const q of l) f.button(`${q.name}\n§8${ids[q.dimension.id] ?? q.dimension.id}`); const r = await f.show(p); const q = l[r.selection]; if (r.canceled || !p.isValid || !q?.isValid) return false; salta(p, q.location, q.dimension); }
};

// ---------------------------------------------------------------- realidade
const TEMAS = {
  jardim: { nome: "Jardim", cor: 0, chao: ["grass_block", "grass_block", "moss_block"], cima: ["poppy", "dandelion", "allium", "azure_bluet", "oxeye_daisy", "cornflower", "pink_petals", "short_grass"], chance: .45 },
  inverno: { nome: "Inverno", cor: 1, chao: ["snow", "snow", "packed_ice", "blue_ice"], cima: ["snow_layer"], chance: .7, raiz: /:snow$/ },
  inferno: { nome: "Inferno", cor: 2, chao: ["netherrack", "crimson_nylium", "magma", "soul_sand", "blackstone"], cima: ["crimson_fungus", "crimson_roots"], chance: .6, raiz: /nylium/ },
  cosmos: { nome: "Cosmos", cor: 2, chao: ["obsidian", "crying_obsidian", "amethyst_block", "purple_concrete", "black_concrete", "sea_lantern"], cima: ["amethyst_cluster"], chance: .06 }
};
function reescreve(p, k) {
  const t = TEMAS[k], d = p.dimension, c = chao(p.location), R = 14, l = []; if (!podeQuebrar()) { barra(p, "§7Mexer no cenário está desligado no menu"); return null; }
  for (let x = -R; x <= R; x++) for (let z = -R; z <= R; z++) { const D = Math.hypot(x, z); if (D > R + Math.random() - .5) continue; const b = tentar(() => d.getBlockBelow(V(c.x + x + .5, c.y + 7, c.z + z + .5), { maxDistance: 18, includePassableBlocks: false, includeLiquidBlocks: true })); if (!b || firme(b.typeId)) continue; const q = b.location; l.push([D, q, t]); }
  l.sort((a, b) => a[0] - b[0]); const um = (v) => "minecraft:" + v[Math.floor(Math.random() * v.length)], ops = []; /* limpa a planta de cima pra baixo antes de trocar o chão, senão ela cai como item */
  for (const [, q] of l) { const solto = (y) => { const a = tentar(() => d.getBlock(sobe(q, y))); return !!a && !a.isSolid && !a.isLiquid && !firme(a.typeId); }, livre = solto(1), piso = um(t.chao); if (livre) { if (solto(2)) ops.push([sobe(q, 2), "minecraft:air"]); ops.push([sobe(q, 1), "minecraft:air"]); } ops.push([q, piso]); if (livre && Math.random() < t.chance && (!t.raiz || t.raiz.test(piso))) ops.push([sobe(q, 1), um(t.cima)]); }
  escreve(d, ops, { porVez: 26 }); cena(d, "onda", p.location, { tam: R, seg: 2, cor: t.cor }); som(d, "cria", c, 1.6, .8); part(d, "rasgo", meio(p), { raio: 3 }); treme(d, c, .4, 1); barra(p, `§dA realidade agora é: §f${t.nome}`);
}
function ceuMuda(p, f, n) { const d = p.dimension; f(d); voz(p, 1.2, .8); cena(d, "fenda", sobe(soma(p.location, plano(p), 20), 24), { tam: .9, seg: 3, yaw: p.getRotation().y + 180 }); barra(p, `§dVocê decidiu: §f${n}`); }
export const realidade = {
  dia: (p) => ceuMuda(p, (d) => { world.setTimeOfDay(1000); world.getDimension("overworld").setWeather("Clear"); }, "é dia"),
  noite: (p) => ceuMuda(p, () => world.setTimeOfDay(18000), "é noite"),
  tempestade: (p) => ceuMuda(p, () => world.getDimension("overworld").setWeather("Thunder", 6000), "tempestade"),
  jardim: (p) => reescreve(p, "jardim"), inverno: (p) => reescreve(p, "inverno"), inferno: (p) => reescreve(p, "inferno"), cosmos: (p) => reescreve(p, "cosmos")
};

// ---------------------------------------------------------------- matéria
function transmuta(p, id, nome) {
  const b = blocoMirado(p, 48)?.block; if (!b || firme(b.typeId) || b.typeId === "minecraft:" + id) return false; if (!podeQuebrar()) { barra(p, "§7Mexer no cenário está desligado no menu"); return null; }
  const d = p.dimension, tipo = b.typeId, fila = [b.location], visto = new Set([Object.values(b.location).join()]), l = [];
  while (fila.length && l.length < 96) { const c = fila.shift(); l.push([c, "minecraft:" + id]); for (const v of [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0), V(0, 0, 1), V(0, 0, -1)]) { const q = soma(c, v), k = `${q.x},${q.y},${q.z}`; if (visto.has(k)) continue; visto.add(k); if (tentar(() => d.getBlock(q)?.typeId) === tipo) fila.push(q); } }
  const c = soma(b.location, V(.5, .5, .5)); linha(d, "rastro", p.getHeadLocation(), c, 1); escreve(d, l, { porVez: 6 }); part(d, "faisca", c, { raio: 2.5, qtd: 30 }); som(d, "cria", c, 1.3, 1.5); barra(p, `§e${l.length} blocos viraram §f${nome}`);
}
const BICHOS = ["chicken", "rabbit", "pig", "frog", "cat", "axolotl"];
export const materia = {
  ouro: (p) => transmuta(p, "gold_block", "ouro"), diamante: (p) => transmuta(p, "diamond_block", "diamante"), vidro: (p) => transmuta(p, "glass", "vidro"), obsidiana: (p) => transmuta(p, "obsidian", "obsidiana"), agua: (p) => transmuta(p, "water", "água"),
  bicho(p) { const e = mirado(p, 48); if (!e || e.typeId === JOG || e.typeId === "minecraft:ender_dragon") return false; const d = p.dimension, l = { ...e.location }, nome = e.nameTag; linha(d, "rastro", p.getHeadLocation(), meio(e), 1); part(d, "rasgo", sobe(l, .6), { raio: 1 }); e.remove(); const n = d.spawnEntity("minecraft:" + BICHOS[Math.floor(Math.random() * BICHOS.length)], l); if (nome) n.nameTag = nome; som(d, "cria", l, 1.2, 1.8); }
};
