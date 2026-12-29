import { world, system, MolangVariableMap, EntityDamageCause, CameraShakeType, GameMode, PlayerPermissionLevel, CommandPermissionLevel } from "@minecraft/server";
import { cfg } from "./config.js";

export const NS = "njarsenal";
export const DOMINIO = `${NS}:dominio`;

// ---------- vetores ----------
export const soma = (a, b) => ({ x: a.x + b.x, y: a.y + b.y, z: a.z + b.z });
export const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const mul = (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k });
export const tam = (a) => Math.hypot(a.x, a.y, a.z);
export const dist = (a, b) => tam(sub(a, b));
export const norm = (a) => { const t = tam(a) || 1; return mul(a, 1 / t); };
export const limita = (v, a, b) => Math.max(a, Math.min(b, v));
export const sorteia = (a, b) => a + Math.random() * (b - a);
export const espalha = (p, r) => ({ x: p.x + sorteia(-r, r), y: p.y + sorteia(-r, r), z: p.z + sorteia(-r, r) });

// ---------- efeitos ----------
export function part(dim, nome, pos, cor = [1, 1, 1], tamanho = 1, dir) {
  try {
    const m = new MolangVariableMap();
    m.setColorRGB("variable.cor", { red: cor[0], green: cor[1], blue: cor[2] });
    m.setFloat("variable.tam", tamanho);
    if (dir) m.setVector3("variable.dir", dir);
    dim.spawnParticle(`${NS}:${nome}`, pos, m);
  } catch { /* chunk descarregado */ }
}
export function som(dim, nome, pos, volume = 1, pitch = 1) {
  try { dim.playSound(`${NS}.${nome}`, pos, { volume, pitch }); } catch { /* idem */ }
}
export function somPara(p, nome, volume = 1, pitch = 1) {
  try { p.playSound(`${NS}.${nome}`, { volume, pitch }); } catch { /* saiu */ }
}
/** Chão tremendo: câmera de todo mundo perto, mais forte no centro. */
export function tremor(dim, pos, raio, forca, segundos) {
  try {
    for (const p of dim.getPlayers({ location: pos, maxDistance: raio })) {
      const k = 1 - dist(p.location, pos) / raio * 0.8;
      p.camera.addShake({ intensity: limita(forca * k, 0.01, 3), duration: segundos, type: CameraShakeType.Positional });
      if (forca > 0.5) p.camera.addShake({ intensity: limita(forca * k * 0.5, 0.01, 2), duration: segundos, type: CameraShakeType.Rotational });
    }
  } catch { /* nada */ }
}
export function barra(p, texto) { try { p.onScreenDisplay.setActionBar(texto); } catch { /* saiu */ } }
export function gesto(p, nome) {
  try { p.playAnimation(`animation.${NS}.${nome}`, { controller: `${NS}_gesto`, blendOutTime: 0.2, stopExpression: "q.any_animation_finished" }); } catch { /* saiu */ }
}

