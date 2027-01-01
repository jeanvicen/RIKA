// Mexer no cenário com memória: tudo que um poder muda fica anotado, e o Controle do Tempo desfaz na ordem contrária.
import { world, system, BlockTypes, BlockVolume, ListBlockVolume, BlockPermutation } from "@minecraft/server";
import { tentar, T, chao, dist, part } from "./base.js";

const FORTE = /^minecraft:(bedrock|end_portal|end_portal_frame|end_gateway|portal|barrier|allow|deny|border_block|.*command_block|structure_block|structure_void|jigsaw|mob_spawner|trial_spawner|vault|reinforced_deepslate|light_block.*|moving_block|piston_arm_collision|sticky_piston_arm_collision)$/;
/* o que guarda coisa ou texto: apagar perderia o conteúdo pra sempre, então nenhum poder encosta */
const GUARDA = /(chest|barrel|shulker_box|furnace|smoker|hopper|dispenser|dropper|crafter|brewing_stand|bookshelf|lectern|jukebox|beacon|_shelf$|decorated_pot|campfire|enchanting_table|anvil|frame$|sign$|banner$|_bed$|:bed$|beehive|bee_nest|skull|_head$|flower_pot|cauldron|copper_golem_statue)/;
const AR = ["minecraft:air"];
let intocaveis;
const naoToca = () => (intocaveis ??= BlockTypes.getAll().map((b) => b.id).filter((i) => FORTE.test(i) || GUARDA.test(i) || !i.startsWith("minecraft:")));
export const firme = (id) => FORTE.test(id) || GUARDA.test(id) || !id.startsWith("minecraft:");

export const podeQuebrar = () => world.getDynamicProperty("criador:terreno") !== false;
export const trocaQuebrar = () => world.setDynamicProperty("criador:terreno", !podeQuebrar());

// ---- memória
const MAX = 90000, passado = []; let total = 0;
function abre(d) { const u = passado.at(-1); if (u && u.d === d.id && T() - u.t < 60) { u.t = T(); return u; } const n = { d: d.id, t: T(), itens: [] }; passado.push(n); return n; }
function anota(op, l, perm) { op.itens.push([l, perm]); total++; while (total > MAX && passado.length > 1) total -= passado.shift().itens.length; }
export const temPassado = () => passado.length;

/** desfaz a última mudança do cenário, de trás pra frente. false = nada pra desfazer */
export function volta(d, fim) {
  let i = passado.length - 1; while (i >= 0 && passado[i].d !== d.id) i--;
  if (i < 0) return false;
  const op = passado.splice(i, 1)[0]; op.desfeito = true; total -= op.itens.length;
  system.runJob((function* () {
    let n = 0; const sobrou = [];
    for (let k = op.itens.length - 1; k >= 0; k--) {
      const [l, perm] = op.itens[k];
      try { const b = d.getBlock(l); if (!b) sobrou.unshift(op.itens[k]); else if (!GUARDA.test(b.typeId)) { b.setPermutation(perm); n++; if (k % 90 === 0) part(d, "areia", { x: l.x + .5, y: l.y + .5, z: l.z + .5 }); } } catch { sobrou.unshift(op.itens[k]); }
      if (k % 20 === 0) yield;
    }
    if (sobrou.length) { passado.push({ d: op.d, t: 0, itens: sobrou }); total += sobrou.length; }   // ficou longe: espera você chegar perto
    fim?.(n, sobrou.length);
  })());
  return true;
}

// ---- escavar por pedaços de 8³, do centro pra fora, sem travar o jogo
const C = 8;
export function escava(d, min, max, dentro, centro, por = "minecraft:air") {
  if (!podeQuebrar()) return;
  const op = abre(d), H = d.heightRange, y0 = Math.max(min.y, H.min), y1 = Math.min(max.y, H.max - 1), cel = [];
  for (let x = Math.floor(min.x / C); x <= Math.floor(max.x / C); x++) for (let z = Math.floor(min.z / C); z <= Math.floor(max.z / C); z++) for (let y = Math.floor(y0 / C); y <= Math.floor(y1 / C); y++) cel.push({ x: x * C, y: y * C, z: z * C });
  if (centro) cel.sort((a, b) => dist(a, centro) - dist(b, centro));
  const fora = [...AR, ...naoToca()];
  system.runJob((function* () {
    for (const c of cel) {
      yield; if (op.desfeito) return;
      try {
        const a = { x: Math.max(c.x, min.x), y: Math.max(c.y, y0), z: Math.max(c.z, min.z) }, b = { x: Math.min(c.x + 7, max.x), y: Math.min(c.y + 7, y1), z: Math.min(c.z + 7, max.z) };
        if (a.x > b.x || a.y > b.y || a.z > b.z) continue;
        const lista = [];
        for (const q of d.getBlocks(new BlockVolume(a, b), { excludeTypes: fora }, true).getBlockLocationIterator()) { const l = { x: q.x, y: q.y, z: q.z }; if (!dentro(l.x, l.y, l.z)) continue; const k = d.getBlock(l); if (!k) continue; anota(op, l, k.permutation); lista.push(l); }
        if (lista.length) d.fillBlocks(new ListBlockVolume(lista), por, { ignoreChunkBoundErrors: true });
      } catch (e) { tentar(() => { throw e; }); }
    }
  })());
}
export function cratera(d, l, r, achata = 1.2) {
  const c = chao(l), R = Math.ceil(r), v = (s) => ({ x: c.x + s * R, y: c.y + s * R, z: c.z + s * R });
  escava(d, v(-1), v(1), (x, y, z) => (x + .5 - l.x) ** 2 + ((y + .5 - l.y) * achata) ** 2 + (z + .5 - l.z) ** 2 <= r * r * (.84 + Math.random() * .2), c);
}
export function tunel(d, a, b, r) {
  const lo = (k) => Math.floor(Math.min(a[k], b[k]) - r), hi = (k) => Math.ceil(Math.max(a[k], b[k]) + r), v = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, L2 = v.x ** 2 + v.y ** 2 + v.z ** 2 || 1;
  escava(d, { x: lo("x"), y: lo("y"), z: lo("z") }, { x: hi("x"), y: hi("y"), z: hi("z") }, (x, y, z) => { const p = [x + .5 - a.x, y + .5 - a.y, z + .5 - a.z], t = Math.min(1, Math.max(0, (p[0] * v.x + p[1] * v.y + p[2] * v.z) / L2)); return (p[0] - v.x * t) ** 2 + (p[1] - v.y * t) ** 2 + (p[2] - v.z * t) ** 2 <= r * r; }, chao(a));
}
/** põe blocos numa lista de [lugar, id], anotando o que havia antes. so = função que diz se pode trocar aquele bloco */
export function escreve(d, lista, { porVez = 24, so = () => true, sempre = false, fim } = {}) {
  if (!sempre && !podeQuebrar()) return false;
  const op = abre(d), perms = new Map(), perm = (id) => { let p = perms.get(id); if (!p) perms.set(id, (p = BlockPermutation.resolve(id))); return p; };
  system.runJob((function* () {
    let k = 0;
    for (const [l, id] of lista) { if (op.desfeito) return; try { const b = d.getBlock(l); if (b && !firme(b.typeId) && b.typeId !== id && so(b)) { anota(op, chao(l), b.permutation); b.setPermutation(perm(id)); } } catch (e) { tentar(() => { throw e; }); } if (++k % porVez === 0) yield; }
    if (fim) tentar(fim);
  })());
  return true;
}
