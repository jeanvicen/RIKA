// Câmera que acompanha os corpos grandes sem entrar na parede.
import { tentar, soma, acima, est, tam, sub } from "./nucleo.js";
export function seguir(p, alto, longe, centro = p.location) {
  const d = p.getViewDirection(), alvo = acima(centro, alto), atras = { x: -d.x, y: Math.max(-0.05, -d.y * 0.75 + 0.16), z: -d.z }; let n = longe;
  const b = tentar(() => p.dimension.getBlockFromRay(alvo, atras, { maxDistance: longe, includeLiquidBlocks: false, includePassableBlocks: false }), "raio da câmera"); if (b) n = Math.max(2.5, tam(sub(b.block.center(), alvo)) - 1.4);
  est(p).cam = true; tentar(() => p.camera.setCamera("minecraft:free", { location: soma(alvo, atras, n), facingLocation: alvo, easeOptions: { easeTime: 0.15, easeType: /** @type {any} */ ("Linear") } }), "câmera");
}
export function soltarCamera(p) { if (!est(p).cam) return; est(p).cam = undefined; tentar(() => p.camera.clear(), "câmera"); }
