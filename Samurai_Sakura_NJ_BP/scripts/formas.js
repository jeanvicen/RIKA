// Virar qualquer bicho do jogo, igualzinho: corpo, tamanho, velocidade, força, som e fraqueza.
// As pétalas só aparecem no instante da troca. Depois: sem nome, sem ponto no mapa, sem efeito, sem armadura.
import { world, system, ItemStack } from "@minecraft/server";
import { N, est, tentar, desperto, cfg, jogadores, cada, depois, fx, som, soma, sub, norm, acima, peito, frente, inimigos, naMira, pontoMira, cabe, ferir, area, repetir, empurrar, paraLonge, puxar, curar, vida, veste, vestir, item, guardarPeca, devolverPeca, inv, mao, aviso, ef, defesa, GOLPE, bloco, perto, tremer, golpeDoMod, ehAlvo, ehMonstro, registrar, dar, voltarAoCorpo, corpoLeve , visual, largar as soltaKagune } from "./nucleo.js";
import { BICHOS, HABS } from "./bichos.js";
import { SONS } from "./dados.js";
import { podeVoarSe, voar } from "./voo.js";
import { pararLaco } from "./passos.js";
import { seguir, soltarCamera } from "./camera.js";

export const formaDe = (p) => est(p).forma;
const op = (p) => BICHOS[est(p).forma]?.[5] ?? {};
podeVoarSe((p) => !!op(p).v);
/** a bola de cristal vem para a mão; no corpo do bicho ela não aparece */
export function empunharOrbe(p) {
  const c = inv(p); if (est(p).alma) { for (let i = 0; i < 9; i++) if (!c.getItem(i)) { p.selectedSlotIndex = i; break; } return true; } if (mao(p)?.typeId === N + "orbe") return true; let vago = mao(p) ? -1 : p.selectedSlotIndex;
  for (let i = 0; i < 9; i++) { if (c.getItem(i)?.typeId === N + "orbe") { p.selectedSlotIndex = i; return true; } if (vago < 0 && !c.getItem(i)) vago = i; }
  if (vago < 0) return false;
  for (let i = 9; i < c.size; i++) if (c.getItem(i)?.typeId === N + "orbe") { c.swapItems(i, vago, c); p.selectedSlotIndex = vago; return true; }
  c.setItem(vago, item("orbe")); p.selectedSlotIndex = vago; return true;
}
const mov = (p) => p.getComponent("minecraft:movement");
export function giroDePetalas(p) { const d = p.dimension; fx(d, "redemoinho_grande", p.location); for (const y of [0.3, 0.9, 1.5]) fx(d, "estouro", acima(p.location, y)); fx(d, "junta", acima(p.location, 1)); som(d, "break.cherry_leaves", p.location, 0.9, 1.2); }
export function virarBicho(p, f) {
  const x = BICHOS[f], s = est(p); if (!x || s.trocando) return; if (s.fora || s.gigante || s.avatar) return aviso(p, "§dVolte ao normal primeiro");
  if (s.forma === f) return; soltaKagune.kagune(p); s.trocando = true; giroDePetalas(p); pararLaco(p);
  depois(7, () => { s.trocando = false; if (!p.isValid) return; const nova = !s.forma, o = x[5];
    for (const k of ["Head", "Legs", "Feet"]) if (nova && veste(p, k) && !veste(p, k).typeId.startsWith(N)) guardarPeca(p, k);
    guardarPeca(p, "Chest"); vestir(p, "Chest", item("forma_" + f)); s.provocados = {}; s.forma = f; s.velForma = o.v || 1; s.seco = 0; s.furiaAntes = s.furia; voar(p, false);
    p.nameTag = ""; tentar(() => mov(p)?.setCurrentValue(x[4]), "velocidade"); fx(p.dimension, "estouro", acima(p.location, 0.6)); empunharOrbe(p); manter(p);
    p.sendMessage(`§d✿ §f${x[0]}§r\n§7Vida de verdade: §f${x[2]}§7 • Dano: §f${x[3]}§7${o.v ? "\nVoa: §f2 pulos§7" : ""}${o.esc ? "\nSobe parede: §fpule encostado§7" : ""}\nUsar o cristal: §f${HABS[o.hab] ?? "nada"}§7${fraquezas(o)}\n§8Agache 2 vezes para o painel ou para voltar`); falar(p, "say");
  });
}
const fraquezas = (o) => { const l = [o.sol && "sol", o.agua && "água e chuva", o.seco && "ficar fora d'água", o.calor && "calor", o.medo && "gatos"].filter(Boolean); return l.length ? `\n§7Fraqueza: §f${l.join(", ")}` : ""; };
export function voltarAoNormal(p, petalas = true) {
  const s = est(p); if (!s.forma) return; if (s.fora === "sumir") voltarAoCorpo(p, cabe(p.dimension, p.location)); s.forma = undefined; s.velForma = 1; if (petalas) giroDePetalas(p); for (const k of ["Chest", "Head", "Legs", "Feet"]) if (k === "Chest" || cfg(p, "peca_" + k, undefined)) devolverPeca(p, k);
  for (const n of ["invisibility", "night_vision", "jump_boost", "water_breathing", "conduit_power", "fire_resistance", "slow_falling"]) p.removeEffect(n); p.nameTag = p.name; tentar(() => mov(p)?.resetToDefaultValue(), "velocidade"); voar(p, false); soltarCamera(p);
}
function manter(p) {
  const o = op(p); ef(p, "invisibility", 15); if (o.noite) ef(p, "night_vision", 20); if (o.pulo) ef(p, "jump_boost", 5, o.pulo); if (o.nada) ef(p, "water_breathing", 5); if (o.natacao) ef(p, "conduit_power", 5, 1); if (o.fogo) ef(p, "fire_resistance", 5); if (o.plana && !p.isOnGround) ef(p, "slow_falling", 1.5);
}
const falar = (p, q) => { const id = SONS[est(p).forma]?.[q]; if (id) som(p.dimension, id, p.location, 0.95 + Math.random() * 0.1, 1); };

