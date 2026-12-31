// Esquiva: 50% por padrão (configurável), com corpo saindo do lugar de verdade. Queda, fogo, vazio e fome não se esquivam.
import { world, system, EntityDamageCause as C } from "@minecraft/server";
import { N, tentar, est, ativo, podeAgir, agora, ladoDe, cabe } from "./base.js";
import { gesto, som } from "./efeitos.js";
import { portao, certeiro } from "./combate.js";
import { voando } from "./voo.js";

const GOLPES = new Set([C.entityAttack, C.projectile, C.magic, C.ramAttack, C.sonicBoom, C.maceSmash]);
export const chance = () => { const v = tentar(() => world.getDynamicProperty(N + "esquiva")); return typeof v === "number" ? v : 50; };
export const defineChance = (n) => world.setDynamicProperty(N + "esquiva", Math.max(0, Math.min(100, Math.round(n))));
export const ligada = (p) => p.getDynamicProperty(N + "sem_esquiva") !== true;
export const alterna = (p) => { const v = ligada(p); p.setDynamicProperty(N + "sem_esquiva", v ? true : undefined); return !v; };

// intocável por um instante (Dança das Fadas, resgate do Aldan)
portao(({ vitima: p, agressor }) => !!agressor && p.typeId === "minecraft:player" && (est(p).intocavel ?? 0) > agora(), 1);

portao(({ vitima: p, agressor, causa }) => {
  if (p.typeId !== "minecraft:player" || !agressor || agressor.id === p.id || !GOLPES.has(causa) || certeiro.has(p.id)) return false;
  const x = ativo(p); if (!x || !ligada(p) || !podeAgir(p) || est(p).canta) return false;
  if (Math.random() * 100 >= chance() * (tentar(() => x.chanceEsquiva?.(p)) ?? 1)) return false;
  system.run(() => tentar(() => desvia(p, x))); return true;
}, 6);

function desvia(p, x) {
  const s = est(p); if (agora() - (s.desviou ?? -99) < 6) return; s.desviou = agora();
  const l = p.location, L = ladoDe(p); let lado = Math.random() < 0.5 ? 1 : -1;
  if (!cabe(p.dimension, { x: l.x + L.dx * lado * 1.5, y: l.y + 0.1, z: l.z + L.dz * lado * 1.5 })) lado = -lado;     // não se joga contra a parede
  gesto(p, lado > 0 ? "esquiva_d" : "esquiva_e", 0.15);
  if (!voando(p)) tentar(() => p.applyKnockback({ x: L.dx * lado * 0.95, z: L.dz * lado * 0.95 }, p.isOnGround ? 0.16 : 0.02)); else { s.voo.x += L.dx * lado * 0.7; s.voo.z += L.dz * lado * 0.7; }
  som(p.dimension, "mace.smash_air", l, 0.35, 1.7); tentar(() => x.aoEsquivar?.(p, lado));
}