// ---------- quem é quem ----------
const FORA = { excludeFamilies: [NS, "inanimate"] };
const IGNORA = new Set(["minecraft:item", "minecraft:xp_orb", "minecraft:npc", "minecraft:armor_stand", "minecraft:ender_crystal"]);
export function vida(e) { try { return e.getComponent("minecraft:health"); } catch { return undefined; } }
export function vivo(e) {
  try { return !!e && e.isValid && !IGNORA.has(e.typeId) && (vida(e)?.currentValue ?? 0) > 0; } catch { return false; }
}
export function criativo(p) { const m = p.getGameMode(); return m === GameMode.Creative; }
/** Jogador que não leva dano: Criativo, Espectador ou PvP desligado. */
function intocavel(e, dono) {
  if (e.typeId === "minecraft:player") {
    const m = e.getGameMode();
    return m === GameMode.Creative || m === GameMode.Spectator || !world.gameRules.pvp;
  }
  try { return !!dono && e.getComponent("minecraft:tameable")?.tamedToPlayerId === dono.id; } catch { return false; }
}
export function miravel(e, dono) {
  if (!vivo(e) || e.id === dono.id) return false;
  if (e.typeId === "minecraft:player" && e.getGameMode() === GameMode.Spectator) return false;
  return true;
}
export function perto(dim, pos, raio, dono) {
  try { return dim.getEntities({ location: pos, maxDistance: raio, ...FORA }).filter((e) => e.id !== dono?.id && vivo(e)); } catch { return []; }
}
export function centro(e) {
  const a = e.location, c = e.getHeadLocation();
  return { x: a.x, y: a.y + Math.max(0.3, (c.y - a.y) * 0.62), z: a.z };
}
export function operador(p) {
  try { return p.playerPermissionLevel === PlayerPermissionLevel.Operator || p.commandPermissionLevel >= CommandPermissionLevel.GameDirectors; } catch { return false; }
}
export function podeUsar(p) {
  const ok = cfg.quemUsa === 0 || (cfg.quemUsa === 1 && criativo(p)) || (cfg.quemUsa === 2 && operador(p));
  if (!ok) barra(p, cfg.quemUsa === 1 ? "§cPoderes liberados só no modo Criativo" : "§cPoderes liberados só para operadores");
  return ok;
}

// ---------- dano exato ----------
/** Tira exatamente `total` de vida, sem armadura nem tempo de invencibilidade reduzirem. Devolve o dano feito. */
export function ferir(alvo, total, dono, causa = EntityDamageCause.entityExplosion) {
  try {
    if (!vivo(alvo) || (dono && alvo.id === dono.id) || intocavel(alvo, dono)) return 0;
    const h = vida(alvo), antes = h.currentValue, resta = antes - total;
    const quem = dono?.isValid ? { cause: causa, damagingEntity: dono } : { cause: causa };
    if (resta > 0) {
      alvo.applyDamage(1, quem);                       // pisca vermelho, som e o mob fica bravo com o dono
      if (alvo.isValid) vida(alvo)?.setCurrentValue(resta);
      return total;
    }
    alvo.applyDamage(Math.ceil(antes) * 20 + 200, quem);   // golpe final com crédito (drops e XP)
    if (vivo(alvo) && alvo.typeId !== "minecraft:player" && vida(alvo).currentValue >= antes) alvo.kill();
    return antes;
  } catch { return 0; }
}
export function empurra(e, dir, h, v) {
  try {
    if (e.typeId === "minecraft:player") e.applyKnockback({ x: dir.x * h, z: dir.z * h }, v);
    else e.applyImpulse({ x: dir.x * h * 0.6, y: v, z: dir.z * h * 0.6 });
  } catch { /* imune */ }
}

// ---------- explosão ----------
let cota = 0;
system.runInterval(() => { cota = 0; }, 2);
/** Explosão visual em camadas (não quebra bloco). t = raio aproximado. */
export function explode(dim, p, t, cor = [1, 0.6, 0.2], comSom = true) {
  const cheio = cfg.efeitosCompletos && ++cota <= 7;
  part(dim, "clarao", p, [1, 0.92, 0.7], t * 1.8);
  part(dim, "fogo", p, cor, t * 0.8);
  part(dim, "onda", { x: p.x, y: p.y + 0.15, z: p.z }, cor, t * 1.5);
  part(dim, "fumaca", { x: p.x, y: p.y + t * 0.3, z: p.z }, cor, t * 0.8);
  if (cheio) {
    part(dim, "brasas", p, cor, limita(t * 0.45, 0.8, 2.6));
    part(dim, "destrocos", p, cor, limita(t * 0.35, 0.7, 2));
    if (t >= 3.5) { part(dim, "poeira", p, cor, t); part(dim, "cogumelo", p, cor, t * 0.7); }
  }
  if (comSom) som(dim, "explosao", p, limita(t / 2.2, 0.7, 4), sorteia(0.85, 1.15));
}
