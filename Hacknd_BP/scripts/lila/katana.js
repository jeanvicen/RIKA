// Katana da Maldição — energia amaldiçoada com combo.
// Cada acerto seguido (dentro de 3 s do anterior) sobe o combo (máx. x10):
//   x1–x2: explosão roxa/preta no alvo;
//   x3–x4: + dano mágico (5 por nível de combo) e explosão maior;
//   x5+: dispara uma onda de energia amaldiçoada em linha reta (roxa/preta),
//        que atravessa e machuca tudo no caminho — alcance e dano crescem com o combo.
// Parou de bater por mais de 3 s: o combo zera.
import { EntityDamageCause, system } from "@minecraft/server";
import { particle } from "./anim.js";

const KATANA = "lila:curse_katana";
const COMBO_WINDOW = 60; // ticks (3 s) entre acertos para manter o combo
const MAX_COMBO = 10;
const WAVE_MIN_COMBO = 5;
const combos = new Map(); // playerId -> { n, last }

/** Acertou algo com a katana: atualiza o combo e solta a energia amaldiçoada. */
export function katanaHit(player, target) {
  try {
    if (!player?.isValid || !target?.isValid) return;
    const held = player.getComponent("minecraft:inventory")?.container?.getItem(player.selectedSlotIndex);
    if (!held || held.typeId !== KATANA) return;
    const now = system.currentTick;
    const prev = combos.get(player.id);
    const n = prev && now - prev.last <= COMBO_WINDOW ? Math.min(prev.n + 1, MAX_COMBO) : 1;
    combos.set(player.id, { n, last: now });

    const dim = player.dimension;
    const at = { x: target.location.x, y: target.location.y + 1, z: target.location.z };
    particle(dim, "lila:curse_slash", at);
    if (n >= 3) {
      particle(dim, "lila:curse_burst", at);
      if (target.isValid) {
        // dano extra da energia (mágico, ignora armadura): 5 por nível de combo
        target.applyDamage(5 * n, { cause: EntityDamageCause.magic, damagingEntity: player });
      }
    }
    if (n >= WAVE_MIN_COMBO) fireWave(player, n);
    if (n >= 2) {
      try {
        player.onScreenDisplay.setActionBar(
          `§5Energia Amaldiçoada §dCombo x${n}` + (n >= WAVE_MIN_COMBO ? " §8— onda roxa!" : "")
        );
      } catch {
        /* sem tela: ignora */
      }
    }
  } catch {
    /* nunca quebra o jogo por causa da katana */
  }
}

/** Onda de energia roxa/preta em linha reta, a partir do olhar do jogador. */
function fireWave(player, n) {
  try {
    const dim = player.dimension;
    const dir = player.getViewDirection();
    const head = player.getHeadLocation();
    const range = 4 + n; // x5 = 9 blocos, x10 = 14 blocos
    const waveDamage = 6 + 3 * n; // x5 = 21, x10 = 36 (por alvo, além do golpe)
    const hit = new Set();
    for (let step = 1; step <= range; step++) {
      const p = { x: head.x + dir.x * step, y: head.y + dir.y * step, z: head.z + dir.z * step };
      particle(dim, "lila:curse_slash", p);
      if (step % 2 === 0) particle(dim, "lila:vfx_slash", p);
      for (const e of dim.getEntities({ location: p, maxDistance: 1.5 })) {
        if (e.id === player.id || hit.has(e.id) || !e.isValid) continue;
        if (e.typeId === "minecraft:item" || e.typeId === "minecraft:xp_orb") continue;
        hit.add(e.id);
        e.applyDamage(waveDamage, { cause: EntityDamageCause.magic, damagingEntity: player });
        e.applyKnockback({ x: dir.x * 0.9, z: dir.z * 0.9 }, 0.5);
      }
    }
    try {
      dim.playSound("mob.warden.sonic_boom", head, { volume: 0.3 + n * 0.05, pitch: Math.max(0.6, 1.2 - n * 0.03) });
    } catch {
      /* som inexistente em alguma versão: ignora */
    }
  } catch {
    /* nunca quebra o jogo por causa da katana */
  }
}

/** Limpa combos vencidos (chamado a cada 20 ticks pelo main.js). */
export function katanaTick() {
  const now = system.currentTick;
  for (const [id, c] of combos) {
    if (now - c.last > COMBO_WINDOW) combos.delete(id);
  }
}