// ---------- viver como o bicho ----------
const molhado = (p) => p.isInWater || (tentar(() => p.dimension.id === "minecraft:overworld" && chovendo && (p.dimension.getTopmostBlock({ x: p.location.x, z: p.location.z })?.y ?? 0) < p.location.y, "chuva") ?? false);
let chovendo = false; world.afterEvents.weatherChange.subscribe((e) => { if (e.dimension === "overworld" || e.dimension === "minecraft:overworld") chovendo = String(e.newWeather) !== "Clear"; });
const machuca = (p, q, causa) => tentar(() => p.applyDamage(q, { cause: causa }), "fraqueza");
cada(10, () => {
  for (const p of jogadores()) { const s = est(p), f = s.forma; if (!f) continue; const x = BICHOS[f], o = x[5], t = system.currentTick;
    if (veste(p, "Chest")?.typeId !== N + "forma_" + f && !(s.escondido >= system.currentTick)) { voltarAoNormal(p); continue; }
    manter(p); if (p.nameTag !== "") p.nameTag = ""; const m = mov(p); if (m && Math.abs(m.currentValue - x[4] * (p.isSprinting ? 1.3 : 1)) > 0.02) tentar(() => m.setCurrentValue(x[4]), "velocidade");
    const h = p.getHeadLocation(), criativo = ["Creative", "Spectator"].includes(String(p.getGameMode()));
    if (t % 20 === 0 && !criativo && cfg(p, "fraquezas", true)) {
      if (o.sol && p.dimension.id === "minecraft:overworld" && world.getTimeOfDay() < 12500 && !molhado(p) && (p.dimension.getTopmostBlock({ x: h.x, z: h.z })?.y ?? 400) < h.y) tentar(() => p.setOnFire(4, true), "sol");
      if (o.agua && molhado(p)) { machuca(p, x[2] / 12 + 1, "drowning"); if (f === "enderman" && Math.random() < 0.6) HAB.teleporte(p); }
      if (o.calor && /nether|desert|savanna|badlands|mesa/.test(p.dimension.id + tentar(() => p.dimension.getBiome(p.location).id, "bioma"))) machuca(p, 1.5, "fire");
      if (o.seco) { s.seco = p.isInWater ? 0 : (s.seco ?? 0) + 20; if (s.seco > o.seco) machuca(p, 1, "suffocation"); }
      if (o.medo) for (const g of perto(p.dimension, p.location, 6)) if (/minecraft:(cat|ocelot)/.test(g.typeId)) { const v = norm(sub(p.location, g.location)); p.applyKnockback({ x: v.x * 0.9, z: v.z * 0.9 }, 0.15); }
    }
    if (o.espanta) for (const g of perto(p.dimension, p.location, 7)) if (g.typeId === "minecraft:" + o.espanta) paraLonge(g, p.location, 1.4, 0.1);
    if (o.rastro) { const b = bloco(p.dimension, p.location), c = b?.below(); if (b?.isAir && c && !c.isAir && !c.isLiquid && p.isOnGround) tentar(() => b.setType("minecraft:" + o.rastro), "rastro"); }
    if (Math.random() < 0.04) falar(p, "say");
    if (/slime|magma|sulfur/.test(f) && p.isOnGround && Math.hypot(p.getVelocity().x, p.getVelocity().z) > 0.05) { p.applyKnockback({ x: frente(p).x * 0.6, z: frente(p).z * 0.6 }, 0.42); som(p.dimension, "mob.slime.small", p.location, 1, 0.6); }
  }
}, "vida de bicho");
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (!s.forma) continue; const o = op(p); if (o.cam) { if (cfg(p, "camera", true)) seguir(p, o.cam[0], o.cam[1]); else soltarCamera(p); }
  if (o.esc && p.isJumping) { const v = frente(p), b = bloco(p.dimension, soma(acima(p.location, 0.6), v, 0.7)); if (b && !b.isAir && !b.isLiquid) p.applyKnockback({ x: v.x * 0.05, z: v.z * 0.05 }, 0.24); }
  if (o.lava && /lava/.test(bloco(p.dimension, acima(p.location, -0.2))?.typeId ?? "")) p.applyKnockback({ x: frente(p).x * 0.4, z: frente(p).z * 0.4 }, 0.1); } }, "corpo do bicho");

