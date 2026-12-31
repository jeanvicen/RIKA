// Mudar alguém de mundo. Jogador vai direto; bicho viaja dentro de uma estrutura guardada,
// porque em parte das versões do jogo ele some ao ser teleportado para uma dimensão de mod.
import { world, system, StructureSaveMode } from "@minecraft/server";
import { N, JARDIM, ESPACO, tentar, bloco, registrar } from "./nucleo.js";
const CHAVE = N + "malas"; let malas, conta = 0; const chegou = new Map();
const ler = () => (malas ??= tentar(() => JSON.parse(String(world.getDynamicProperty(CHAVE) ?? "[]")), "malas") ?? []);
const gravar = () => tentar(() => world.setDynamicProperty(CHAVE, malas.length ? JSON.stringify(malas) : undefined), "malas");
const direto = (a, b) => a.id === b.id || [JARDIM, ESPACO].every((k) => a.id !== k && b.id !== k);
export function mudar(e, v, dim, giro = 0, ao = undefined) {
  if (!e?.isValid) return; const m = e.getComponent("minecraft:riding")?.entityRidingOn, op = { dimension: dim, rotation: { x: 0, y: giro } }; if (m?.isValid) tentar(() => m.getComponent("minecraft:rideable")?.ejectRider(e), "descer");
  if (e.typeId === "minecraft:player") { const vai = () => { if (e.isValid) { e.teleport(v, op); ao?.(e); } }; if (m) system.runTimeout(() => tentar(vai, "mudar de mundo"), 2); else vai(); return; }
  if (direto(e.dimension, dim)) { e.teleport(v, op); ao?.(e); return; }
  const marca = `njs_mala_${Date.now().toString(36)}_${conta++}`, id = N + marca.slice(4), d = e.dimension, antes = { ...e.location }, alto = { x: Math.floor(antes.x) + 0.5, y: Math.min(d.heightRange.max - 4, Math.floor(antes.y) + 44 + (conta % 20) * 3), z: Math.floor(antes.z) + 0.5 }, b = { x: Math.floor(alto.x), y: Math.floor(alto.y), z: Math.floor(alto.z) };
  e.addTag(marca); e.teleport(alto);
  try { world.structureManager.createFromWorld(id, d, { x: b.x - 1, y: b.y - 1, z: b.z - 1 }, { x: b.x + 1, y: b.y + 1, z: b.z + 1 }, { includeBlocks: false, includeEntities: true, saveMode: StructureSaveMode.World }); } catch (x) { registrar("mala", x); e.teleport(antes); e.removeTag(marca); return; }
  e.remove(); if (ao) chegou.set(id, ao); const q = { id, marca, d: dim.id, x: v.x, y: v.y, z: v.z, g: giro, t: 0 }; if (abrir(q) === undefined) { ler().push(q); gravar(); }
}
/** devolve o bicho, null se a mala se perdeu, undefined se ainda não dá para abrir */
function abrir(m) {
  const dim = world.getDimension(m.d); if (!bloco(dim, m)) return undefined; const g = world.structureManager; if (!g.get(m.id)) return null; const b = { x: Math.floor(m.x), y: Math.floor(m.y), z: Math.floor(m.z) };
  g.place(m.id, dim, { x: b.x - 1, y: b.y - 1, z: b.z - 1 }, { includeBlocks: false, includeEntities: true }); const e = dim.getEntities({ tags: [m.marca] })[0]; if (!e) return undefined;
  g.delete(m.id); e.removeTag(m.marca); e.teleport({ x: m.x, y: m.y, z: m.z }, { rotation: { x: 0, y: m.g } }); const f = chegou.get(m.id); chegou.delete(m.id); if (f) tentar(() => f(e), "chegou"); return e;
}
system.runInterval(() => { const l = ler(); if (!l.length) return; const n = l.length; malas = l.filter((m) => tentar(() => abrir(m), "abrir mala") === undefined); if (malas.length !== n) gravar(); }, 10);
