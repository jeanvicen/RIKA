// Amigos da Floresta: qualquer bicho por perto vira aliado de verdade. Segue, luta, defende e obedece até ele soltar.
import { world, system } from "@minecraft/server";
import { N, est, tentar, jogadores, desperto, cada, depois, fx, som, soma, sub, norm, dist, acima, peito, cabe, perto, inimigos, ameacas, naMira, ferir, curar, vida, aviso, defesa, empurrar, subida, rio, ehMonstro, visual } from "./nucleo.js";
import { acao } from "./passos.js";
import { poder } from "./registro.js";
const C = "Natureza", MARCA = "njsakura_aliada", TETO = 16;
const FORA = /player|item|xp_orb|armor_stand|npc|painting|boat|minecart|arrow|ender_dragon|wither$|villager|agent|crystal|fireball|trident|snowball|egg$|potion|tnt|falling|fishing|lightning|leash|area_effect/;
/** quanto cada tipo de corpo bate */
const forcaDe = (e) => { const h = vida(e)?.effectiveMax ?? 10; return h >= 80 ? 22 : h >= 30 ? 13 : h >= 15 ? 9 : 6; };
/** @type {Map<string, any>} */
const bando = new Map();
export const aliados = (p) => [...bando.values()].filter((a) => a.dono === p.id && a.e.isValid);
const donoDe = (e) => String(e.getDynamicProperty(N + "amo") ?? "");
function entrar(p, e) { e.addTag(MARCA); e.addTag("njsakura_amigo"); e.setDynamicProperty(N + "amo", p.id); bando.set(e.id, { e, dono: p.id, cd: 0, parado: 0 }); }
export function chamarFloresta(p) {
  const d = p.dimension, c = p.location, tem = aliados(p).length; acao(p, "conjurar"); subida(d, c, 5, { qtd: 60, tempo: 1.8, alto: 4, giro: 160 }); som(d, "beacon.activate", c, 1.7, 0.8);
  const l = perto(d, c, 26).filter((e) => !e.typeId.startsWith(N) && !FORA.test(e.typeId) && vida(e) && !e.hasTag(MARCA)).sort((a, b) => dist(a.location, c) - dist(b.location, c)).slice(0, Math.max(0, TETO - tem));
  l.forEach((e, i) => depois(i * 2, () => { if (!e.isValid || !p.isValid) return; const t = e.getComponent("minecraft:tameable"); if (t && !t.isTamed) tentar(() => t.tame(p), "amansar"); entrar(p, e); curar(e, 500); rio(d, peito(p), peito(e), { qtd: 16, tempo: 0.6 }); fx(d, "flor", acima(e.location, 1.4)); som(d, "random.orb", e.location, 1.2 + i * 0.05, 0.5); }));
  if (l.length) return void aviso(p, `§d${l.length + tem} amigos da floresta lutam por você`);
  if (tem) { for (const a of aliados(p)) { curar(a.e, 500); fx(d, "flor", acima(a.e.location, 1.4)); } return void aviso(p, `§dSeus ${tem} amigos foram curados`); }
  // ninguém por perto: a floresta manda alguém
  ["wolf", "wolf", "fox", "panda", "polar_bear"].forEach((k, i) => depois(8 + i * 4, () => { if (!p.isValid) return; const a = (i / 5) * 6.28, v = cabe(d, { x: c.x + Math.cos(a) * 5, y: c.y, z: c.z + Math.sin(a) * 5 }), e = tentar(() => d.spawnEntity(/** @type {any} */ ("minecraft:" + k), v), "bicho da floresta"); if (!e) return; tentar(() => e.getComponent("minecraft:tameable")?.tame(p), "amansar"); entrar(p, e); fx(d, "junta", acima(v, 0.8)); fx(d, "estouro", acima(v, 0.8)); })); aviso(p, "§dA floresta mandou cinco amigos");
}
const INSETO = /spider|bee$|silverfish|endermite/;
/** os insetos do mundo largam o que estiverem fazendo e entram no bando; sem nenhum por perto, saem do chão */
export function chamarInsetos(p) {
  const d = p.dimension, c = p.location, cor = "_borboleta", vaga = Math.max(0, TETO - aliados(p).length); acao(p, "conjurar"); subida(d, c, 5, { qtd: 60, tempo: 1.6, alto: 3, giro: 200, cor }); som(d, "mob.spider.say", c, 0.6, 1.4); const l = perto(d, c, 40).filter((e) => INSETO.test(e.typeId) && !e.hasTag(MARCA)).slice(0, vaga);
  l.forEach((e) => { entrar(p, e); curar(e, 500); rio(d, peito(p), peito(e), { qtd: 16, tempo: 0.6, cor }); }); if (l.length) return void aviso(p, `§5${l.length} insetos agora são seus`); if (!vaga) return void aviso(p, "§7O bando está cheio §8(solte alguns)");
  ["spider", "cave_spider", "bee", "bee", "spider"].slice(0, vaga).forEach((k, i) => depois(6 + i * 4, () => { if (!p.isValid) return; const a = i * 1.26, v = cabe(d, { x: c.x + Math.cos(a) * 4, y: c.y, z: c.z + Math.sin(a) * 4 }), e = tentar(() => d.spawnEntity(/** @type {any} */ ("minecraft:" + k), v), "inseto"); if (!e) return; entrar(p, e); fx(d, "sopro_borboleta", v); subida(d, v, 0.8, { qtd: 16, tempo: 0.7, alto: 2, cor }); })); aviso(p, "§5Os insetos saíram do chão por você");
}
export function soltarFloresta(p) { const l = aliados(p); for (const { e } of l) { bando.delete(e.id); e.removeTag(MARCA); e.removeTag("njsakura_amigo"); e.setDynamicProperty(N + "amo", undefined); fx(e.dimension, "petalas", peito(e)); } aviso(p, l.length ? `§d${l.length} amigos voltaram para a mata` : "§7Nenhum amigo com você"); }
/** quem eles atacam: o alvo que ele marcou, quem bateu nele, ou o monstro mais perto */
function alvoDe(p, a) { const s = est(p), m = s.marcado; if (m?.isValid && m.dimension.id === a.e.dimension.id && dist(m.location, a.e.location) < 40) return m; const l = ameacas(p, p.location, 18).filter((x) => !x.hasTag(MARCA)); if (!l.length) return undefined; return l.sort((x, y) => dist(x.location, a.e.location) - dist(y.location, a.e.location))[0]; }
// vão atrás do alvo (ou do dono) com impulso de verdade, saltam e mordem
cada(2, () => { const t = system.currentTick; let i = 0; for (const [id, a] of bando) { if (!a.e.isValid) { bando.delete(id); continue; } if ((i++ + t / 2) % 2) continue; const p = jogadores().find((q) => q.id === a.dono); if (!p) continue; const e = a.e;
  if (e.dimension.id !== p.dimension.id || dist(e.location, p.location) > 40) { if (p.isOnGround) tentar(() => e.teleport(cabe(p.dimension, soma(p.location, { x: 2, y: 0, z: 2 })), { dimension: p.dimension }), "seguir longe"); continue; }
  if (t >= (a.pensa ?? 0)) { a.pensa = t + 12; a.alvo = alvoDe(p, a); } const x = a.alvo?.isValid ? a.alvo : undefined, para = x ? x.location : p.location, h = dist(e.location, para), l = (e.getAABB?.().extent?.x ?? 0.5) + (x ? 0.9 : 0);
  if (x && h < l + 1.7) { if (t >= a.cd) { a.cd = t + 18; const v = norm(sub(peito(x), peito(e))); empurrar(e, v, 0.4, 0.28); ferir(p, x, forcaDe(e)); visual(e.dimension, "corte", peito(x), 6, { dir: v, escala: 0.8 }); som(e.dimension, "mob.wolf.bark", e.location, 0.8, 0.5); if (x.isValid && ehMonstro(x)) empurrar(x, v, 0.5, 0.2); } continue; }
  if (!x && h < 7) continue; const v = norm({ ...sub(para, e.location), y: 0 }), q = e.getVelocity(), k = x ? 0.34 : 0.24, preso = a.em && dist(a.em, e.location) < 0.12; a.em = { ...e.location };
  tentar(() => { e.applyImpulse({ x: v.x * k - q.x, y: (preso || para.y > e.location.y + 1.2) && (e.isOnGround || e.isInWater) ? 0.46 : 0, z: v.z * k - q.z }); e.setRotation({ x: 0, y: (Math.atan2(-v.x, v.z) * 180) / Math.PI }); }, "guiar bicho"); if (t % 20 < 4) fx(e.dimension, "petala", acima(e.location, 1)); } }, "amigos da floresta");