// ---------- disfarce: os monstros do jogo veem mais um bicho igual a eles ----------
/** quem ele atacou pode revidar por 20 segundos; o resto deixa ele em paz */
const provocou = (p, e) => { (est(p).provocados ??= {})[e.id] = system.currentTick + 400; };
/** o monstro esquece dele: por um instante vê outra coisa mais longe, e ela some */
function esquecer(p, e) { const s = est(p), t = system.currentTick, k = (s.esqueceu ??= {}); if ((k[e.id] ?? 0) > t) return; k[e.id] = t + 30; const d = e.dimension, v = norm({ ...sub(e.location, p.location), y: 0 }), isca = visual(d, "petala_lamina", soma(e.location, v, 5), 6, { escala: 0.05 }); if (!isca) return; golpeDoMod.on = true; try { e.applyDamage(0.01, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: isca }); } catch (x) { /* sumiu */ } finally { golpeDoMod.on = false; } }
const provocado = (p, e) => (est(p).provocados?.[e.id] ?? 0) > system.currentTick;
/** quem já vinha atrás dele perde o rastro; quem apanhou dele continua */
const despistar = (p) => { for (const e of perto(p.dimension, p.location, 48)) if (ehMonstro(e) && !provocado(p, e)) esquecer(p, e); };
// em outro corpo o jogo para de contar ele como jogador: nenhum monstro o escolhe como alvo
cada(4, () => { for (const p of jogadores()) { const s = est(p), quer = !!(s.forma || s.fora || s.oculto);
  if (s.disfarce !== quer) { s.disfarce = quer; try { p.triggerEvent(N + (quer ? "disfarce" : "gente")); } catch (e) { /* outro mod trocou a ficha do jogador: fica só o despiste */ } if (quer) for (const t of [2, 34]) depois(t, () => p.isValid && s.disfarce && despistar(p)); } } }, "disfarce");
world.afterEvents.playerSpawn.subscribe(({ player: p }) => { est(p).disfarce = undefined; });
defesa(8, (p, ev) => { const s = est(p), o = ev.damageSource.damagingEntity; if (!(s.forma || s.oculto) || !o?.isValid || o.typeId === "minecraft:player" || provocado(p, o)) return; ev.cancel = true; system.run(() => { if (p.isValid && o.isValid && (s.forma || s.oculto)) esquecer(p, o); }); return true; });
world.afterEvents.entityHurt.subscribe(({ hurtEntity: e, damageSource: q }) => { const p = q.damagingEntity; if (p?.typeId === "minecraft:player" && e?.isValid && (est(p).forma || est(p).oculto)) provocou(p, e); });

