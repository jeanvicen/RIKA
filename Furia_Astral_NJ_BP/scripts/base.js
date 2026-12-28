// Base: vetores, agenda, efeitos, alvos, dano e fotos do terreno.
import { world, system, MolangVariableMap, EntityDamageCause, StructureSaveMode, BlockVolume, CameraShakeType } from "@minecraft/server";
import { D } from "./dados.js";

export const NS = "nja:";
export const V = {
  add: (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k }),
  sub: (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z }),
  len: (a) => Math.hypot(a.x, a.y, a.z),
  norm: (a) => { const l = Math.hypot(a.x, a.y, a.z) || 1; return { x: a.x / l, y: a.y / l, z: a.z / l }; },
  mix: (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t }),
  dist: (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z),
  // yaw 0 = sul (+Z), como o jogo
  deAng: (yaw, pitch = 0) => { const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { x: -Math.sin(y) * Math.cos(p), y: -Math.sin(p), z: Math.cos(y) * Math.cos(p) }; },
  ang: (d) => ({ yaw: Math.atan2(-d.x, d.z) * 180 / Math.PI, pitch: -Math.asin(Math.max(-1, Math.min(1, d.y / (V.len(d) || 1)))) * 180 / Math.PI }),
};
export const rnd = (a, b) => a + Math.random() * (b - a);
export const tenta = (f, senao) => { try { return f(); } catch { return senao; } };
export const vivo = (e) => !!e && tenta(() => e.isValid, false);
const relata = (e) => { if (!/Invalid|Unloaded|OutOfWorld/i.test(e?.name ?? "")) console.warn(`[Furia Astral] ${e}\n${e?.stack ?? ""}`); };
/** como tenta, mas erro de programa aparece no registro */
const roda = (f, ...a) => { try { const r = f(...a); if (r?.catch) r.catch(relata); return r; } catch (e) { relata(e); return false; } };
export const depois = (t, f) => system.runTimeout(() => roda(f), Math.max(1, Math.round(t)));
/** roda f(i) a cada `passo` ticks, `n` vezes; f devolvendo false encerra; fim() sempre roda uma vez */
export function repete(n, passo, f, fim) {
  let i = 0;
  const id = system.runInterval(() => {
    let segue = false;
    segue = i < n && roda(f, i++) !== false;
    if (!segue || i >= n) { system.clearRun(id); if (fim) roda(fim); }
  }, passo);
  return id;
}
export const forma = (id) => D.formas.find((f) => f.id === id) ?? D.formas[0];

// ---------- som, particulas, camera
export const som = (dim, id, loc, volume = 1, pitch = 1) => tenta(() => dim.playSound("nja." + id, loc, { volume, pitch }));
export function part(dim, id, loc, cor, o = {}) {
  tenta(() => {
    const m = new MolangVariableMap();
    m.setColorRGB("variable.cor", { red: cor[0], green: cor[1], blue: cor[2] });
    m.setFloat("variable.qtd", o.n ?? 10); m.setFloat("variable.raio", o.r ?? 1); m.setFloat("variable.vel", o.v ?? 3);
    dim.spawnParticle(NS + id, loc, m);
  });
}
export function treme(dim, loc, raio, intensidade, duracao) {
  for (const p of tenta(() => dim.getPlayers({ location: loc, maxDistance: raio }), []))
    tenta(() => p.camera.addShake({ intensity: Math.min(3, intensidade), duration: duracao, type: CameraShakeType.Rotational }));
}

