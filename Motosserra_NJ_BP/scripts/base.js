// Base: estado de cada jogador, configurações, partículas com teto, sons, câmera e dano.
import { world, system, MolangVariableMap, EntityDamageCause, InputPermissionCategory as Trava, EasingType, CameraShakeType, GameMode } from "@minecraft/server";
export const N = "njserra", id = (n) => `${N}:${n}`, agora = () => system.currentTick;
export const tenta = (f) => { try { return f(); } catch (e) { if (DEBUG) console.warn(`[Besouro-Serra] ${e}\n${e?.stack ?? ""}`); } };
const DEBUG = false;
// ---------------------------------------------------------------- estado
const PADRAO = { seiva: 60, mortes: 0, chefe: false, ultima: 1, golpe: "giro", sangue: true, destroi: false, pula: false, livre: false, ronco: true, motor: true };
const S = new Map();
export function st(p) {
  let s = S.get(p.id);
  if (!s) { let g = {}; try { g = JSON.parse(p.getDynamicProperty(id("dados")) ?? "{}"); } catch { } S.set(p.id, s = { d: { ...PADRAO, ...g }, vez: 0, ocupa: 0, combo: 0, comboT: -99, furia: 0, forma: 0, espera: {}, reviveT: -9999 }); }
  return s;
}
export const salva = (p) => tenta(() => p.setDynamicProperty(id("dados"), JSON.stringify(st(p).d)));
export const esquece = (pid) => S.delete(pid);
export const vivo = (e) => { try { return e.isValid && (e.getComponent("minecraft:health")?.currentValue ?? 0) > 0; } catch { return false; } };
export const criativo = (p) => tenta(() => p.getGameMode() === GameMode.Creative);
export const ocupado = (p) => st(p).ocupa > agora() || !!st(p).filme;
export const ocupa = (p, t) => { st(p).ocupa = Math.max(st(p).ocupa, agora() + t); };
/** roda fn daqui a t ticks, a não ser que o golpe tenha sido cortado (morte, desligar, pular) */
export function quando(p, t, fn) { const s = st(p), v = s.vez; system.runTimeout(() => { if (p.isValid && st(p).vez === v && vivo(p)) tenta(fn); }, Math.max(1, t)); }
export const corta = (p) => { st(p).vez++; };
export function seiva(p, n) { const s = st(p); s.d.seiva = Math.max(0, Math.min(100, s.d.seiva + n)); return s.d.seiva; }
// ---------------------------------------------------------------- partículas: no máximo 24 pedidos por tick no mundo
let tick = -1, gastos = 0; const TETO = 24;
export const cota = () => { if (tick !== agora()) { tick = agora(); gastos = 0; } return gastos < TETO; };
const COR = { brasa: [1, .62, .16], seiva: [.86, .07, .1], fumo: [.5, .5, .52], ouro: [1, .82, .25], agua: [.3, .8, 1], mata: [.45, .95, .35], poeira: [.62, .52, .4], vento: [.85, .95, .9], rubi: [1, .2, .15] };
const guardado = new Map();
function molang(cor, n, raio) { const k = `${cor}|${n}|${raio}`; let m = guardado.get(k); if (!m) { m = new MolangVariableMap(); const [r, g, b] = COR[cor] ?? COR.brasa; m.setFloat("variable.r", r); m.setFloat("variable.g", g); m.setFloat("variable.b", b); m.setFloat("variable.n", n); m.setFloat("variable.raio", raio); if (guardado.size > 200) guardado.clear(); guardado.set(k, m); } return m; }
export function P(dim, nome, l, cor = "brasa", n = 6, raio = .2) { if (!cota()) return; gastos++; try { dim.spawnParticle(id(nome), l, molang(cor, n, raio)); } catch { } }
/** seiva estilizada: só vai para quem deixou o efeito ligado; os outros veem fagulha */
export function respinga(dim, l, n = 7) {
  for (const q of world.getAllPlayers()) { if (!cota()) return; if (q.dimension.id !== dim.id || dist(q.location, l) > 40) continue; gastos++; try { q.spawnParticle(id(st(q).d.sangue ? "gota" : "brilho"), l, molang(st(q).d.sangue ? "seiva" : "brasa", n, .25)); } catch { } }
}
export const som = (dim, n, l, volume = 1, pitch = 1) => { try { dim.playSound(id(n).replace(":", "."), l, { volume, pitch }); } catch { } };
export const treme = (p, intensity, duration) => { try { p.camera.addShake({ intensity, duration, type: CameraShakeType.Positional }); } catch { } };
export const tremeTodos = (dim, l, r, i, d) => { for (const q of dim.getPlayers({ location: l, maxDistance: r })) treme(q, i, d); };
export const anima = (p, n, blend = .12) => { try { p.playAnimation(`animation.${N}.${n}`, { controller: `${N}_acao`, blendOutTime: blend }); } catch { } };
// ---------------------------------------------------------------- contas
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const frente = (graus) => { const a = graus * Math.PI / 180; return { x: -Math.sin(a), y: 0, z: Math.cos(a) }; };
export const olhar = (p) => frente(p.getRotation().y);
export const acima = (l, y) => ({ x: l.x, y: l.y + y, z: l.z });
// ---------------------------------------------------------------- alvos e dano
const FORA = { excludeFamilies: [`${N}_visual`, `${N}_amigo`, "inanimate", "villager", "npc"], excludeTypes: ["minecraft:item", "minecraft:xp_orb", "minecraft:arrow", "minecraft:armor_stand", "minecraft:painting"] };
export const podeFerir = (p, e) => { try { if (e.id === p.id || !vivo(e)) return false; if (e.typeId === "minecraft:player") return world.gameRules.pvp && e.getGameMode() !== GameMode.Creative; return !e.hasComponent("minecraft:is_tamed"); } catch { return false; } };
export const alvos = (p, l, r, max = 12) => { try { return p.dimension.getEntities({ location: l, maxDistance: r, closest: max + 1, ...FORA }).filter((e) => podeFerir(p, e)).slice(0, max); } catch { return []; } };
export const arco = (p, r, abre = .35, max = 8) => { const d = olhar(p), o = p.location; return alvos(p, acima(o, 1), r, max + 4).filter((e) => { const x = e.location.x - o.x, z = e.location.z - o.z, h = Math.hypot(x, z); return h < 1.2 || (x * d.x + z * d.z) / h > abre; }).slice(0, max); };
export const mirado = (p, r) => { try { return p.getEntitiesFromViewDirection({ maxDistance: r, ...FORA }).map((h) => h.entity).find((e) => podeFerir(p, e)); } catch { } };
export const FORCA = [1, 1, 1.15, 1.45, 1.9];
/** corte: fere, empurra, respinga e devolve um pouco de seiva. Devolve true se acertou */
export function fere(p, e, n, { empurra = .4, sobe = .15, de = p.location, seiva: volta = 2, causa = EntityDamageCause.entityAttack } = {}) {
  if (!podeFerir(p, e)) return false;
  let ok = false; try { ok = e.applyDamage(Math.round(n * FORCA[st(p).forma] * 10) / 10, { cause: causa, damagingEntity: p }); } catch { return false; }
  if (!ok) return false;
  seiva(p, volta); respinga(p.dimension, acima(e.location, 1));
  if (empurra) lanca(e, e.location.x - de.x, e.location.z - de.z, empurra, sobe);
  return true;
}
export function lanca(e, x, z, forca, sobe = 0) { try { const h = Math.hypot(x, z) || 1; e.applyKnockback({ x: x / h * forca, z: z / h * forca }, sobe); } catch { } }
/** quebra de cenário: só ligada no painel, com teto e sem mexer em bloco importante */
const MOLE = /(dirt|grass|sand|gravel|leaves|log|wood|planks|glass|snow|clay|flower|fern|vine|stone|cobblestone|netherrack|mud|moss)$/;
export function racha(p, centro, r, teto = 24) {
  if (!st(p).d.destroi || !world.gameRules.mobGriefing) return;
  let n = 0; const b0 = { x: Math.floor(centro.x), y: Math.floor(centro.y), z: Math.floor(centro.z) };
  for (let y = 1; y >= -1; y--) for (let x = -r; x <= r; x++) for (let z = -r; z <= r; z++) { if (n >= teto || x * x + y * y + z * z > r * r) continue; tenta(() => { const b = p.dimension.getBlock({ x: b0.x + x, y: b0.y + y, z: b0.z + z }); if (b && !b.isAir && MOLE.test(b.typeId)) { b.setType("minecraft:air"); n++; } }); }
  if (n) P(p.dimension, "lasca", centro, "poeira", 12, 1);
}
/** bichos e efeitos de cena: nascem, somem sozinhos */
export function visual(dim, tipo, l, yaw = 0, dura = 60, props = {}) {
  try { const e = dim.spawnEntity(id(tipo), l, { initialRotation: yaw }); for (const k in props) e.setProperty(id(k), props[k]); system.runTimeout(() => { try { if (e.isValid) e.remove(); } catch { } }, dura); return e; } catch (x) { tenta(() => { throw x; }); }
}
export const lua = (p, inclina = 0, tam = 1, alto = 1.1) => visual(p.dimension, "corte", soma(acima(p.location, alto), olhar(p), .3), p.getRotation().y, 7, { inclina, tam });
// ---------------------------------------------------------------- câmera de cinema
/** põe a câmera a "d" blocos, girada em relação ao rosto, sem entrar na parede */
export function camera(p, graus, d, alto, tempo = .6, olhaAlto = 1.2, alvo) {
  try {
    const c = alvo ?? p.location, o = acima(c, olhaAlto), v = frente(p.getRotation().y + graus); let u = { x: v.x * d, y: alto - olhaAlto, z: v.z * d }; const t = Math.hypot(u.x, u.y, u.z), q = { x: u.x / t, y: u.y / t, z: u.z / t };
    const b = p.dimension.getBlockFromRay(o, q, { maxDistance: t, includePassableBlocks: false }); let k = t; if (b) k = Math.max(1.2, dist(o, soma(b.block.location, b.faceLocation)) - .4);
    p.camera.setCamera("minecraft:free", { location: soma(o, q, k), facingLocation: o, ...(tempo ? { easeOptions: { easeTime: tempo, easeType: EasingType.InOutSine } } : {}) });
  } catch { }
}
const TRAVAS = [Trava.Camera, Trava.LateralMovement];
export const prende = (p, sim) => { for (const t of TRAVAS) try { p.inputPermissions.setPermissionCategory(t, !sim); } catch { } };
/** filme: trava o jogador e toca os passos; pular chama o fim na hora */
export function filme(p, dura, passos, fim, { some = false } = {}) {
  const s = st(p), f = { ini: agora(), fim, seguro: some }; if (s.filme) encerra(p); s.filme = f; prende(p, true);
  for (const [t, fn] of passos) system.runTimeout(() => { if (p.isValid && st(p).filme === f) tenta(fn); }, Math.max(1, t));
  system.runTimeout(() => { if (p.isValid && st(p).filme === f) encerra(p); }, dura);
}
export function encerra(p) { const s = st(p), f = s.filme; if (!f) return; s.filme = undefined; prende(p, false); try { p.camera.clear(); p.camera.stopShaking(); } catch { } tenta(f.fim ?? (() => { })); }
