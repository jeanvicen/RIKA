// Cutscene: câmera livre em volta do jogador, com corte suave, título e devolução garantida.
import { world, system, EasingType } from "@minecraft/server";
import { J, tenta, roda, depois, agora, ef, deGiro, soma, sobe, rgbDe } from "./base.js";
const quadros = [{ a: 25, d: 2.1, y: 1.5, t: 0 }, { a: -50, d: 3.2, y: 0.9, t: 1.5 }, { a: 10, d: 6.5, y: 3.4, t: 1.4 }];
/** devolve quantos ticks dura (0 = sem cena) */
export function cena(p, titulo, sub, cor, k = 1) {
  const j = J(p); if (!j.d.cf.cena || p.getComponent("minecraft:riding")) { tenta(() => p.onScreenDisplay.setTitle(titulo, { subtitle: sub, fadeInDuration: 4, stayDuration: 34, fadeOutDuration: 12 })); return 0; }
  const base = { ...p.location }, yaw = p.getRotation().y, olha = () => sobe(p.isValid ? p.location : base, 1.2), dura = 76, c = rgbDe(cor); j.cena = agora() + dura; j.seguro = Math.max(j.seguro, agora() + dura + 10); ef(p, "slowness", dura, 9);
  const em = (q) => { const pos = soma(sobe(base, q.y * k), deGiro(yaw + q.a), q.d * k); return roda("lugar da câmera", () => { const de = olha(), v = { x: pos.x - de.x, y: pos.y - de.y, z: pos.z - de.z }, n = Math.hypot(v.x, v.y, v.z), h = p.dimension.getBlockFromRay(de, v, { maxDistance: n, includePassableBlocks: false }); if (!h) return pos; const at = { x: h.block.x + h.faceLocation.x, y: h.block.y + h.faceLocation.y, z: h.block.z + h.faceLocation.z }, f = Math.max(0.5, Math.hypot(at.x - de.x, at.y - de.y, at.z - de.z) - 0.4) / n; return soma(de, v, f); }, pos); };
  roda("cena", () => {
    p.camera.fade({ fadeColor: c, fadeTime: { fadeInTime: 0.1, holdTime: 0.05, fadeOutTime: 0.35 } }); p.camera.setCamera("minecraft:free", { location: em(quadros[0]), facingLocation: olha() }); let t = 4;
    for (const q of quadros.slice(1)) { const at = t; t += q.t * 20; depois(at, () => { if (p.isValid && J(p).cena) p.camera.setCamera("minecraft:free", { location: em(q), facingLocation: olha(), easeOptions: { easeTime: q.t, easeType: EasingType.InOutSine } }); }, "cena"); }
    depois(38, () => tenta(() => p.onScreenDisplay.setTitle(titulo, { subtitle: sub, fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 10 })));
    depois(dura, () => solta(p));
  }); return dura;
}
export function solta(p) { const j = J(p); if (!j.cena) return; j.cena = 0; tenta(() => p.camera.clear()); tenta(() => p.removeEffect("slowness")); }
world.afterEvents.playerSpawn.subscribe(({ player }) => tenta(() => { J(player).cena = 0; player.camera.clear(); }));
world.afterEvents.entityDie.subscribe(({ deadEntity: e }) => { if (e.typeId === "minecraft:player") tenta(() => solta(e)); }, { entityTypes: ["minecraft:player"] });