// ---------- objetos 3D de energia (entidade nja:fx)
const LIMITE = 110;
const ativos = new Set();
export const fxAtivos = () => ativos.size;
export function fx(dim, nome, cor, loc, o = {}) {
  if (ativos.size >= LIMITE) return NULO;
  const e = tenta(() => dim.spawnEntity(NS + "fx", loc, { initialRotation: 0 }));
  if (!e) return NULO;
  const obj = {
    e, vale: true,
    set(k, v) { if (this.vale) tenta(() => e.setProperty(NS + k, v)); return this; },
    tam(v) { return this.set("tam", Math.min(64, Math.max(0, v))); },
    comp(v) { return this.set("comp", Math.min(200, Math.max(0, v))); },
    mira(d) { const a = V.ang(d); return this.set("yaw", a.yaw).set("pitch", a.pitch); },
    vai(l) { if (this.vale) tenta(() => e.teleport(l, { rotation: { x: 0, y: 0 } })); return this; },
    fim(t = 0) {
      if (!this.vale) return;
      if (t > 0) { this.tam(0); depois(t, () => this.fim()); return; }
      this.vale = false; ativos.delete(this); tenta(() => e.remove());
    },
  };
  ativos.add(obj);
  obj.set("forma", D.fx[nome] ?? 0).set("cor", cor).comp(o.comp ?? 1).set("giro", o.giro ?? 0).tam(o.tam ?? 1);
  if (o.dir) obj.mira(o.dir);
  depois(Math.min(o.vida ?? 40, 700), () => obj.fim(o.some ?? 4));
  return obj;
}
const NULO = { e: undefined, vale: false, set() { return this; }, tam() { return this; }, comp() { return this; }, mira() { return this; }, vai() { return this; }, fim() {} };
/** estouro visual padrao, sem dano */
export function estouro(dim, loc, f, raio, forte = false) {
  fx(dim, "clarao", f.cor, loc, { tam: raio * .55, giro: 300, vida: 7 });
  fx(dim, "esfera", f.cor, loc, { tam: raio * .9, vida: 6 });
  const a = fx(dim, "anel", f.cor, loc, { tam: .2, vida: 9 }); depois(1, () => a.tam(raio * 1.4));
  part(dim, "fagulha", loc, f.a1, { n: forte ? 34 : 14, r: .4, v: 4 + raio });
  if (forte) part(dim, "fumaca", loc, [.55, .5, .5], { n: 10, r: raio * .4, v: raio * .8 });
}

// ---------- alvos e dano
export const cfgMundo = () => { try { return JSON.parse(world.getDynamicProperty(NS + "mundo") ?? "{}"); } catch { return {}; } };
export const salvaMundo = (o) => world.setDynamicProperty(NS + "mundo", JSON.stringify({ ...cfgMundo(), ...o }));
const FORA_FAM = ["inanimate", "nja_fx"];
const FORA_TIPO = ["minecraft:item", "minecraft:xp_orb", "minecraft:arrow", "minecraft:painting", "minecraft:armor_stand", "minecraft:leash_knot"];
export function podeFerir(dono, e) {
  if (!vivo(e) || !vivo(dono) || e.id === dono.id) return false;
  if (!tenta(() => e.getComponent("minecraft:health"))) return false;
  if (dono.typeId === "minecraft:player") {
    if (e.typeId === "minecraft:player") return world.gameRules.pvp && !["Creative", "Spectator"].includes(tenta(() => e.getGameMode(), ""));
    if (e.matches({ families: ["nja_aliado"] }) || e.matches({ families: ["villager"] }) || e.typeId === "minecraft:npc") return false;
    return !tenta(() => e.getComponent("minecraft:is_tamed"));
  }
  if (e.typeId === "minecraft:player") return !["Creative", "Spectator"].includes(tenta(() => e.getGameMode(), ""));
  return e.matches({ families: ["nja_aliado"] });
}
export const alvos = (dono, loc, r, max = 40) => tenta(() => dono.dimension.getEntities({ location: loc, maxDistance: r, excludeFamilies: FORA_FAM, excludeTypes: FORA_TIPO, closest: max + 1 }), []).filter((e) => podeFerir(dono, e)).slice(0, max);
export const centro = (e) => tenta(() => { const l = e.location, h = e.getHeadLocation(); return { x: l.x, y: (l.y + h.y) / 2 + .1, z: l.z }; }, e.location);
export function fere(dono, e, dano, emp) {
  tenta(() => e.applyDamage(Math.max(1, dano), { cause: EntityDamageCause.entityAttack, damagingEntity: dono }));
  if (emp && vivo(e)) tenta(() => e.applyKnockback({ x: emp.x, z: emp.z }, emp.y));
}
export function fereArea(dono, loc, r, dano, forca = 1, max = 40) {
  const l = alvos(dono, loc, r, max);
  for (const e of l) {
    const d = V.norm(V.sub(e.location, loc)), q = 1 - .45 * Math.min(1, V.dist(e.location, loc) / r);
    fere(dono, e, dano * q, forca ? { x: d.x * forca, y: .25 + forca * .22, z: d.z * forca } : undefined);
  }
  return l;
}

