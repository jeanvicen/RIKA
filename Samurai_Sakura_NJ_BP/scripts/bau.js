// O baú vivo: as coisas de dentro vão junto quando ele anda ou é carregado, e nunca se perdem.
// Fora do mundo elas ficam numa estrutura salva junto com o mundo; no lugar, ficam no próprio baú.
import { world, BlockPermutation, StructureSaveMode } from "@minecraft/server";
import { N, tentar, cfg, setCfg, acima, bloco, vazio, visual, jogadores, cada, est } from "./nucleo.js";

const MODELO = { "minecraft:chest": 0, "minecraft:trapped_chest": 1, "minecraft:ender_chest": 2 }, DIR = "minecraft:cardinal_direction", GIROS = ["south", "west", "north", "east"], LADO = [[1, 0], [-1, 0], [0, 1], [0, -1]];
export const ehBau = (t) => t in MODELO;
const guardaCoisas = (t) => t === "minecraft:chest" || t === "minecraft:trapped_chest";
const ID = (p) => N + "bau_" + p.id.replace(/\W/g, "n"), ST = () => world.structureManager;
const cofre = (k) => (k && guardaCoisas(k.typeId) ? k.getComponent("minecraft:inventory")?.container : undefined);
const lista = (c) => { const l = []; for (let i = 0; i < c.size; i++) { const x = c.getItem(i); if (x) l.push([i % 27, x]); } return l; };
const vizinhos = (d, v) => LADO.map(([x, z]) => bloco(d, { x: v.x + x, y: v.y, z: v.z + z })).filter((k) => k && guardaCoisas(k.typeId));
export function corpoDoBau(p, tipo) { const e = visual(p.dimension, "bau_vivo", p.location, 0, { giro: p.getRotation().y }); e?.setProperty(N + "modelo", MODELO[tipo]); return e; }
/** a frente dele vira a frente do baú; ao lado de outro baú igual escolhe um lado que não junte os dois */
export function ladoDoBau(p, tipo, d, v) {
  const quer = Math.round((((p.getRotation().y % 360) + 360) % 360) / 90) % 4, usa = vizinhos(d, v).filter((k) => k.typeId === tipo).map((k) => k.permutation.getState(DIR));
  for (const i of [0, 1, 3, 2]) { const g = GIROS[(quer + i) % 4]; if (!usa.includes(g)) return BlockPermutation.resolve(tipo, { [DIR]: g }); }
}
/** tira tudo de dentro antes de o baú sair do lugar */
export function guardarCoisas(p, k) {
  if (cofre(k)?.size > 27) separar(k); const c = cofre(k); if (!c || c.size > 27 || !lista(c).length) return;
  largar(p); if (cfg(p, "bau", false)) return; tentar(() => ST().createFromWorld(ID(p), k.dimension, k.location, k.location, { includeEntities: false, saveMode: StructureSaveMode.World }), "guardar o baú"); if (!ST().get(ID(p))) return; setCfg(p, "bau", true); c.clearAll();
}
/** abre a estrutura num canto vazio, pega as coisas e deixa o canto como estava */
function pegar(p, d, v) {
  if (!cfg(p, "bau", false)) return []; if (!ST().get(ID(p))) { setCfg(p, "bau", undefined); return []; }
  for (let y = 0; y < 24; y++) { const q = { x: Math.floor(v.x), y: Math.floor(v.y) + y, z: Math.floor(v.z) }, k = bloco(d, q); if (!k || !vazio(k) || vizinhos(d, q).length) continue;
    const antes = k.permutation; ST().place(ID(p), d, q, { includeEntities: false }); const c = cofre(bloco(d, q)); if (!c) { k.setPermutation(antes); return; } const l = lista(c); c.clearAll(); k.setPermutation(antes); ST().delete(ID(p)); setCfg(p, "bau", undefined); return l; }
}
export function devolverCoisas(p, k) { if (cofre(k)?.size > 27) separar(k); const c = cofre(k); if (!c || !cfg(p, "bau", false)) return; for (const [i, x] of tentar(() => pegar(p, k.dimension, acima(k.location, 1)), "devolver ao baú") ?? []) c.setItem(i, x); }
/** ele deixou de ser baú: tudo cai no chão */
export function largar(p) { if (!cfg(p, "bau", false)) return; const d = p.dimension, v = { ...p.location }; for (const [, x] of tentar(() => pegar(p, d, v), "largar") ?? []) d.spawnItem(x, acima(v, 0.4)); }
/** o jogo juntou ele com um baú vizinho: cada um volta a ser um, e as coisas ficam com quem já tinha */
export function separar(k, meu = true) {
  const c = cofre(k); if (!c || c.size < 28) return; const g = k.permutation.getState(DIR), o = vizinhos(k.dimension, k.location).find((x) => x.typeId === k.typeId && x.permutation.getState(DIR) === g); if (!o) return;
  const l = lista(c), a = k.permutation, b = o.permutation, vira = (d, v) => ladoLivre(d, v, k.typeId) ?? GIROS[(GIROS.indexOf(String(g)) + 2) % 4]; c.clearAll(); k.setType("minecraft:air"); o.setType("minecraft:air");
  if (meu) { k.setPermutation(a); o.setPermutation(b.withState(DIR, vira(k.dimension, o.location))); } else { o.setPermutation(b); k.setPermutation(a.withState(DIR, vira(k.dimension, k.location))); }
  const alvo = cofre(meu ? k : o); for (const [i, x] of l) alvo?.setItem(i, x);
}
const ladoLivre = (d, v, tipo) => { const usa = vizinhos(d, v).filter((k) => k.typeId === tipo).map((k) => k.permutation.getState(DIR)); return GIROS.find((g) => !usa.includes(g)); };
/** o baú que ficou no mundo quando ele saiu: as coisas caem ali. true = era baú e já foi resolvido */
export function esvaziar(k) { const c = cofre(k); if (!c) return false; if (c.size > 27) return true; const l = lista(c); c.clearAll(); k.setType("minecraft:air"); for (const [, x] of l) k.dimension.spawnItem(x, k.center()); return true; }
// saiu do mundo andando com as coisas dentro: elas caem perto dele na volta
cada(40, () => { for (const p of jogadores()) if (!est(p).bloco && cfg(p, "bau", false)) largar(p); }, "coisas do baú");
