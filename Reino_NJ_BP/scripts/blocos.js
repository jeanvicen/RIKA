// O que pode ser quebrado, quanto demora e o que nunca se toca.
import { world } from "@minecraft/server";
import { cfg, era } from "./config.js";
import { chave, tentar } from "./util.js";

/* Nada que guarde item, nada de bloco de sistema. O nome é a segunda trava: vale mesmo se o componente de inventário falhar. */
const PROIBIDO = /bedrock|barrier|command|structure|portal|obsidian|reinforced|jigsaw|light_block|chest|barrel|shulker|hopper|furnace|smoker|dropper|dispenser|crafter|brewing|jukebox|lectern|bookshelf|shelf|decorated_pot|frame|beacon|spawner|vault|bed$|respawn_anchor|campfire|water|lava|armor_stand/;
const VIDRO = ["minecraft:glass", "minecraft:glass_pane", "minecraft:iron_bars"];
export const VIDROS = [...VIDRO, ...["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"].flatMap((c) => [`minecraft:${c}_stained_glass`, `minecraft:${c}_stained_glass_pane`])];

const VAZADO = /air$|grass$|fern|flower|torch|carpet|rail|button|lever|sapling|sign|vine|snow_layer|redstone|pressure_plate|tulip|dandelion|poppy|bush|roots|mushroom$|tripwire|cave_vines|lichen/;
/* A API estável não tem "bloco é sólido" (isSolid ainda é beta), por isso a lista. */
export const solido = (b) => !!b && !b.isAir && !b.isLiquid && !(VAZADO.test(b.typeId) && b.typeId !== "minecraft:grass_block");
export const livre = (b) => !!b && !solido(b) && !b.isLiquid;

export function podeQuebrar(b) {
  if (!cfg.destruicao || !world.gameRules.mobGriefing || !solido(b)) return false;
  if (PROIBIDO.test(b.typeId)) return false;
  return !tentar(() => b.getComponent("minecraft:inventory"), undefined, "inventario");
}

/** @type {[RegExp, number][]} */
const DUREZA = [[/door|trapdoor/, 50], [/glass|ice|leaves|wool|hay|melon|pumpkin/, 10], [/dirt|sand|gravel|grass|mud|clay|podzol|mycelium|snow|farmland/, 14], [/planks|log|wood|fence|stairs|slab|stem|bamboo/, 40], [/iron|diamond|gold|netherite|emerald|copper|ancient/, 110], [/deepslate|brick|concrete|end_stone/, 80]];
/* em ticks; era melhor, ferramenta melhor */
export function tempoDe(b, papel) {
  const base = DUREZA.find(([r]) => r.test(b.typeId))?.[1] ?? 60;
  return Math.max(6, Math.round(base * (papel === "engenheiro" ? 1 : 1.8) * [1.4, 1, 0.75, 0.55, 0.4][Math.max(0, era())]));
}

/* dois mobs não gastam tempo no mesmo bloco */
const reservas = new Map();
export const reservado = (p) => reservas.has(chave(p));
export const reserva = (p, id) => reservas.set(chave(p), id);
export const libera = (p) => reservas.delete(chave(p));
