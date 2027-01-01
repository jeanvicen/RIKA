// Samurai Sakura: Mil Pétalas - núcleo compartilhado (@0neajx)
import { world, system, EquipmentSlot, ItemStack, MolangVariableMap } from "@minecraft/server";
import { VISUAIS } from "./dados.js";

export const N = "njsakura:";
export const JARDIM = "njsakura:jardim";
export const ESPACO = "njsakura:espaco";
export const DIMENSOES = ["overworld", "nether", "the_end", JARDIM, ESPACO];

// ---------- estado e registro ----------
/** @type {Map<string, any>} */
const estados = new Map();
export function est(p) {
  let s = estados.get(p.id);
  if (!s) { s = { cd: {}, combo: 0, comboAte: 0, agacho: -99, cargas: 6, seg: {} }; estados.set(p.id, s); }
  return s;
}
world.afterEvents.playerLeave.subscribe(({ playerId }) => estados.delete(playerId));
const vistos = new Set();
export function registrar(onde, e) {
  const k = onde + String(e); if (vistos.has(k)) return; vistos.add(k);
  console.warn(`[SamuraiSakura] ${onde}: ${e}${e?.stack ? "\n" + e.stack : ""}`);
}
export function tentar(f, onde = "geral") { try { return f(); } catch (e) { registrar(onde, e); } }
export const cada = (ticks, f, onde) => system.runInterval(() => tentar(f, onde), ticks);
export const depois = (ticks, f, onde = "depois") => system.runTimeout(() => tentar(f, onde), ticks);
/** repete f(i) de tempos em tempos enquanto quem lançou existir */
export function repetir(p, vezes, passo, f, fim) {
  let i = 0;
  const id = system.runInterval(() => {
    if (i >= vezes || !p.isValid) { system.clearRun(id); if (fim) tentar(fim, "fim"); return; }
    if (tentar(() => f(i++), "repetir") === false) i = vezes;
  }, passo);
}
export const jogadores = () => world.getAllPlayers().filter((p) => p.isValid);

// ---------- preferências guardadas no jogador ----------
export const cfg = (p, k, padrao) => p.getDynamicProperty(N + k) ?? padrao;
export const setCfg = (p, k, v) => p.setDynamicProperty(N + k, v);
/** despertou com o próprio chapéu */
export const proprio = (p) => p.typeId === "minecraft:player" && cfg(p, "desperto", false) === true;
/** tem os poderes: despertou, ou carrega a Lâmina Viva de alguém */
export const desperto = (p) => proprio(p) || (p.typeId === "minecraft:player" && !!est(p).alma);
/** só carrega a Lâmina Viva: os poderes são emprestados */
export const emprestado = (p) => !!est(p).alma && !proprio(p);
// a alma da espada mexe nos menus e nos poderes de quem a carrega: a tela aparece para ela, o efeito acontece nele
let olhos;
export const comoAlma = (p, q, f) => { const a = olhos; olhos = { p, q: q.id }; try { return f(); } finally { olhos = a; } };
export const quemVe = (q) => (olhos?.q === q.id && olhos.p.isValid ? olhos.p : q);

