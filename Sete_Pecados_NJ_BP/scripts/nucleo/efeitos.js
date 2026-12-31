// Efeitos: partículas próprias e peças 3D (círculos, esferas, raios...) com vida contada, para nada sobrar no mundo.
import { world, system, MolangVariableMap } from "@minecraft/server";
import { N, DIMS, tentar, cada, agora, daqui } from "./base.js";

/** cor das peças 3D (índice da textura) e das partículas (rgb) */
export const COR = { roxo: [0, 0.75, 0.32, 1], fogo: [1, 1, 0.42, 0.1], gelo: [2, 0.36, 0.74, 1], raio: [3, 1, 0.84, 0.24], veneno: [4, 0.45, 0.9, 0.2], sangue: [5, 0.95, 0.12, 0.28], fada: [2, 0.4, 0.95, 0.5], ouro: [1, 1, 0.8, 0.3],
  terra: [6, 0.62, 0.45, 0.3], treva: [7, 0.4, 0.08, 0.6], luz: [8, 1, 0.94, 0.7], rosa: [9, 1, 0.42, 0.74], sol: [10, 1, 0.62, 0.16], vapor: [8, 0.92, 0.94, 1] };
/** índice dos círculos: 0 estrela roxa, 1 relógio dourado, 2 flor verde, 3 maldição, 4 estrela azul, 5 trísceles, 6 sol, 7 estrela rosa, 8 terra, 9 treva */
export const CIRCULO = { roxo: 0, relogio: 1, flor: 2, maldicao: 3, azul: 4, deusa: 5, sol: 6, rosa: 7, terra: 8, treva: 9 };

export function part(dim, nome, loc, cor = "roxo", n = 12, raio = 1) {
  tentar(() => {
    const c = COR[cor] ?? COR.roxo, m = new MolangVariableMap();
    m.setFloat("variable.r", c[1]); m.setFloat("variable.g", c[2]); m.setFloat("variable.b", c[3]); m.setFloat("variable.n", n); m.setFloat("variable.raio", raio);
    dim.spawnParticle(N + nome, loc, m);
  });
}
export const som = (dim, id, loc, volume = 1, pitch = 1) => tentar(() => dim.playSound(id, loc, { volume, pitch }));

const vivos = new Map();   // id -> { e, nasceu, fim }
/** cria uma peça 3D. o = { yaw, pitch, escala, vida (s), cor (índice), comp } */
export function peca(dim, tipo, loc, o = {}) {
  return tentar(() => {
    if (vivos.size > 200) return undefined;                       // teto geral: visual nunca pesa mais que o jogo
    const e = dim.spawnEntity(N + tipo, loc, { initialRotation: o.yaw ?? 0 });
    vivos.set(e.id, { e, nasceu: agora(), fim: agora() + Math.min(o.vida ?? 3, 3600) * 20 + 2 });
    e.setProperty(N + "vida", o.vida ?? 3); e.setProperty(N + "escala", o.escala ?? 1); e.setProperty(N + "cor", o.cor ?? 0);
    if (o.pitch) e.setProperty(N + "inclina", Math.max(-180, Math.min(180, o.pitch)));
    if (o.comp) e.setProperty(N + "comp", Math.min(64, o.comp));
    return e;
  });
}
export const mexe = (e, loc, yaw, pitch) => tentar(() => { e.teleport(loc, yaw === undefined ? {} : { rotation: { x: 0, y: yaw } }); if (pitch !== undefined) e.setProperty(N + "inclina", Math.max(-180, Math.min(180, pitch))); });
/** estica a vida de uma peça que está sendo sustentada */
export function renova(e, segundos) { const v = e && vivos.get(e.id); if (!v) return; v.fim = agora() + segundos * 20 + 2; tentar(() => e.setProperty(N + "vida", (agora() - v.nasceu) / 20 + segundos)); }
/** encolhe e some */
export function apaga(e) {
  const v = e && vivos.get(e.id); if (!v) return;
  tentar(() => e.setProperty(N + "vida", (agora() - v.nasceu) / 20 + 0.22)); v.fim = Math.min(v.fim, agora() + 7);
}
cada(4, () => { const t = agora(); for (const [id, v] of vivos) if (t >= v.fim) { vivos.delete(id); tentar(() => v.e.remove()); } });

// sobras de um mundo fechado no meio da magia
export const visual = (e) => tentar(() => e.typeId.startsWith(N) && e.typeId !== N + "aldan", false);
const varre = () => { for (const d of DIMS) for (const e of tentar(() => world.getDimension(d).getEntities({ families: ["nj7p_visual"] }), [])) if (visual(e) && !vivos.has(e.id)) tentar(() => e.remove()); };
world.afterEvents.worldLoad.subscribe(() => daqui(20, varre));
world.afterEvents.entityLoad.subscribe(({ entity }) => { if (visual(entity) && !vivos.has(entity.id)) system.run(() => tentar(() => entity.remove())); });

const FICA = new Set(["senta", "agarra", "gig_parado", "gig_anda", "gig_corre"]);                        // poses que ficam até outra animação entrar no mesmo controle
export const gesto = (p, nome, mistura = 0.2, controle = "nj7p_gesto") => tentar(() => p.playAnimation("animation.nj7p.p." + nome, { blendOutTime: mistura, controller: controle, ...(FICA.has(nome) ? { stopExpression: "0" } : {}) }));
export const paraGesto = (p, controle = "nj7p_gesto") => tentar(() => p.playAnimation("animation.nj7p.nada", { blendOutTime: 0.25, controller: controle }));