// ---------- dano: a vida dele vira a vida do bicho ----------
defesa(10, (p, ev) => {
  const s = est(p); if (!s.forma) return; const [, , V] = BICHOS[s.forma], o = op(p), c = String(ev.damageSource.cause);
  if ((s.semExplosao ?? 0) > system.currentTick && /xplosion/.test(c)) { ev.cancel = true; return true; } if (c === "fall" && o.queda) { ev.cancel = true; return true; } if ((s.casco ?? 0) > system.currentTick) ev.damage *= 0.1;
  ev.damage *= 20 / V; const h = vida(p)?.currentValue ?? 20;
  if (ev.damage >= h && c !== "void") {   // o bicho morre de verdade; ele, não
    if (cfg(p, "segura_morte", false) !== true) return true; ev.cancel = true; const f = s.forma, l = { ...p.location }, g = p.getRotation().y, d = p.dimension; system.run(() => { voltarAoNormal(p); if (SONS[f]?.death) som(d, SONS[f].death, l); corpo(d, f, l, g); s.intocavel = system.currentTick + 40; curar(p, 12); aviso(p, "§dO bicho caiu. Você, não."); });
  } system.run(() => p.isValid && falar(p, "hurt")); return true;
});
function corpo(d, f, l, giro) { if (/wither$|ender_dragon|warden/.test(f)) return fx(d, "explosao", acima(l, 1)); tentar(() => { const e = d.spawnEntity(/** @type {any} */ ("minecraft:" + f), l); e.addTag("njs_corpo"); e.setRotation({ x: 0, y: giro }); system.runTimeout(() => e.isValid && e.kill(), 2); }, "corpo"); }
world.afterEvents.entitySpawn.subscribe(({ entity: i }) => tentar(() => { if (i.isValid && i.typeId === "minecraft:item") { const id = i.getComponent("minecraft:item")?.itemStack?.typeId ?? ""; if (/^njsakura:(forma_|deus_|furia_|kagune_|cobras_|avatar$|asas$)/.test(id) || i.dimension.getEntities({ tags: ["njs_corpo"], location: i.location, maxDistance: 3 }).length) i.remove(); } }, "corpo"));
const TOQUE = { veneno: (e) => ef(e, "poison", 7), fome: (e) => ef(e, "hunger", 10), murchar: (e) => ef(e, "wither", 10), fogo: (e) => tentar(() => e.setOnFire(5, true), "fogo"), jogar: (e) => empurrar(e, { x: 0, z: 0 }, 0, 1) };
GOLPE.push((p, ev) => { const s = est(p); if (!s.forma) return; const x = BICHOS[s.forma], o = x[5], e = ev.hurtEntity; ev.damage = x[3]; system.run(() => { if (!e.isValid || !p.isValid) return; TOQUE[o.golpe]?.(e); falar(p, "attack"); if (o.area) for (const q of inimigos(p, e.location, o.area)) if (q.id !== e.id) { ferir(p, q, x[3] * 0.6); paraLonge(q, p.location, 1); } }); });

