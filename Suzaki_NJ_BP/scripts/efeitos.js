// Efeitos: partículas próprias e peças 3D (círculos, esferas, raios...) com vida contada, para nada sobrar no mundo.
import { world, system, MolangVariableMap } from "@minecraft/server";
import { N, DIMS, tentar, cada, agora, daqui } from "./base.js";

/** cor das peças 3D (índice da textura) e das partículas (rgb) */
export const COR = { brasa: [0, 0.16, 0.55, 1], furia: [1, 1, 0.24, 0.1], jade: [2, 0.12, 0.88, 0.55], ouro: [3, 1, 0.74, 0.18], sombra: [4, 0.46, 0.24, 1], vidro: [5, 0.6, 0.88, 1], fumaca: [4, 0.2, 0.22, 0.28], terra: [3, 0.42, 0.3, 0.2] };

export function part(dim, nome, loc, cor = "brasa", n = 12, raio = 1, dir = undefined) {
  tentar(() => {
    const c = COR[cor] ?? COR.brasa, m = new MolangVariableMap();
    m.setFloat("variable.r", c[1]); m.setFloat("variable.g", c[2]); m.setFloat("variable.b", c[3]); m.setFloat("variable.n", n); m.setFloat("variable.raio", raio);
    if (dir) { m.setFloat("variable.dx", dir.x); m.setFloat("variable.dy", dir.y); m.setFloat("variable.dz", dir.z); }
    dim.spawnParticle(N + nome, loc, m);
  });
}
/** sons próprios: som(dim, "corte", ...) toca njsz.corte */
export const som = (dim, id, loc, volume = 1, pitch = 1) => tentar(() => dim.playSound("njsz." + id, loc, { volume, pitch }));

const vivos = new Map();   // id -> { e, nasceu, fim }
/** cria uma peça 3D. o = { yaw, pitch, escala, vida (s), cor (índice), comp } */
export function peca(dim, tipo, loc, o = {}) {
  return tentar(() => {
    if (vivos.size > 160) return undefined;                       // teto geral: visual nunca pesa mais que o jogo
    const e = dim.spawnEntity(N + tipo, loc, { initialRotation: o.yaw ?? 0 });
    vivos.set(e.id, { e, nasceu: agora(), fim: agora() + Math.min(o.vida ?? 3, 3600) * 20 + 2 });
    e.setProperty(N + "vida", o.vida ?? 3); e.setProperty(N + "escala", o.escala ?? 1); e.setProperty(N + "cor", o.cor ?? 0);
    if (o.pitch) e.setProperty(N + "inclina", Math.max(-180, Math.min(180, o.pitch)));
    if (o.rola) e.setProperty(N + "rola", Math.max(-180, Math.min(180, o.rola)));
    if (o.sentido) e.setProperty(N + "sentido", o.sentido);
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
export const visual = (e) => tentar(() => e.typeId.startsWith(N), false);
const varre = () => { for (const d of DIMS) for (const e of tentar(() => world.getDimension(d).getEntities({ families: ["njsz_visual"] }), [])) if (visual(e) && !vivos.has(e.id)) tentar(() => e.remove()); };
world.afterEvents.worldLoad.subscribe(() => daqui(20, varre));
world.afterEvents.entityLoad.subscribe(({ entity }) => { if (visual(entity) && !vivos.has(entity.id)) system.run(() => tentar(() => entity.remove())); });

export const gesto = (p, nome, mistura = 0.2, controle = "njsz_gesto") => tentar(() => p.playAnimation("animation.njsz.p." + nome, { blendOutTime: mistura, controller: controle }));
export const paraGesto = (p, controle = "njsz_gesto") => tentar(() => p.playAnimation("animation.njsz.nada", { blendOutTime: 0.25, controller: controle }));