// ---------- contas ----------
export const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const sub = (a, b) => soma(a, b, -1);
export const tam = (v) => Math.hypot(v.x, v.y, v.z);
export const dist = (a, b) => tam(sub(a, b));
export const norm = (v) => { const n = tam(v) || 1; return { x: v.x / n, y: v.y / n, z: v.z / n }; };
export const acima = (v, y) => ({ x: v.x, y: v.y + y, z: v.z });
export const chao = (v) => ({ x: Math.floor(v.x), y: Math.floor(v.y), z: Math.floor(v.z) });
export const meio = (v) => ({ x: Math.floor(v.x) + 0.5, y: Math.floor(v.y), z: Math.floor(v.z) + 0.5 });
export const peito = (e) => { const c = e.getHeadLocation(), l = e.location; return { x: l.x, y: (l.y + c.y) / 2, z: l.z }; };
export const frente = (p) => { const v = p.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; return { x: v.x / n, y: 0, z: v.z / n }; };
export const giroDe = (d) => (Math.atan2(-d.x, d.z) * 180) / Math.PI;
export const roda = (c, r, a, y = 0) => ({ x: c.x + Math.cos(a) * r, y: c.y + y, z: c.z + Math.sin(a) * r });
export const sorte = (a, b) => a + Math.random() * (b - a);
export const escolha = (l) => l[Math.floor(Math.random() * l.length)];
export const bloco = (dim, v) => { try { return dim.getBlock(v); } catch (e) { return undefined; } };
/** o ar e as plantinhas não seguram ninguém */
const MACIO = /air$|grass$|fern$|flower|tulip|petals|leaf_litter|sapling|snow_layer|torch|vine|carpet|bush$|orchid|daisy|dandelion|poppy|allium|bluet|lily|cornflower|torchflower$|wheat$|carrots|potatoes|beetroot$|sign$|button$|web$|water|lava|bubble|kelp|seagrass|light_block|structure_void|rail$/;
export const vazio = (b) => !b || b.isAir || MACIO.test(b.typeId);
export const liquido = (b) => !!b?.isLiquid;
/** altura do chão firme perto de um ponto (undefined se não achar) */
export function achaChao(dim, v, sobe = 6, desce = 14) {
  for (let y = Math.floor(v.y) + sobe; y >= v.y - desce; y--) { const b = bloco(dim, { x: v.x, y, z: v.z }); if (b && !vazio(b)) return y + 1; }
  return undefined;
}

// ---------- som, texto e brilho ----------
export const fx = (dim, nome, v) => { try { dim.spawnParticle(N + nome, v); } catch (e) { /* longe demais */ } };
export const som = (dim, id, v, pitch = 1, volume = 1) => { try { dim.playSound(id, v, { pitch, volume }); } catch (e) { /* longe demais */ } };
export const aviso = (p, t) => { if (!p.isValid || p.semTela) return; est(p).avisoAte = system.currentTick + 40; p.onScreenDisplay.setActionBar(t); const a = est(p).alma && world.getEntity(est(p).alma); if (a?.isValid) /** @type {any} */ (a).onScreenDisplay.setActionBar(t); };
export const tremer = (p, forca = 0.2, s = 0.3) => tentar(() => p.runCommand(`camerashake add @a[r=28] ${forca} ${s} positional`), "tremor");
export const gesto = (p, nome, op) => { if (p.isValid && !est(p).forma && !est(p).fora) tentar(() => p.playAnimation("animation.njsakura.j." + nome, { blendOutTime: 0.18, ...op }), "gesto " + nome); };
export function linha(dim, a, b, nome = "rastro", passo = 0.7) { const d = sub(b, a), n = Math.min(40, Math.ceil(tam(d) / passo)); for (let i = 0; i <= n; i++) fx(dim, nome, soma(a, d, i / (n || 1))); }
export function anel(dim, c, r, nome = "petala", n = 14) { for (let i = 0; i < n; i++) fx(dim, nome, roda(c, r, (i / n) * 6.283)); }
// ---------- pétalas em massa: uma chamada só, e quem move cada folha é o jogo, quadro a quadro ----------
function comando(dim, nome, v, o) { const m = new MolangVariableMap(); for (const [k, x] of Object.entries(o)) m.setFloat("variable." + k, x); try { dim.spawnParticle(N + nome, v, m); } catch (e) { /* longe demais */ } }
/** um rio de pétalas de a até b */
export const rio = (dim, a, b, { qtd = 26, tempo = 0.6, abre = 0.5, giro = 420, cor = "" } = {}) => comando(dim, "rio" + cor, a, { dx: b.x - a.x, dy: b.y - a.y, dz: b.z - a.z, qtd, tempo, abre, giro });
/** uma esfera de pétalas que gira indo do raio r0 ao r1 */
export const esfera = (dim, c, r0, r1, { qtd = 60, tempo = 1, giro = 200, cor = "" } = {}) => comando(dim, "esfera" + cor, c, { r0, r1: r1 ?? r0, qtd, tempo, giro });
/** um anel alto de pétalas girando */
export const muralha = (dim, c, r0, { qtd = 70, tempo = 1.6, giro = 120, alto = 4, cor = "" } = {}) => comando(dim, "muralha" + cor, c, { r0, qtd, tempo, giro, alto });
/** pétalas (ou luzinhas) que brotam do chão e sobem */
export const subida = (dim, c, r0, { qtd = 30, tempo = 1.6, giro = 90, alto = 3, luz = false, cor = "" } = {}) => comando(dim, luz ? "luzes" : "subida" + cor, c, { r0, qtd, tempo, giro, alto });
/** pontos de luz em forma de corpo, na postura dele: aura colada ou reflexo que fica para trás */
export function corpoLuz(p, { qtd = 30, tempo = 0.5, sobe = 0, tam = 0.08, segue = false, cor = [1, 1, 1], em = p.location } = {}) { const v = segue ? p.getVelocity() : { x: 0, y: 0, z: 0 }; comando(p.dimension, "corpo_luz", em, { qtd, tempo, sobe, tam, giro: p.getRotation().y, vx: v.x * 20, vy: v.y * 20, vz: v.z * 20, r: cor[0], g: cor[1], b: cor[2] }); }
/** vagalumes soltos num raio */
export const vagalumes = (dim, c, raio, qtd) => comando(dim, "vagalume", c, { raio, qtd });
export const ef = (e, nome, s, amplifier = 0) => tentar(() => { e.isValid && e.addEffect(nome, Math.max(1, Math.round(s * 20)), { amplifier, showParticles: false }); }, nome);

