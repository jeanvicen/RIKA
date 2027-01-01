// Ferramentas comuns: vetor, tempo, partículas, sons e peças de efeito.
import { world, system, MolangVariableMap, CameraShakeType } from "@minecraft/server";
export const N = "monarca:", ROXO = "§5", LILAS = "§d";
export const tentar = (f, senao) => { try { return f(); } catch { return senao; } };
export const agora = () => system.currentTick;
export const jogadores = () => world.getAllPlayers().filter((p) => p?.isValid);
export const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const menos = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const tam = (v) => Math.hypot(v.x, v.y, v.z);
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const norma = (v) => { const t = tam(v) || 1; return { x: v.x / t, y: v.y / t, z: v.z / t }; };
export const alto = (v, h) => ({ x: v.x, y: v.y + h, z: v.z });
export const frente = (p) => { const r = (p.getRotation().y * Math.PI) / 180; return { x: -Math.sin(r), y: 0, z: Math.cos(r) }; };
export const sorte = (a, b) => a + Math.random() * (b - a);
export const vivo = (e) => !!e?.isValid && (e.getComponent("minecraft:health")?.currentValue ?? 0) > 0;
/** acha um piso com espaço para ficar em pé perto da altura pedida */
export function chao(dim, v, cima = 3, baixo = 8) {
  for (let d = 0; d <= cima + baixo; d++) {
    const dy = d <= cima ? [0, 1, 2, 3][d] : cima - d, b = tentar(() => dim.getBlock({ x: v.x, y: v.y + dy, z: v.z }));
    if (!b) continue;
    const livre = (q) => q && (q.isAir || (!q.isSolid && !q.isLiquid)), solo = b.below();
    if (livre(b) && livre(b.above()) && solo && !livre(solo)) return { x: v.x, y: b.location.y, z: v.z };
  }
  return undefined;
}
export function part(dim, nome, loc, v = {}) {
  tentar(() => { const m = new MolangVariableMap(); m.setFloat("variable.n", v.n ?? 8); m.setFloat("variable.raio", v.raio ?? 1); dim.spawnParticle(N + nome, loc, m); });
}
export const som = (dim, nome, loc, volume = 1, pitch = 1) => tentar(() => dim.playSound(N.replace(":", ".") + nome, loc, { volume, pitch }));
export const somDe = (p, nome, volume = 1, pitch = 1) => tentar(() => p.playSound(N.replace(":", ".") + nome, { volume, pitch }));
export const treme = (p, intensity = 0.25, duration = 0.4) => tentar(() => p.camera.addShake({ type: CameraShakeType.Positional, intensity, duration }));
export const gesto = (p, nome) => tentar(() => p.playAnimation("animation.monarca.dono." + nome, { controller: "monarca_gesto", blendOutTime: 0.2 }));
export const aviso = (p, t) => tentar(() => p.onScreenDisplay.setActionBar(t));
const pecas = new Set();
export const ehPeca = (e) => pecas.has(e.id);
/** peça de efeito que se desfaz sozinha; vida em segundos, escala em blocos de raio */
export function peca(dim, nome, loc, { escala = 1, vida = 2, giro = 0 } = {}) {
  return tentar(() => {
    const e = dim.spawnEntity(N + nome, loc, { initialRotation: giro }); pecas.add(e.id);
    e.setProperty(N + "escala", escala); e.setProperty(N + "vida", vida);
    system.runTimeout(() => { pecas.delete(e.id); if (e.isValid) e.remove(); }, Math.ceil(vida * 20)); return e;
  });
}
export const espera = (t, f) => system.runTimeout(f, Math.max(1, Math.round(t)));
