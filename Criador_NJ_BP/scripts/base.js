// Ferramentas que todos os poderes usam: vetor, alvo, dano, som, câmera e as entidades de efeito.
import { world, system, EntityDamageCause, MolangVariableMap } from "@minecraft/server";

export const N = "criador:", JOG = "minecraft:player", GENESIS = N + "genesis";
export const T = () => system.currentTick;
export const tentar = (f, senao) => { try { return f(); } catch (e) { if (!/unloaded|invalid|LocationInUnloaded|OutOfWorld/i.test(String(e?.name) + String(e))) console.warn("[Criador] " + e + "\n" + (e?.stack ?? "")); return senao; } };
export const V = (x, y, z) => ({ x, y, z });
export const soma = (a, b, k = 1) => V(a.x + b.x * k, a.y + b.y * k, a.z + b.z * k);
export const sobe = (a, y) => V(a.x, a.y + y, a.z);
export const sub = (a, b) => V(a.x - b.x, a.y - b.y, a.z - b.z);
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const norm = (a) => { const n = Math.hypot(a.x, a.y, a.z) || 1; return V(a.x / n, a.y / n, a.z / n); };
export const chao = (a) => V(Math.floor(a.x), Math.floor(a.y), Math.floor(a.z));
export const plano = (p) => { const r = (p.getRotation().y * Math.PI) / 180; return V(-Math.sin(r), 0, Math.cos(r)); };
export const sorte = (a, b) => a + Math.random() * (b - a);
export const meio = (e) => sobe(e.location, 1);

export const part = (d, n, l, x) => tentar(() => { let m; if (x) { m = new MolangVariableMap(); for (const k in x) m.setFloat("variable." + k, x[k]); } d.spawnParticle(n.includes(":") ? n : N + n, l, m); });
export const som = (d, n, l, volume = 1, pitch = 1) => tentar(() => d.playSound(n.includes(".") ? n : "criador." + n, l, { volume, pitch }));
export const barra = (p, t) => tentar(() => p.onScreenDisplay.setActionBar(t));

// ---- tarefas presas a um tempo. f devolve true pra parar antes
export function repete(vezes, cada, f, fim) { let n = 0; const id = system.runInterval(() => { if (tentar(() => f(n), true) === true || ++n >= vezes) { system.clearRun(id); if (fim) tentar(fim); } }, cada); return id; }
export const depois = (t, f) => system.runTimeout(() => tentar(f), t);

// ---- quem apanha: tem vida, não é você, não é obra sua, não é domado; jogador só com o PvP ligado
const FORA = ["minecraft:item", "minecraft:xp_orb", "minecraft:armor_stand", "minecraft:painting", "minecraft:leash_knot"];
export const ehObra = (e) => e.typeId.startsWith(N);
export const podeFerir = (p, e) => tentar(() => e.isValid && e.id !== p.id && !ehObra(e) && !FORA.includes(e.typeId) && !!e.getComponent("minecraft:health") && (e.typeId === JOG ? world.gameRules.pvp : !e.getComponent("minecraft:is_tamed")), false);
export const alvos = (p, d, location, maxDistance) => tentar(() => d.getEntities({ location, maxDistance, excludeTypes: FORA }).filter((e) => podeFerir(p, e)), []);
export const hostil = (e) => tentar(() => e.matches({ families: ["monster"] }), false);
export const fere = (p, e, dano, cause = EntityDamageCause.magic) => tentar(() => e.applyDamage(dano, p?.isValid ? { cause, damagingEntity: p } : { cause }), false);
export const empurra = (e, de, h, v) => tentar(() => { const x = e.location.x - de.x, z = e.location.z - de.z, n = Math.hypot(x, z) || 1; e.applyKnockback({ x: (x / n) * h, z: (z / n) * h }, v); });
export const efeito = (e, id, s, amplifier = 0) => tentar(() => e.addEffect(id, Math.round(s * 20), { amplifier, showParticles: false }));