// ---------- habilidades ----------
/** os que o jogo não deixa nascer por script têm uma cópia fiel no mod */
const COPIA = new Set(["small_fireball", "fireball", "dragon_fireball", "wither_skull", "llama_spit", "thrown_trident", "breeze_wind_charge_projectile"]);
/** projétil do jogo de verdade, atirado por ele */
export function disparar(p, tipo, vel = 1.6, desvio = 0, cima = 0) {
  const v = p.getViewDirection(), d = { x: v.x - v.z * desvio, y: v.y + cima, z: v.z + v.x * desvio }, o = soma(p.getHeadLocation(), v, op(p).cam ? 3.2 : 1.3);
  return tentar(() => { const e = p.dimension.spawnEntity(/** @type {any} */ ((COPIA.has(tipo) ? N : "minecraft:") + tipo), o), q = e.getComponent("minecraft:projectile"); if (q) { q.owner = p; q.shoot({ x: d.x * vel, y: d.y * vel, z: d.z * vel }); } else e.applyImpulse({ x: d.x * vel, y: d.y * vel, z: d.z * vel }); return e; }, "projétil " + tipo);
}
const investir = (f, dano, cima = 0.2) => (p) => { const v = frente(p), pegos = new Set(); p.applyKnockback({ x: v.x * f, z: v.z * f }, cima); repetir(p, 12, 1, () => { for (const e of inimigos(p, p.location, 2.4)) if (!pegos.has(e.id)) { pegos.add(e.id); ferir(p, e, dano ?? BICHOS[est(p).forma]?.[3] ?? 5, { quieto: true }); empurrar(e, v, 1.8, 0.45); } }); };
const pulo = (f, c) => (p) => { const v = frente(p); p.applyKnockback({ x: v.x * f, z: v.z * f }, c); };
const flecha = (efeito) => (p) => { const e = disparar(p, "arrow", 3); som(p.dimension, "random.bow", p.location, 1, 1); if (efeito && e) flechas.set(e.id, efeito); };
const flechas = new Map(); world.afterEvents.projectileHitEntity.subscribe((ev) => tentar(() => { const f = flechas.get(ev.projectile?.id); const e = ev.getEntityHit()?.entity; if (f && e) { flechas.delete(ev.projectile.id); ef(e, f, 8); } }, "flecha")); cada(1200, () => flechas.clear(), "flechas");
const chamar = (tipo, n) => (p) => { falar(p, "say"); const a = naMira(p, 30) ?? inimigos(p, p.location, 20)[0]; for (let i = 0; i < n; i++) { const v = cabe(p.dimension, soma(p.location, { x: Math.random() * 6 - 3, y: 0, z: Math.random() * 6 - 3 })); const e = tentar(() => p.dimension.spawnEntity(/** @type {any} */ (tipo), v), "chamar"); if (e && a?.isValid) { golpeDoMod.on = true; try { e.applyDamage(0.1, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: a }); } catch (x) { registrar("chamar", x); } golpeDoMod.on = false; } } };
const cura = (q, texto) => (p) => { curar(p, q); falar(p, "say"); aviso(p, texto); };
export const HAB = {
  carga: investir(2.6), arrancada: investir(4.2), cabecada: investir(3.6, 8, 0.3), bote: investir(2.2, undefined, 0.45), estocada: investir(3.6, 9, 0), rasante: investir(4.6, 8, -0.15), salto: pulo(1.8, 0.8), casco: (p) => { est(p).casco = system.currentTick + 120; ef(p, "slowness", 6, 4); aviso(p, "§fNo casco"); },
  leite: (p) => { for (const n of ["poison", "wither", "weakness", "slowness", "blindness", "hunger", "nausea"]) p.removeEffect(n); cura(8, "§fLeite fresco")(p); }, ovo: (p) => { p.dimension.spawnItem(new ItemStack("minecraft:egg"), p.location); som(p.dimension, "mob.chicken.plop", p.location); }, grama: (p) => { const b = bloco(p.dimension, acima(p.location, -0.5)); if (b?.typeId === "minecraft:grass_block") b.setType("minecraft:dirt"); cura(6, "§fGrama boa")(p); }, comer: cura(10, "§fCroc"), regenerar: (p) => { ef(p, "regeneration", 8, 2); aviso(p, "§fRegenerando"); }, danca: (p) => { for (const e of perto(p.dimension, p.location, 8)) curar(e, 4); falar(p, "say"); },
  cuspe: (p) => { disparar(p, "llama_spit", 1.6); som(p.dimension, "mob.llama.spit", p.location); }, patada: (p) => { falar(p, "attack"); area(p, soma(p.location, frente(p), 1.5), 4.5, BICHOS[est(p).forma][3], { joga: 0.8, cima: 0.9, quieto: true }); tremer(p, 0.15, 0.2); }, lingua: (p) => { const e = naMira(p, 12); if (!e) return aviso(p, "§7Nada ao alcance"); som(p.dimension, "mob.frog.tongue", p.location); repetir(p, 8, 1, () => e.isValid && !puxar(e, p.location, 1.4), () => ferir(p, e, 10, { quieto: true })); },
  farejar: (p) => { const l = ["torchflower_seeds", "pitcher_pod", "wheat_seeds", "bone", "coal", "emerald"]; som(p.dimension, "mob.sniffer.digging", p.location); depois(30, () => p.isValid && p.dimension.spawnItem(new ItemStack("minecraft:" + l[Math.floor(Math.random() * l.length)]), soma(p.location, frente(p)))); }, ferrao: (p) => { const e = naMira(p, 6); if (e) { ferir(p, e, 3, { quieto: true }); ef(e, "poison", 10); } falar(p, "say"); }, imitar: (p) => { const l = ["mob.zombie.say", "mob.creeper.say", "mob.ghast.scream", "mob.enderdragon.growl", "mob.wither.ambient"]; som(p.dimension, l[Math.floor(Math.random() * l.length)], p.location, 1.5, 1); }, eco: (p) => { const l = perto(p.dimension, p.location, 30).filter((e) => e.id !== p.id && vida(e)); falar(p, "say"); const n = {}; for (const e of l) { const k = e.typeId.split(":")[1]; n[k] = (n[k] ?? 0) + 1; } aviso(p, "§f" + (Object.entries(n).slice(0, 5).map(([k, q]) => `${q} ${k}`).join(", ") || "Silêncio")); },
  tinta: (p) => { tentar(() => { for (let i = 0; i < 8; i++) p.dimension.spawnParticle("minecraft:ink_emitter", p.location); }, "tinta"); for (const e of inimigos(p, p.location, 7)) ef(e, "blindness", 6); pulo(1.8, 0.3)(p); }, veneno: (p) => { som(p.dimension, "mob.puffer_fish.hurt", p.location); for (const e of inimigos(p, p.location, 4)) { ferir(p, e, 3, { quieto: true }); ef(e, "poison", 10); } },
  laser: (p) => { const e = naMira(p, 18); if (!e) return aviso(p, "§7Mire em alguém"); som(p.dimension, "mob.guardian.attack_loop", p.location); repetir(p, 8, 4, () => { if (!e.isValid) return false; const a = p.getHeadLocation(), v = sub(peito(e), a); for (let k = 0; k <= 1; k += 0.08) tentar(() => p.dimension.spawnParticle("minecraft:guardian_attack_particle", soma(a, v, k)), "laser"); }, () => e.isValid && ferir(p, e, BICHOS[est(p).forma]?.[3] ?? 6, { quieto: true, causa: "magic" })); }, maldicao_mar: (p) => { HAB.laser(p); for (const e of inimigos(p, p.location, 24)) ef(e, "mining_fatigue", 60, 2); som(p.dimension, "mob.elderguardian.curse", p.location); },
  chamar: chamar("minecraft:zombie", 3), chamar_traca: chamar("minecraft:silverfish", 4), tridente: (p) => { disparar(p, "thrown_trident", 2.4); som(p.dimension, "item.trident.throw", p.location); }, flecha: flecha(), flecha_lenta: flecha("slowness"), flecha_veneno: flecha("poison"), flecha_fraca: flecha("weakness"),
  explodir: (p) => { const s = est(p); if (s.pavio) return; s.pavio = true; som(p.dimension, "random.fuse", p.location, 1, 1); depois(26, () => { s.pavio = false; if (!p.isValid || s.forma !== "creeper") return; s.semExplosao = system.currentTick + 5; const onde = acima(p.location, 0.3), op = { breaksBlocks: cfg(p, "quebra", true) === true && world.gameRules.mobGriefing !== false }; try { p.dimension.createExplosion(onde, 3, { ...op, source: p }); } catch (e) { p.dimension.createExplosion(onde, 3, op); } }); },
  teleporte: (p) => { const de = { ...p.location }, a = cabe(p.dimension, pontoMira(p, 48)); tentar(() => p.dimension.spawnParticle("minecraft:portal_directional", acima(de, 1)), "portal"); som(p.dimension, "mob.endermen.portal", de); p.teleport(a); som(p.dimension, "mob.endermen.portal", a); }, pocao: (p) => { const c = pontoMira(p, 12); som(p.dimension, "mob.witch.throw", p.location); depois(10, () => { if (!p.isValid) return; tentar(() => p.dimension.spawnParticle("minecraft:splash_spell_emitter", c), "poção"); som(p.dimension, "random.glass", c); for (const e of inimigos(p, c, 4)) { ef(e, "poison", 15); ef(e, "slowness", 15); ferir(p, e, 6, { quieto: true, causa: "magic" }); } }); }, presas: (p) => { const v = frente(p); som(p.dimension, "mob.evocation_illager.prepare_attack", p.location); repetir(p, 14, 1, (i) => { const c = soma(p.location, v, 1.5 + i * 1.2); visual(p.dimension, "presas", c, 23); for (const e of inimigos(p, c, 1.5)) ferir(p, e, 6, { quieto: true, causa: "magic" }); }); }, rugir: (p) => { som(p.dimension, "mob.ravager.roar", p.location, 1, 1.4); tremer(p, 0.4, 0.5); area(p, p.location, 6, 6, { joga: 2.6, cima: 0.6, quieto: true }); },
  vento: (p) => { disparar(p, "breeze_wind_charge_projectile", 1.8); som(p.dimension, "mob.breeze.shoot", p.location); }, levitar: (p) => { const e = naMira(p, 24); som(p.dimension, "mob.shulker.shoot", p.location); if (!e) return aviso(p, "§7Mire em alguém"); depois(12, () => { if (e.isValid) { ferir(p, e, 4, { quieto: true }); ef(e, "levitation", 10); som(p.dimension, "mob.shulker.bullet.hit", e.location); } }); }, tres_bolas: (p) => { for (let i = 0; i < 3; i++) depois(i * 6, () => { if (p.isValid) { disparar(p, "small_fireball", 1.4, (i - 1) * 0.05); som(p.dimension, "mob.blaze.shoot", p.location); } }); }, bola_fogo: (p) => { som(p.dimension, "mob.ghast.charge", p.location, 1, 3); depois(12, () => { if (p.isValid) { disparar(p, "fireball", 1.2); som(p.dimension, "mob.ghast.fireball", p.location, 1, 3); est(p).semExplosao = system.currentTick + 10; } }); }, neve: (p) => { for (let i = 0; i < 3; i++) depois(i * 4, () => p.isValid && disparar(p, "snowball", 1.8, 0, 0.05)); som(p.dimension, "random.bow", p.location); },
  sonico: (p) => { som(p.dimension, "mob.warden.sonic_charge", p.location, 1, 2); depois(34, () => { if (!p.isValid) return; const o = p.getHeadLocation(), v = p.getViewDirection(); som(p.dimension, "mob.warden.sonic_boom", o, 1, 3); for (let k = 1; k < 20; k++) { const c = soma(o, v, k); tentar(() => p.dimension.spawnParticle("minecraft:sonic_explosion", c), "sônico"); for (const e of inimigos(p, c, 1.8)) { ferir(p, e, 10, { quieto: true, causa: "sonicBoom" }); empurrar(e, v, 1.6, 0.4); } } }); }, caveiras: (p) => { som(p.dimension, "mob.wither.shoot", p.location, 1, 2); est(p).semExplosao = system.currentTick + 30; for (const k of [-0.14, 0, 0.14]) disparar(p, "wither_skull", 1.6, k); }, sopro: (p) => { som(p.dimension, "mob.enderdragon.growl", p.location, 1, 4); disparar(p, "dragon_fireball", 1.8); repetir(p, 14, 2, (i) => { const c = soma(p.getHeadLocation(), p.getViewDirection(), 3 + i * 0.8); tentar(() => p.dimension.spawnParticle("minecraft:dragon_breath_trail", c), "sopro"); for (const e of inimigos(p, c, 3)) ferir(p, e, 5, { quieto: true, causa: "magic" }); }); },
  presente: (p) => { /** @type {any[][]} */ const l = [["emerald", 3], ["bread", 4], ["book", 2], ["apple", 3]], [k, n] = l[Math.floor(Math.random() * l.length)]; p.dimension.spawnItem(new ItemStack("minecraft:" + k, Number(n)), soma(acima(p.location, 1), frente(p))); falar(p, "yes"); }, sumir_mob: (p) => { const s = est(p), f = s.forma; if (!f || s.escondido > system.currentTick) return; s.escondido = system.currentTick + 100; s.intocavel = s.escondido; vestir(p, "Chest", item("forma_sumido")); depois(99, () => { if (p.isValid && s.forma === f) vestir(p, "Chest", item("forma_" + f)); }); },
};
export function habilidade(p) { const s = est(p), h = op(p).hab; if (!s.forma || !HAB[h]) return false; if ((s.cd.hab ?? 0) > system.currentTick) return true; s.cd.hab = system.currentTick + 14; tentar(() => HAB[h](p), "habilidade " + h); return true; }
/** bicho na mira vira a forma dele */
export function formaDoTipo(id) { const k = id.replace("minecraft:", ""); return BICHOS[k] ? k : { villager: "villager_v2", zombie_villager: "zombie_villager_v2", evoker: "evocation_illager", zombified_piglin: "zombie_pigman" }[k]; }
export { desperto, ehAlvo, dar };
