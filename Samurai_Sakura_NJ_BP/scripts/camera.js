// Câmera que acompanha os corpos grandes sem entrar na parede.
import { tentar, soma, acima, est, tam, sub, norm } from "./nucleo.js";
/** olhos: de quem é o olhar que manda na câmera */
export function seguir(p, alto, longe, centro = p.location, olhos = p) {
  const d = olhos.getViewDirection(), alvo = acima(centro, alto), atras = { x: -d.x, y: Math.max(-0.05, -d.y * 0.75 + 0.16), z: -d.z }; let n = longe;
  const b = tentar(() => p.dimension.getBlockFromRay(alvo, atras, { maxDistance: longe, includeLiquidBlocks: false, includePassableBlocks: false }), "raio da câmera"); if (b) n = Math.max(2.5, tam(sub(b.block.center(), alvo)) - 1.4);
  est(p).cam = true; tentar(() => p.camera.setCamera("minecraft:free", { location: soma(alvo, atras, n), facingLocation: alvo, easeOptions: { easeTime: 0.15, easeType: /** @type {any} */ ("Linear") } }), "câmera");
}
/** leva a câmera até um ponto, olhando para outro, em t segundos (0 corta direto) */
export function cena(p, v, alvo, t = 0) { est(p).cam = true; tentar(() => p.camera.setCamera("minecraft:free", { location: v, facingLocation: alvo, ...(t ? { easeOptions: { easeTime: t, easeType: /** @type {any} */ ("InOutSine") } } : {}) }), "cena"); }
/** dá a volta em torno de um ponto sem entrar na parede */
export function rodear(p, c, ang, longe, alto) {
  const d = norm({ x: Math.cos(ang) * longe, y: alto, z: Math.sin(ang) * longe }), q = tam({ x: longe, y: alto, z: 0 }), b = tentar(() => p.dimension.getBlockFromRay(c, d, { maxDistance: q, includeLiquidBlocks: false, includePassableBlocks: false }), "raio da cena");
  cena(p, soma(c, d, b ? Math.max(2.5, tam(sub(b.block.center(), c)) - 1.4) : q), c, 0.15);
}
export function soltarCamera(p) { if (!est(p).cam) return; est(p).cam = undefined; tentar(() => p.camera.clear(), "câmera"); }
