// Núcleo: estado por jogador, a máscara e utilidades que todo mundo usa.
import { world, system, EquipmentSlot } from "@minecraft/server";

export const N = "njsz:";
export const DIMS = ["overworld", "nether", "the_end"];
export const tentar = (f, senao) => { try { return f(); } catch { return senao; } };
export const jogadores = () => world.getAllPlayers();
export const agora = () => system.currentTick;

/** roda f a cada n ticks; um erro nunca derruba o laço, e só aparece uma vez no log */
const jaAvisou = new Set();
export function cada(n, f) {
  system.runInterval(() => { try { f(); } catch (e) { const m = String(e?.stack ?? e); if (!jaAvisou.has(m)) { jaAvisou.add(m); console.warn("[Suzaki NJ] " + m); } } }, n);
}
export const daqui = (n, f) => system.runTimeout(() => tentar(f), n);

// ---------- estado da sessão ----------
const estados = new Map();
export function est(p) { let s = estados.get(p.id); if (!s) { s = { cd: {} }; estados.set(p.id, s); } return s; }
world.afterEvents.playerLeave.subscribe(({ playerId }) => estados.delete(playerId));

export const recarga = (p, k) => Math.max(0, (est(p).cd[k] ?? 0) - agora());
export const recarregar = (p, k, segundos) => { est(p).cd[k] = agora() + Math.round(segundos * 20); };
export const segundos = (ticks) => Math.ceil(ticks / 20);

export const aviso = (p, t) => tentar(() => p.onScreenDisplay.setActionBar(t));
export const fala = (p, t) => tentar(() => p.sendMessage(t));
export const ef = (e, id, ticks, amp = 0) => tentar(() => e.addEffect(id, ticks, { amplifier: amp, showParticles: false }));
export const tiraEf = (e, ...ids) => { for (const id of ids) tentar(() => e.removeEffect(id)); };
export const treme = (p, forca = 0.25, dur = 0.25) => tentar(() => p.runCommand(`camerashake add @s ${forca} ${dur} positional`));

// ---------- itens na mão e na cabeça ----------
export const equipado = (p, slot) => tentar(() => p.getComponent("minecraft:equippable")?.getEquipment(slot));
export const mao = (p) => equipado(p, EquipmentSlot.Mainhand);
export const cabeca = (p) => equipado(p, EquipmentSlot.Head);

// ---------- a máscara ----------
export const MASCARAS = { normal: N + "mascara", sopro: N + "mascara_sopro", furia: N + "mascara_furia", oculta: N + "mascara_oculta" };
const TODAS = new Set(Object.values(MASCARAS));
export const ehMascara = (id) => TODAS.has(id);
/** está com a máscara no rosto? */
export const ativo = (p) => ehMascara(cabeca(p)?.typeId);

// ---------- quem está impedido de agir (tempo parado, selo, atordoado, conjurando) ----------
const impedimentos = [];
export const impede = (f) => impedimentos.push(f);
export const podeAgir = (p) => !impedimentos.some((f) => tentar(() => f(p), false));

// ---------- geometria ----------
export const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const menos = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const tam = (v) => Math.hypot(v.x, v.y, v.z);
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const norma = (v) => { const t = tam(v) || 1; return { x: v.x / t, y: v.y / t, z: v.z / t }; };
export const angulos = (v) => ({ yaw: Math.atan2(-v.x, v.z) * 180 / Math.PI, pitch: Math.atan2(-v.y, Math.hypot(v.x, v.z)) * 180 / Math.PI });
export const peito = (e) => { const l = e.location; const h = tentar(() => e.getHeadLocation().y - l.y, 1); return { x: l.x, y: l.y + Math.max(0.4, h * 0.65), z: l.z }; };
export function ladoDe(p) { const a = p.getRotation().y * Math.PI / 180; return { fx: -Math.sin(a), fz: Math.cos(a), dx: -Math.cos(a), dz: -Math.sin(a) }; }

/** ponto exato em que um raio bateu. A API devolve a fração do bloco: na face de cima de um bloco inteiro vem 0, e não 1 */
export function ponto(h) { const l = h.block.location, f = h.faceLocation, um = (v, face) => (v === 0 && h.face === face ? 1 : v); return { x: l.x + um(f.x, "East"), y: l.y + um(f.y, "Up"), z: l.z + um(f.z, "South") }; }

/** o bloco segura corpo? (a API estável não tem isSolid: um raio que só enxerga aquele tipo de bloco responde sem adivinhar por nome) */
export function solido(b) {
  if (!b || b.isAir || b.isLiquid) return false;
  const l = b.location;
  return !!tentar(() => b.dimension.getBlockFromRay({ x: l.x + 0.5, y: l.y + 1.01, z: l.z + 0.5 }, { x: 0, y: -1, z: 0 }, { maxDistance: 1, includePassableBlocks: false, includeLiquidBlocks: false, includeTypes: [b.typeId] }));
}
export const cabe = (dim, l) => tentar(() => { const a = dim.getBlock(l), b = dim.getBlock({ x: l.x, y: l.y + 1, z: l.z }); return !!a && !!b && !solido(a) && !solido(b); }, false);
export function chao(dim, l, desce = 10, sobe = 2) { const h = tentar(() => dim.getBlockFromRay({ x: l.x, y: l.y + sobe, z: l.z }, { x: 0, y: -1, z: 0 }, { maxDistance: desce + sobe, includePassableBlocks: false, includeLiquidBlocks: true })); return h ? { x: l.x, y: ponto(h).y, z: l.z } : undefined; }
export const giraY = (v, graus) => { const a = graus * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return { x: v.x * c - v.z * s, y: v.y, z: v.x * s + v.z * c }; };
/** opção liga/desliga guardada no jogador; "padrao" é o valor de quem nunca mexeu */
export const opcao = (p, k, padrao = true) => { const v = p.getDynamicProperty(N + "op_" + k); return typeof v === "boolean" ? v : padrao; };
export const trocaOpcao = (p, k, padrao = true) => { const v = !opcao(p, k, padrao); p.setDynamicProperty(N + "op_" + k, v); return v; };