// ao entrar no mundo ou carregar o lugar, quem já era amigo volta para o bando
cada(60, () => { for (const p of jogadores()) for (const e of perto(p.dimension, p.location, 48)) if (e.hasTag(MARCA) && !bando.has(e.id) && donoDe(e) === p.id) bando.set(e.id, { e, dono: p.id, cd: 0 }); }, "reunir bando");
defesa(3, (p, ev) => { const q = ev.damageSource.damagingEntity; if (q?.isValid && q.hasTag(MARCA) && donoDe(q) === p.id) { ev.cancel = true; return true; } });
/** marca um inimigo para o bando inteiro */
export function marcar(p) { const x = naMira(p, 48); if (!x) return aviso(p, "§7Mire em alguém"); est(p).marcado = x; for (const a of bando.values()) if (a.dono === p.id) a.pensa = 0; acao(p, "apontar"); fx(p.dimension, "clarao_rosa", peito(x)); aviso(p, `§d${aliados(p).length} amigos avançam`); }
world.afterEvents.entityDie.subscribe(({ deadEntity: e }) => { bando.delete(e.id); });
poder(C, "animais", "Amigos da Floresta", "Todo bicho em volta, até monstro, passa a lutar por você. Sem bicho perto, a floresta manda cinco", "m_raposa", (p) => { if (desperto(p)) chamarFloresta(p); }, 40);
poder(C, "animais_atacam", "Bando: Atacar", "Seu bando inteiro cai em quem você olha", "m_raposa", marcar, 6);
poder(C, "animais_soltar", "Bando: Soltar", "Os bichos voltam à vida deles", "petala", soltarFloresta, 6);
export { inimigos };