/** pétalas que aparecem sozinhas só existem com a Aura de Pétalas ligada; poder escolhido por ele não passa por aqui */
export const aura = (p) => p.typeId === "minecraft:player" && cfg(p, "aura", false) === true;
export const pet = (p, nome, v) => { if (aura(p)) fx(p.dimension, nome, v); };

// ---------- itens ----------
export const inv = (p) => p.getComponent("minecraft:inventory").container;
export const mao = (p) => inv(p).getItem(p.selectedSlotIndex);
export const veste = (p, slot) => tentar(() => p.getComponent("minecraft:equippable").getEquipment(EquipmentSlot[slot]), "roupa");
export const vestir = (p, slot, it) => tentar(() => p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot[slot], it), "vestir");
export const item = (id, n = 1) => new ItemStack(id.includes(":") ? id : N + id, n);
export function dar(p, it) { const sobra = inv(p).addItem(it); if (sobra) p.dimension.spawnItem(sobra, p.location); }
/** guarda a peça original do corpo antes de vestir a do mod e devolve depois: nada se perde, nem saindo do mundo */
const cofre = (p) => { const e = p.getComponent("minecraft:ender_inventory"); return e?.container; };
export function guardarPeca(p, slot) {
  const it = veste(p, slot); if (!it) return;
  if (/^njsakura:(forma_|deus_|furia_|kagune_|cobras_|avatar|asas)/.test(it.typeId)) return vestir(p, slot);
  const s = est(p); (s.pecas ??= {})[slot] = it; vestir(p, slot);
  setCfg(p, "peca_" + slot, JSON.stringify({ id: it.typeId, nome: it.nameTag, dano: it.getComponent("minecraft:durability")?.damage, enc: it.getComponent("minecraft:enchantable")?.getEnchantments().map((e) => [e.type.id, e.level]) }));
}
export function devolverPeca(p, slot) {
  const s = est(p), g = cfg(p, "peca_" + slot, undefined); let it = s.pecas?.[slot];
  const atual = veste(p, slot); if (atual && /^njsakura:(forma_|deus_|furia_|kagune_|cobras_|avatar|asas)/.test(atual.typeId)) vestir(p, slot);
  if (!it && g) it = tentar(() => { const d = JSON.parse(String(g)), n = new ItemStack(d.id); if (d.nome) n.nameTag = d.nome; const dur = n.getComponent("minecraft:durability"); if (dur && d.dano) dur.damage = d.dano; const enc = n.getComponent("minecraft:enchantable"); for (const [type, level] of d.enc ?? []) tentar(() => enc?.addEnchantment({ type: /** @type {any} */ (tipoEnc(type)), level }), "encanto"); return n; }, "devolver peça");
  if (s.pecas) delete s.pecas[slot]; setCfg(p, "peca_" + slot, undefined);
  if (it) { if (veste(p, slot)) dar(p, it); else vestir(p, slot, it); }
}
import { EnchantmentTypes } from "@minecraft/server";
const tipoEnc = (id) => EnchantmentTypes.get(id);

