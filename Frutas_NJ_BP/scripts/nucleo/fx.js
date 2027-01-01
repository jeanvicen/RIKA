// Efeitos: peças 3D, partículas, som, tremor de câmera e animação. Tudo com teto, para não travar o celular.
import { world, MolangVariableMap, CameraShakeType } from "@minecraft/server";
import { NS, roda, tenta, agora, J, jogadores, cada, corDe, rgbDe, opcoes, giro, soma, vezes, dist, lim, avisa } from "./base.js";
const TETO = 56, vivas = new Map();
/** solta uma peça 3D. o = { cor, escala, vida (s), dir ou yaw/pitch, comp, essencial } */
export function peca(dim, nome, pos, o = {}) {
  if (vivas.size >= (o.essencial ? TETO + 12 : TETO)) return null;
  const g = o.dir ? giro(o.dir) : { y: o.yaw ?? 0, x: o.pitch ?? 0 };
  return roda("peca " + nome, () => {
    const e = dim.spawnEntity(NS + "fx_" + nome, pos, { initialPersistence: false, initialRotation: g.y }), vida = o.vida ?? 1;
    e.setRotation({ x: 0, y: g.y }); e.setProperty(NS + "cor", typeof o.cor === "number" ? o.cor : corDe(o.cor ?? "nuvem")); e.setProperty(NS + "escala", lim(o.escala ?? 1, 0.05, 24)); e.setProperty(NS + "vida", vida);
    if (g.x) e.setProperty(NS + "inclina", lim(g.x, -180, 180)); if (o.comp !== undefined) e.setProperty(NS + "comp", lim(o.comp, 0, 64));
    vivas.set(e.id, { e, ate: agora() + Math.ceil(vida * 20) + 2 }); return e;
  }, null);
}
export const ajusta = (e, k, v) => { if (e?.isValid) tenta(() => e.setProperty(NS + k, v)); };
export const leva = (e, pos, dir) => { if (e?.isValid) tenta(() => e.teleport(pos, dir ? { rotation: { x: 0, y: giro(dir).y } } : undefined)); };
export const tira = (e) => { if (!e) return; vivas.delete(e.id); tenta(() => { if (e.isValid) e.remove(); }); };
export const pecasVivas = () => vivas.size;
cada(2, "limpar peças", (t) => { for (const [id, v] of vivas) if (t >= v.ate || !v.e.isValid) { vivas.delete(id); if (v.e.isValid) tenta(() => v.e.remove()); } });
// sobra de quando o mundo fechou no meio de um golpe
world.afterEvents.entityLoad.subscribe(({ entity: e }) => tenta(() => { if (e.typeId.startsWith(NS + "fx_") && !vivas.has(e.id)) e.remove(); }));

let tPart = 0, nPart = 0;
/** partícula: cor por nome (paleta das peças) ou {red,green,blue} */
export function part(dim, id, pos, cor = "nuvem", n = 6, raio = 0.5) {
  const t = agora(); if (t !== tPart) { tPart = t; nPart = 0; } if (++nPart > (opcoes().leve ? 6 : 14)) return;
  tenta(() => { const v = new MolangVariableMap(); v.setColorRGB("variable.cor", typeof cor === "string" ? rgbDe(cor) : cor); v.setFloat("variable.n", lim(Math.round(opcoes().leve ? n / 2 : n), 1, 24)); v.setFloat("variable.raio", raio); dim.spawnParticle(NS + id, pos, v); });
}
export const som = (dim, id, pos, vol = 1, tom = 1) => tenta(() => dim.playSound(id.includes(".") ? id : "frutasnj." + id, pos, { volume: vol, pitch: tom }));
/** câmera treme para quem está perto, mais fraco de longe */
export function treme(dim, pos, forca, dur, raio = 28) {
  if (forca <= 0) return;
  for (const p of jogadores()) { if (p.dimension.id !== dim.id || !J(p).d.cf.tremor) continue; const d = dist(p.location, pos); if (d > raio) continue; roda("tremor", () => p.camera.addShake({ duration: dur, intensity: lim(forca * (1 - d / (raio * 1.15)), 0.02, 2), type: CameraShakeType.Rotational })); }
}
export const gesto = (p, nome, sai = 0.25) => tenta(() => p.playAnimation("animation.frutasnj.g." + nome, { blendOutTime: sai, controller: "frutasnj" }));
/** linha de partículas entre dois pontos */
export function risco(dim, a, b, id, cor, passos = 5, n = 2, raio = 0.2) { for (let i = 0; i <= passos; i++) part(dim, id, { x: a.x + (b.x - a.x) * i / passos, y: a.y + (b.y - a.y) * i / passos, z: a.z + (b.z - a.z) * i / passos }, cor, n, raio); }
/** estouro padrão: clarão, faísca e poeira no chão */
export function estouro(dim, pos, cor, raio, cor2) { part(dim, "clarao", pos, cor, 1, raio); part(dim, "faisca", pos, cor, 10 + raio * 2, raio * 0.25); part(dim, "fumaca", pos, cor2 ?? "pedra", 6, raio * 0.4); part(dim, "onda", pos, cor, 1, raio * 1.2); }