// ---- mira
/* quem está bem na mira; se o raio passar raspando, o alvo à vista mais perto dele (no celular faz diferença) */
export function mirado(p, alcance) {
  const e = tentar(() => p.getEntitiesFromViewDirection({ maxDistance: alcance, ignoreBlockCollision: false }).map((x) => x.entity).find((x) => podeFerir(p, x))); if (e) return e;
  const o = p.getHeadLocation(), v = p.getViewDirection(); let melhor, nota = 1;
  for (const q of alvos(p, p.dimension, p.location, alcance)) tentar(() => {
    const c = soma(q.location, sub(q.getHeadLocation(), q.location), .6), r = sub(c, o), k = r.x * v.x + r.y * v.y + r.z * v.z; if (k < 1) return;
    const n = dist(r, V(v.x * k, v.y * k, v.z * k)) / (1.1 + k * .05); if (n >= nota) return;
    const L = dist(c, o); if (p.dimension.getBlockFromRay(o, norm(r), { maxDistance: Math.max(.5, L - .8), includePassableBlocks: false, includeLiquidBlocks: false })) return; nota = n; melhor = q;
  });
  return melhor;
}
export const blocoMirado = (p, alcance) => tentar(() => p.getBlockFromViewDirection({ maxDistance: alcance, includePassableBlocks: false, includeLiquidBlocks: false }));
/** ponto pra onde você olha; sem bloco no caminho, o ponto no fim do alcance */
export function pontoMirado(p, alcance) { const b = blocoMirado(p, alcance); return b ? soma(b.block.location, b.faceLocation) : soma(p.getHeadLocation(), p.getViewDirection(), alcance); }
export function piso(d, l, desce = 24) { const b = tentar(() => d.getBlockBelow(sobe(l, 1), { maxDistance: desce, includePassableBlocks: false })); return b ? V(l.x, b.location.y + 1, l.z) : l; }

// ---- entidades de efeito: nascem, tocam a animação sozinhas no cliente e somem. O que sobrar de um mundo fechado é limpo no main.js
export const vivas = new Set();
export function cena(d, tipo, l, { tam = 1, seg = 3, cor, yaw } = {}) {
  return tentar(() => {
    const e = d.spawnEntity(N + tipo, l); vivas.add(e.id); e.setProperty(N + "tam", Math.min(64, tam)); if (cor !== undefined) e.setProperty(N + "cor", cor);
    if (yaw !== undefined) e.setRotation({ x: 0, y: yaw });
    if (seg) depois(Math.round(seg * 20), () => some(e)); return e;
  });
}
/** fecha com a animação de saída e só depois remove */
export function some(e) { tentar(() => { if (!e?.isValid || e.getProperty(N + "fim")) return; e.setProperty(N + "fim", true); const id = e.id; system.runTimeout(() => { vivas.delete(id); tentar(() => { if (e.isValid) e.remove(); }); }, 16); }); }

// ---- o que a tela sente
export const treme = (d, l, forca, seg, raio = 48) => { for (const q of tentar(() => d.getPlayers({ location: l, maxDistance: raio }), [])) tentar(() => q.runCommand(`camerashake add @s ${Math.min(4, forca).toFixed(2)} ${seg.toFixed(2)} positional`)); };
export const clarao = (d, l, raio = 40, rgb = [1, .95, .8], seg = .5) => { for (const q of tentar(() => d.getPlayers({ location: l, maxDistance: raio }), [])) tentar(() => q.camera.fade({ fadeColor: { red: rgb[0], green: rgb[1], blue: rgb[2] }, fadeTime: { fadeInTime: .05, holdTime: .08, fadeOutTime: seg } })); };
export const neblina = (p, nome) => tentar(() => p.runCommand(`fog @s push ${N}${nome} criador_${nome}`));
export const semNeblina = (p, nome) => tentar(() => p.runCommand(`fog @s remove criador_${nome}`));
/** a voz do Criador: onda de choque que sai da boca */
export function voz(p, tom = 1, forca = 1) { const d = p.dimension; som(d, "voz", p.location, 1.4, tom); cena(d, "onda", sobe(p.location, .2), { tam: 7 * forca, seg: 1.6 }); treme(d, p.location, .35 * forca, .5, 24); for (const e of alvos(p, d, p.location, 5)) empurra(e, p.location, .8 * forca, .25); }
export function bum(d, l, tam, cor = 0) { cena(d, "explosao", l, { tam, seg: 1.5, cor }); part(d, "faisca", l, { raio: tam * .5, qtd: Math.min(70, 18 + tam * 4) }); som(d, "impacto", l, Math.min(4, 1 + tam / 7), tam > 12 ? .7 : 1); treme(d, l, Math.min(3, .3 + tam / 9), Math.min(2, .4 + tam / 16), 30 + tam * 2); }
export const linha = (d, n, a, b, passo = .6, max = 90) => { const L = dist(a, b), v = norm(sub(b, a)), s = Math.max(passo, L / max); for (let k = 0; k < L; k += s) part(d, n, soma(a, v, k)); };