// ---------- modelos soltos (somem sozinhos e nunca sobram no mundo) ----------
const vivos = new Set(), TIPOS = new Set(VISUAIS.map((v) => N + v));
/** @returns {any} */
export function visual(dim, tipo, v, ticks = 0, op = {}) {
  let e;
  try {
    e = dim.spawnEntity(N + tipo, v); vivos.add(e.id);
    if (op.escala) e.setProperty(N + "escala", Math.max(0.05, Math.min(16, op.escala)));
    if (op.modo) e.setProperty(N + "modo", op.modo);
    if (op.dir) apontar(e, v, op.dir, op.tam); else if (op.giro !== undefined) e.teleport(v, { rotation: { x: 0, y: op.giro } });
    if (ticks) system.runTimeout(() => remover(e), ticks);
  } catch (err) { if (!/Unloaded|not in a chunk|LocationInUnloaded/.test(String(err))) registrar("visual " + tipo, err); }
  return e;
}
/** esquece o modelo mesmo se ele estiver longe ou em outro mundo: aí a limpeza o acha e some com ele */
export function remover(e) { if (!e) return; vivos.delete(e.id); if (e.isValid) tentar(() => e.remove(), "remover"); }
export function sumir(e, ticks = 1) { if (!e?.isValid) return; tentar(() => e.setProperty(N + "some", true), "sumir"); system.runTimeout(() => remover(e), ticks); }
const novos = new WeakSet();
/** leva o modelo até o ponto com velocidade, e não com teleporte: assim o jogo desliza entre um tique e outro em vez de dar tranco */
function mover(e, v, giro) {
  const l = e.location, d = { x: v.x - l.x, y: v.y - l.y, z: v.z - l.z };
  if (!novos.has(e) || Math.hypot(d.x, d.y, d.z) > 7) { novos.add(e); e.clearVelocity(); e.teleport(v, giro === undefined ? undefined : { rotation: { x: 0, y: giro } }); return; }
  e.clearVelocity(); e.applyImpulse(d); if (giro !== undefined) e.setRotation({ x: 0, y: giro });
}
export function apontar(e, v, dir, comprimento) {
  if (!e?.isValid) return;
  const h = Math.hypot(dir.x, dir.z);
  e.setProperty(N + "inclina", Math.max(-90, Math.min(90, (Math.atan2(dir.y, h) * 180) / Math.PI)));
  if (comprimento !== undefined) e.setProperty(N + "tam", Math.max(0, Math.min(64, comprimento)));
  mover(e, v, h > 0.01 ? giroDe(dir) : undefined);
}
export const levar = (e, v, giro) => { if (e?.isValid) tentar(() => mover(e, v, giro), "levar"); };
cada(100, () => { for (const d of DIMENSOES) try { for (const e of world.getDimension(d).getEntities({ families: ["njsakura_visual"] })) if (!vivos.has(e.id) && TIPOS.has(e.typeId)) e.remove(); } catch (e) { /* dimensão ainda não existe */ } }, "limpeza");