// ---------- terreno: toda destruicao grande tira foto antes, para poder ser desfeita
const fotos = [];
let nf = 0;
const limiteY = (dim, y) => { const h = dim.heightRange; return Math.max(h.min, Math.min(h.max - 1, Math.floor(y))); };
export function foto(dim, a, b) {
  const mn = { x: Math.floor(Math.min(a.x, b.x)), y: limiteY(dim, Math.min(a.y, b.y)), z: Math.floor(Math.min(a.z, b.z)) };
  const mx = { x: Math.floor(Math.max(a.x, b.x)), y: limiteY(dim, Math.max(a.y, b.y)), z: Math.floor(Math.max(a.z, b.z)) };
  mx.x = Math.min(mx.x, mn.x + 63); mx.z = Math.min(mx.z, mn.z + 63);
  const id = `nja:foto_${nf++}`;
  try {
    tenta(() => world.structureManager.delete(id));
    world.structureManager.createFromWorld(id, dim, mn, mx, { includeEntities: false, includeBlocks: true, saveMode: StructureSaveMode.Memory });
    fotos.push({ id, dim, mn, c: V.mix(mn, mx, .5) });
    while (fotos.length > 14) tenta(() => world.structureManager.delete(fotos.shift().id));
    return true;
  } catch { return false; }
}
export function restaura(dim, loc) {
  let k = -1;
  for (let i = fotos.length - 1; i >= 0; i--) if (fotos[i].dim.id === dim.id && V.dist(fotos[i].c, loc) < 96) { k = i; break; }
  if (k < 0) return undefined;
  const f = fotos[k];
  try { world.structureManager.place(f.id, dim, f.mn, { includeEntities: false }); } catch { return undefined; }
  fotos.splice(k, 1); tenta(() => world.structureManager.delete(f.id)); return f.c;
}
const INTOCAVEL = ["minecraft:bedrock", "minecraft:barrier", "minecraft:command_block", "minecraft:chain_command_block", "minecraft:repeating_command_block", "minecraft:structure_block", "minecraft:end_portal", "minecraft:end_portal_frame", "minecraft:light_block", "minecraft:air"];
function* escava(dim, c, r, casca) {
  let n = 0;
  for (let k = Math.max(0, casca); k <= r; k++) {
    // camadas concentricas: o buraco cresce de dentro para fora
    for (let y = -k; y <= k; y++) for (let z = -k; z <= k; z++) {
      const q = k * k - y * y - z * z; if (q < 0) continue;
      const w = Math.floor(Math.sqrt(q)), yy = Math.floor(c.y) + y;
      if (yy !== limiteY(dim, yy)) continue;
      const q0 = (k - 1) * (k - 1) - y * y - z * z, w0 = k > 0 && q0 >= 0 ? Math.floor(Math.sqrt(q0)) : -1;
      const X = Math.floor(c.x), Z = Math.floor(c.z) + z;
      for (const [a, b] of w0 < 0 ? [[-w, w]] : w > w0 ? [[-w, -w0 - 1], [w0 + 1, w]] : [])
        tenta(() => dim.fillBlocks(new BlockVolume({ x: X + a, y: yy, z: Z }, { x: X + b, y: yy, z: Z }), "minecraft:air", { blockFilter: { excludeTypes: INTOCAVEL }, ignoreChunkBoundErrors: true }));
      if (++n % 6 === 0) yield;
    }
  }
}
export const apagaEsfera = (dim, c, r) => system.runJob(escava(dim, c, r, 0));
export const quebraTerreno = (dono) => cfgMundo().terreno !== false && (dono.typeId !== "minecraft:player" || dono.getDynamicProperty(NS + "terreno") !== false);
/** explosao com terreno opcional; o dono nunca se fere na propria explosao */
export const imunes = new Map();
export function explode(dono, loc, r) {
  const dim = dono.dimension;
  imunes.set(dono.id, system.currentTick + 12);
  const quebra = quebraTerreno(dono) && world.gameRules.mobGriefing;
  if (quebra && r >= 4) foto(dim, V.add(loc, { x: -r - 3, y: -r - 3, z: -r - 3 }), V.add(loc, { x: r + 3, y: r + 3, z: r + 3 }));
  if (quebra) tenta(() => dim.createExplosion(loc, Math.min(r, 10), { breaksBlocks: true, causesFire: false, allowUnderwater: true }));
  som(dim, r >= 4 ? "explosao" : "impacto", loc, r >= 4 ? 2 : 1, rnd(.9, 1.1));
  if (r >= 4) treme(dim, loc, 20 + r * 3, .25 + r * .05, .5);
}
