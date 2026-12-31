// Câmera que acompanha os corpos grandes sem entrar na parede.
// Toda ordem de câmera tem prazo: quem para de filmar perde a câmera sozinho, e o "soltar" é repetido, porque o celular pode perder um aviso num travamento.
import { world, system } from "@minecraft/server";
import { tentar, soma, acima, est, tam, sub, norm, jogadores } from "./nucleo.js";
const SOLTOU = new Map(), REPETE = [2, 8, 20, 45, 90, 180];
/** renova o prazo da câmera: passou disso sem ninguém filmar, ela volta para o jogador */
function filmar(p, prazo) { const s = est(p); s.cam = true; s.camAte = system.currentTick + prazo; SOLTOU.delete(p.id); }
/** olhos: de quem é o olhar que manda na câmera */
export function seguir(p, alto, longe, centro = p.location, olhos = p) {
  const d = olhos.getViewDirection(), alvo = acima(centro, alto), atras = { x: -d.x, y: Math.max(-0.05, -d.y * 0.75 + 0.16), z: -d.z }; let n = longe;
  const b = tentar(() => p.dimension.getBlockFromRay(alvo, atras, { maxDistance: longe, includeLiquidBlocks: false, includePassableBlocks: false }), "raio da câmera"); if (b) n = Math.max(2.5, tam(sub(b.block.center(), alvo)) - 1.4);
  filmar(p, 14); tentar(() => p.camera.setCamera("minecraft:free", { location: soma(alvo, atras, n), facingLocation: alvo, easeOptions: { easeTime: 0.15, easeType: /** @type {any} */ ("Linear") } }), "câmera");
}
/** leva a câmera até um ponto, olhando para outro, em t segundos (0 corta direto) */
export function cena(p, v, alvo, t = 0, prazo = 70) { filmar(p, Math.round(t * 20) + prazo); tentar(() => p.camera.setCamera("minecraft:free", { location: v, facingLocation: alvo, ...(t ? { easeOptions: { easeTime: t, easeType: /** @type {any} */ ("InOutSine") } } : {}) }), "cena"); }
/** dá a volta em torno de um ponto sem entrar na parede */
export function rodear(p, c, ang, longe, alto) {
  const d = norm({ x: Math.cos(ang) * longe, y: alto, z: Math.sin(ang) * longe }), q = tam({ x: longe, y: alto, z: 0 }), b = tentar(() => p.dimension.getBlockFromRay(c, d, { maxDistance: q, includeLiquidBlocks: false, includePassableBlocks: false }), "raio da cena");
  cena(p, soma(c, d, b ? Math.max(2.5, tam(sub(b.block.center(), c)) - 1.4) : q), c, 0.15, 16);
}
const limpar = (p) => tentar(() => p.camera.clear(), "câmera");
/** devolve a câmera na hora e repete o aviso por alguns segundos */
export function soltarCamera(p) { const s = est(p); if (!s.cam) return; s.cam = undefined; s.camAte = undefined; limpar(p); SOLTOU.set(p.id, system.currentTick); }
system.runInterval(() => { const t = system.currentTick; for (const p of jogadores()) {
  const s = est(p); if (s.cam) { if (t > (s.camAte ?? 0)) soltarCamera(p); continue; }
  const de = SOLTOU.get(p.id); if (de === undefined) continue; if (REPETE.includes(t - de)) limpar(p); if (t - de > 180) SOLTOU.delete(p.id);
} }, 1);
const largou = ({ player: p }) => { est(p).cam = true; soltarCamera(p); };
world.afterEvents.playerDimensionChange.subscribe(largou); world.afterEvents.playerSpawn.subscribe(largou);
world.afterEvents.playerLeave.subscribe(({ playerId }) => SOLTOU.delete(playerId));