// ---------- quem é alvo ----------
const INTOCAVEL = new Set(["minecraft:item", "minecraft:xp_orb", "minecraft:armor_stand", "minecraft:villager_v2", "minecraft:wandering_trader", "minecraft:painting", "minecraft:npc"]);
/** tudo o que é do mod é amigo, menos Oni que ainda não mudou de vida */
export const aliado = (e) => e.typeId.startsWith(N) && !(e.typeId === N + "oni" && e.matches({ families: ["monster"] }));
export function ehAlvo(p, e) {
  if (!e?.isValid || e.id === p.id || aliado(e) || INTOCAVEL.has(e.typeId) || !e.getComponent("minecraft:health")) return false;
  if (e.id === est(p).dono || est(e).alma === p.id) return false; if (e.typeId !== "minecraft:player" && e.hasTag("njsakura_amigo")) return false;
  if (e.typeId === "minecraft:player" && est(e).fora) return false;   // sem corpo não há o que acertar
  if (e.typeId === "minecraft:player") return cfg(p, "ferir_jogadores", true) && !["Creative", "Spectator"].includes(String(e.getGameMode())) && !e.hasTag("njsakura_amigo");
  const t = e.getComponent("minecraft:tameable"); if (t?.isTamed) return false;
  return true;
}
/** há linha de visão entre os dois? bicho em caverna, embaixo do chão, não conta */
export function enxerga(e, x) { const o = acima(e.location, 1.5), a = sub(acima(x.location, 1), o), h = tam(a); if (h < 1.6) return true; try { return !e.dimension.getBlockFromRay(o, { x: a.x / h, y: a.y / h, z: a.z / h }, { maxDistance: Math.max(0.5, h - 0.6), includePassableBlocks: false, includeLiquidBlocks: false }); } catch (q) { return false; } }
export const ehMonstro = (e) => e.matches({ families: ["monster"] });
/** o que a defesa automática ataca sozinha: monstro, ou quem bateu nele há pouco */
export const ameaca = (p, e) => ehAlvo(p, e) && (ehMonstro(e) || (est(p).raiva?.[e.id] ?? 0) > system.currentTick);
export const perto = (dim, v, r) => { try { return dim.getEntities({ location: v, maxDistance: r }); } catch (e) { return []; } };
export function inimigos(p, v, r, dim = p.dimension) { const bichos = cfg(p, "ferir_animais", true); return perto(dim, v, r).filter((e) => ehAlvo(p, e) && (bichos || ehMonstro(e) || e.typeId === "minecraft:player" || (est(p).raiva?.[e.id] ?? 0) > system.currentTick)); }
export const ameacas = (p, v = p.location, r = 16) => perto(p.dimension, v, r).filter((e) => ameaca(p, e)).sort((a, b) => dist(a.location, v) - dist(b.location, v));
export function naMira(p, alcance = 48) {
  const h = tentar(() => p.getEntitiesFromViewDirection({ maxDistance: alcance, ignoreBlockCollision: false }).find((x) => ehAlvo(p, x.entity)), "mira");
  if (h) return h.entity;
  const o = p.getHeadLocation(), d = p.getViewDirection(); let m, q = 0.86;   // um cone de mira generoso, para o dedo no celular
  for (const e of inimigos(p, p.location, alcance)) { const v = norm(sub(peito(e), o)), k = v.x * d.x + v.y * d.y + v.z * d.z; if (k > q) { q = k; m = e; } }
  if (!m && cfg(p, "instinto", false) === true) { const f = est(p).foco; if (f?.isValid && ehAlvo(p, f) && f.dimension.id === p.dimension.id && dist(f.location, p.location) < alcance) return f; }
  return m;
}
export function pontoMira(p, alcance = 48) {
  const e = naMira(p, alcance); if (e) return { ...e.location };
  const h = tentar(() => p.getBlockFromViewDirection({ maxDistance: alcance, includePassableBlocks: false }), "mira do bloco");
  if (h) return { x: h.block.x + 0.5, y: h.block.y + 1, z: h.block.z + 0.5 };
  const q = soma(p.location, frente(p), Math.min(14, alcance)); return { ...q, y: achaChao(p.dimension, q) ?? q.y };
}

