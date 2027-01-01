// Exército completo: a lua negra abre, o chão racha e as fileiras sobem em ondas.
import { EasingType } from "@minecraft/server";
import { tentar, soma, alto, frente, part, somDe, som, treme, peca, gesto, espera, aviso } from "./base.js";
import { dados } from "./arsenal.js";
import { invoca, tropa, vagas } from "./sombras.js";
const filmando = new Set(); export const solta = (p) => { filmando.delete(p.id); tentar(() => p.camera.clear()); };
const livre = (d, v) => tentar(() => { const b = d.getBlock(v); return !b || b.isAir || !b.isSolid; }, true);
export function exercito(p) {
  const n = vagas(p), l = tropa(p, n); if (!l.length) { aviso(p, n ? "§7Ninguém descansando no Arsenal" : "§7O campo já está no limite"); return 0; }
  const d = p.dimension, o = { ...p.location }, f = frente(p), atras = soma(o, f, -7), fila = Math.ceil(l.length / 7), dur = 5 + Math.min(3, fila * 0.35); gesto(p, "exercito"); somDe(p, "exercito");
  peca(d, "fx_circulo", o, { escala: 3, vida: dur - 1 }); peca(d, "fx_lua", alto(soma(o, f, -15), 13), { escala: 4.2, vida: dur, giro: p.getRotation().y }); part(d, "nuvem", atras, { n: 24, raio: 7 }); part(d, "anel", o, { raio: 9 });
  for (let i = 0; i <= fila; i++) espera(18 + i * 10, () => { if (!p.isValid) return; const k = soma(o, f, -(3 + i * 2.3)); part(d, "fumaca", k, { n: 16, raio: 5 }); part(d, "alma", k, { n: 8, raio: 6 }); part(d, "anel", k, { raio: 7 }); treme(p, 0.2, 0.3); });
  if (dados(p).cfg.camera) {
    const c = [alto(soma(o, f, 3.6), 1.1), alto(soma(o, f, 8.5), 4.2), alto(soma(o, f, 10), 6.5)], alvo = [alto(o, 1.6), alto(atras, 1.5), alto(soma(o, f, -9), 2.5)];
    if (c.every((v) => livre(d, v))) { filmando.add(p.id); const vai = (i, t) => tentar(() => p.camera.setCamera("minecraft:free", { location: c[i], facingLocation: alvo[i], ...(t ? { easeOptions: { easeTime: t, easeType: EasingType.InOutSine } } : {}) })); tentar(() => p.camera.fade({ fadeColor: { red: 0.05, green: 0, blue: 0.1 }, fadeTime: { fadeInTime: 0.15, holdTime: 0.1, fadeOutTime: 0.5 } })); espera(3, () => vai(0, 0)); espera(16, () => vai(1, 2)); espera(58, () => vai(2, 2)); espera(dur * 20 - 10, () => p.isValid && filmando.has(p.id) && solta(p)); }
  }
  return invoca(p, l, { atraso: 20 });
}