// ---------- dano ----------
export const golpeDoMod = { on: false };
const golpes = new Map(), JANELA = 11;
let avisoPvp = -9999;
/** quem apanhou há meio segundo só sente a diferença do golpe novo: por isso os golpes seguidos vão somados */
export function ferir(p, alvo, dano, op = {}) {
  if (!alvo?.isValid || !p?.isValid || !(dano > 0)) return false;
  if (alvo.typeId === "minecraft:player" && !world.gameRules.pvp && system.currentTick - avisoPvp > 600) { avisoPvp = system.currentTick; p.sendMessage("§dO PvP deste mundo está desligado§7, então nada fere outros jogadores. Ligue nas configurações do mundo."); }
  const total = dano * forca(p), t = system.currentTick, g = golpes.get(alvo.id), acum = total + (g && t - g.t < JANELA ? g.s : 0);
  golpes.set(alvo.id, { t, s: acum }); golpeDoMod.on = true;
  let r = false; try { r = alvo.applyDamage(acum, { cause: op.causa ?? "entityAttack", damagingEntity: p }); } catch (e) { registrar("ferir", e); } finally { golpeDoMod.on = false; }
  if (alvo.isValid && !op.quieto) fx(alvo.dimension, aura(p) ? "petalas" : "clarao_rosa", peito(alvo));
  return r;
}
cada(60, () => { const t = system.currentTick - JANELA; for (const [k, v] of golpes) if (v.t < t) golpes.delete(k); }, "golpes");
/** quem precisa sair do corpo antes de uma transformação se inscreve aqui (evita import em círculo) */
/** @type {{ kagune: (p: any) => void, cobras: (p: any) => void }} */
/** @type {Record<string, (p: any) => void>} */
export const largar = { kagune: () => {}, cobras: () => {}, espaco: () => {} };
export const FORCA = []; // quem aumenta a força: fúria, jardim, avatar
export const forca = (p) => (p.typeId === "minecraft:player" ? FORCA.reduce((n, f) => n * (tentar(() => f(p), "força") ?? 1), Number(cfg(p, "potencia", 1))) : 1);
export const empurrar = (e, d, f, cima = 0.3) => tentar(() => { if (!e.isValid) return; if (e.typeId === "minecraft:player" || e.getComponent("minecraft:health")) e.applyKnockback({ x: d.x * f, z: d.z * f }, cima); }, "empurrar");
export const paraLonge = (e, c, f, cima = 0.35) => { const v = sub(e.location, c), h = Math.hypot(v.x, v.z) || 1; empurrar(e, { x: v.x / h, z: v.z / h }, f, cima); };
export function puxar(e, c, f = 1.2, para = 1.6) { const v = sub(c, e.location), h = tam(v); if (h <= para) return true; empurrar(e, { x: v.x / h, z: v.z / h }, Math.min(3.4, f + h * 0.05), Math.max(-0.4, Math.min(0.9, v.y * 0.14 + 0.08))); return false; }
export const vida = (e) => e.getComponent("minecraft:health");
export function curar(e, q) { const h = vida(e); if (h && h.currentValue > 0) tentar(() => h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + q)), "curar"); }
export function area(p, c, r, dano, op = {}) {
  const l = inimigos(p, c, r);
  for (const e of l) { ferir(p, e, dano, op); if (op.joga) paraLonge(e, c, op.joga, op.cima ?? 0.4); op.ao?.(e); }
  return l;
}

// ---------- defesa: uma fila só, na ordem certa ----------
/** @type {{ordem:number,f:(p:any,ev:any)=>any}[]} */
const defesas = [];
/** f(jogador, evento) roda dentro do evento: só pode mexer em ev; o resto vai em system.run. Devolver true encerra a fila */
export const defesa = (ordem, f) => { defesas.push({ ordem, f }); defesas.sort((a, b) => a.ordem - b.ordem); };
world.beforeEvents.entityHurt.subscribe((ev) => {
  const p = ev.hurtEntity, q = ev.damageSource.damagingEntity;
  if (p.typeId !== "minecraft:player") return;
  if (q?.isValid && q.id !== p.id) (est(p).raiva ??= {})[q.id] = system.currentTick + 400;
  if (!desperto(p)) return;
  for (const { f } of defesas) if (tentar(() => f(p, ev), "defesa") === true || ev.cancel) return;
});
/** ataques dele que não vieram do mod (o soco e a espada na mão) */
export const GOLPE = [];
world.beforeEvents.entityHurt.subscribe((ev) => {
  const p = ev.damageSource.damagingEntity;
  if (golpeDoMod.on || p?.typeId !== "minecraft:player" || ev.damageSource.cause !== "entityAttack" || !desperto(p)) return;
  for (const f of GOLPE) tentar(() => f(p, ev), "golpe");
  if (ev.cancel) return; const k = ev.hurtEntity.id, t = system.currentTick, g = golpes.get(k); golpes.set(k, { t, s: ev.damage + (g && t - g.t < JANELA ? g.s : 0) });   // o corte do mod soma com o golpe da mão
});

// ---------- quem está em outro corpo (enxame, sumido, bloco, espada) ----------
/** o mod nunca usa o modo espectador: ele continua no mesmo modo de jogo, só o corpo muda. nada acerta, nem nome aparece */
const LEVES = new Set(["enxame", "sumir", "bloco", "espada"]);
export function corpoLeve(p, qual) {
  const s = est(p); s.fora = qual; setCfg(p, "fora", qual); for (const k of ["Head", "Legs", "Feet"]) if (veste(p, k)) guardarPeca(p, k);
  guardarPeca(p, "Chest"); vestir(p, "Chest", item(qual === "enxame" ? "forma_enxame" : "forma_sumido")); p.nameTag = ""; ef(p, "invisibility", 12);
}
export const leve = (p) => LEVES.has(est(p).fora);
export function voltarAoCorpo(p, v) {
  const s = est(p), era = s.fora ?? cfg(p, "fora", undefined), m = cfg(p, "modo_antes", undefined); s.fora = undefined; setCfg(p, "fora", undefined);
  if (LEVES.has(era)) { for (const k of ["Chest", "Head", "Legs", "Feet"]) if (k === "Chest" || cfg(p, "peca_" + k, undefined)) devolverPeca(p, k); p.removeEffect("invisibility"); p.nameTag = p.name; }
  if (m !== undefined) resgatar(p); if (v) p.teleport(v); ef(p, "slow_falling", 3);
}
/** quem ficou preso no espectador por uma versão antiga do mod volta sozinho */
export function resgatar(p, sempre = false) {
  const m = cfg(p, "modo_antes", undefined), preso = String(p.getGameMode()) === "Spectator"; if (m === undefined && !sempre) return false;
  setCfg(p, "modo_antes", undefined); if (preso) p.setGameMode(/** @type {any} */ (!m || m === "Spectator" ? "Survival" : m)); return preso;
}
cada(40, () => { for (const p of jogadores()) if (leve(p)) { ef(p, "invisibility", 12); if (p.nameTag !== "") p.nameTag = ""; } }, "corpo leve");
defesa(1, (p, ev) => { if (!leve(p) || ev.damageSource.cause === "void" || ev.damageSource.cause === "selfDestruct") return; ev.cancel = true; return true; });
/** lugar onde ele cabe em pé, perto do ponto */
export function cabe(dim, v) {
  const c = chao(v);
  for (let r = 0; r <= 5; r++) for (let dy = 0; dy <= 6; dy++) for (const s of dy ? [1, -1] : [1]) for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
    if (Math.max(Math.abs(dx), Math.abs(dz)) !== r) continue;
    const q = { x: c.x + dx, y: c.y + dy * s, z: c.z + dz }, a = bloco(dim, q), b = bloco(dim, acima(q, 1)); if (a && b && vazio(a) && vazio(b) && a.typeId !== "minecraft:lava") return meio(q);
  }
  return acima(v, 1);
}
