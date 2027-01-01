// Cortes: sangue na lâmina, membro que voa, curativo que fica no corpo, e Oni que só morre sem a cabeça.
import { world, system, MolangVariableMap } from "@minecraft/server";
import { N, est, tentar, cada, depois, repetir, jogadores, cfg, setCfg, desperto, fx, som, soma, sub, norm, dist, acima, peito, frente, sorte, escolha, aviso, inv, mao, veste, vestir, item, dar, ef, vida, curar, tremer, visual, sumir, levar, achaChao, DIMENSOES, esfera, golpeDoMod } from "./nucleo.js";
import { acao } from "./passos.js";
import { cena, soltarCamera } from "./camera.js";
import { CURA_MEMBRO } from "./forja.js";
const ONI = N + "oni", LAMINA = /sword|_axe$|trident|katana|espada|foice|adaga|lamina|mace/, SECO = /skeleton|stray|bogged|wither|golem|blaze|slime|magma_cube|ghast|vex|allay|shulker|armor_stand|breeze|creaking|boat|minecart|copper/;
export const comSangue = () => world.getDynamicProperty(N + "sangue") !== false;
/** jato de sangue numa direção */
export function jorro(d, v, dir, f = 1) { if (!comSangue()) return; const m = new MolangVariableMap(); m.setFloat("variable.dx", dir.x * f); m.setFloat("variable.dy", dir.y * f); m.setFloat("variable.dz", dir.z * f); try { d.spawnParticle(N + "sangue_jorro", v, m); } catch (e) { /* longe demais */ } }
export const mancha = (d, v) => { if (!comSangue()) return; const y = achaChao(d, v, 1, 5); if (y !== undefined) fx(d, "sangue_mancha", { x: v.x, y: y + 0.03, z: v.z }); };
/** o pedaço sai girando, quica, deixa marca no chão e some */
function voar(d, tipo, v, dir, escala = 1) {
  if (!comSangue()) return; const e = visual(d, tipo, v, 130, { escala, giro: Math.random() * 360 }); if (!e) return; let q = { ...v }, k = { x: dir.x * 0.28 + sorte(-0.05, 0.05), y: 0.34 + Math.random() * 0.12, z: dir.z * 0.28 + sorte(-0.05, 0.05) }, g = Math.random() * 360, n = 0, pulou = 0;
  const id = system.runInterval(() => { if (!e.isValid || ++n > 120) { system.clearRun(id); return; } if (pulou < 2) { q = soma(q, k); k.y -= 0.045; g += 26 - pulou * 12; const y = achaChao(d, q, 1, 3); if (y !== undefined && q.y <= y && k.y < 0) { q.y = y; pulou++; k = { x: k.x * 0.4, y: pulou < 2 ? 0.14 : 0, z: k.z * 0.4 }; mancha(d, q); som(d, "land.slime", q, 0.8, 0.4); } else if (n % 2 === 0) fx(d, "sangue_pinga", q); levar(e, q, g); } else if (n === 112) sumir(e, 6); }, 1);
}
const lado = (e, k) => { const a = (e.getRotation().y * Math.PI) / 180, d = k[1] === "d" ? -1 : 1; return { x: Math.cos(a) * d, y: 0, z: Math.sin(a) * d }; };
/** onde fica o membro no corpo */
const ponto = (e, k, esc = 1) => soma(acima(e.location, (k[0] === "b" ? 1.3 : 0.7) * esc), lado(e, k), (k[0] === "b" ? 0.36 : 0.13) * esc);
const MEMBROS = ["be", "bd", "pe", "pd"], NOMES = { bd: "braço direito", be: "braço esquerdo", pd: "perna direita", pe: "perna esquerda" };

// ---------- gente: difícil de acontecer, sério quando acontece ----------
/** @returns {Record<string, number>} 1 = aberto, sangrando; 2 = enfaixado */
export const feridas = (p) => est(p).feridas ?? (est(p).feridas = tentar(() => JSON.parse(String(cfg(p, "feridas", "{}"))), "feridas") ?? {});
const guardar = (p) => setCfg(p, "feridas", JSON.stringify(feridas(p)));
const toca = (p, n, k, l) => tentar(() => p.playAnimation("animation.njkatana.j." + n, { controller: "njkatana_corte_" + k, ...(l ? { stopExpression: "0", players: l } : {}) }), "membro");
/** quem chega perto depois também vê o corpo como ele está */
function mostrar(p) {
  const s = est(p), f = feridas(p), perto = p.dimension.getPlayers({ location: p.location, maxDistance: 72 }); s.verCorte ??= {};
  for (const k of MEMBROS) { if (f[k]) { const v = (s.verCorte[k] ??= new Set()), novos = perto.filter((q) => !v.has(q.id)); s.verCorte[k] = new Set(perto.map((q) => q.id)); if (novos.length) toca(p, "sem_" + k, k, novos); } else if (s.verCorte[k]) { delete s.verCorte[k]; toca(p, "nada", k); } }
  const abertos = MEMBROS.filter((k) => f[k] === 1), k = abertos.at(-1) ?? MEMBROS.filter((x) => f[x]).at(-1), quer = k ? N + (f[k] === 1 ? "toco_" : "faixa_") + k : undefined, tem = veste(p, "Offhand"); if (tem?.typeId === quer) return;
  if (tem && !/^njkatana:(toco|faixa)_/.test(tem.typeId)) { if (!quer) return; vestir(p, "Offhand"); dar(p, tem); } if (!quer) return void vestir(p, "Offhand"); const it = item(quer); it.keepOnDeath = true; it.lockMode = /** @type {any} */ ("slot"); vestir(p, "Offhand", it);
}
const limparSobra = (p) => { const c = inv(p); for (let i = 0; i < c.size; i++) if (/^njkatana:(toco|faixa)_/.test(c.getItem(i)?.typeId ?? "")) c.setItem(i); };
export function cortarMembro(p, k, de) {
  const s = est(p), f = feridas(p), d = p.dimension, v = ponto(p, k), dir = norm(soma(lado(p, k), de ? norm({ ...sub(p.location, de), y: 0 }) : lado(p, k))); f[k] = 1; s.corteEmT = system.currentTick; s.cresceEm = system.currentTick + 120; guardar(p); mostrar(p);
  voar(d, k[0] === "b" ? "braco_voa" : "perna_voa", v, dir); repetir(p, 8, 2, () => jorro(p.dimension, ponto(p, k), { ...dir, y: 0.5 }, 1)); fx(d, "sangue", v); mancha(d, v); som(d, "mob.slime.attack", v, 0.6, 1); som(d, "item.trident.hit", v, 0.7, 1); tremer(p, 0.4, 0.4); ef(p, "slowness", 2, 2);
  p.onScreenDisplay.setTitle(" ", { subtitle: `§4Cortaram seu ${NOMES[k]}`.replace("seu perna", "sua perna"), fadeInDuration: 2, stayDuration: 30, fadeOutDuration: 12 }); if (!s.raca) p.sendMessage("§cVocê está sangrando. §7Faça uma §fbandagem§7 só com madeira (3 tábuas ou 2 troncos, na mochila mesmo) e segure na mão.");
}
export function regenerar(p, k) { const f = feridas(p); if (!f[k]) return; delete f[k]; guardar(p); mostrar(p); const v = ponto(p, k); fx(p.dimension, "regenera", v); som(p.dimension, "mob.warden.heartbeat", v, 1.4, 1); }
CURA_MEMBRO.f = (p) => { for (const k of MEMBROS) regenerar(p, k); };
const podeCortar = (p) => { const s = est(p); return !s.forma && !s.fora && !s.gigante && !s.avatar && !s.cobras && !(s.furia > 0) && !s.kagune && (s.intocavel ?? 0) < system.currentTick; };
world.afterEvents.entityHurt.subscribe(({ hurtEntity: e, damage, damageSource: q }) => tentar(() => {
  if (!e?.isValid || damage <= 0 || q.cause !== "entityAttack" || !comSangue()) return; const a = q.damagingEntity; if (!a?.isValid || SECO.test(e.typeId) || (e.typeId.startsWith(N) && ![ONI, N + "aldeao"].includes(e.typeId))) return;
  const arma = a.typeId === ONI || (a.typeId === "minecraft:player" ? LAMINA.test(mao(/** @type {any} */ (a))?.typeId ?? "") : LAMINA.test(tentar(() => a.getComponent("minecraft:equippable")?.getEquipment(/** @type {any} */ ("Mainhand"))?.typeId, "arma") ?? "")); if (!arma) return;
  const s = est(e), t = system.currentTick; if ((s.sangueEm ?? 0) <= t) { s.sangueEm = t + 4; const v = peito(e), w = norm({ ...sub(e.location, a.location), y: 0 }); fx(e.dimension, "sangue", v); if (damage >= 8) jorro(e.dimension, v, { x: w.x, y: 0.35, z: w.z }, 0.7); if (Math.random() < 0.3) mancha(e.dimension, soma(e.location, w, 0.8)); }
  if (e.typeId !== "minecraft:player") return; const p = /** @type {any} */ (e); if (damage < 8 || t - (s.corteEmT ?? -9999) < 1200 || !podeCortar(p) || !(vida(p)?.currentValue > 0) || Math.random() > Math.min(0.09, 0.03 + damage * 0.0025)) return;
  const r = Math.random(), k = r < 0.5 ? "be" : r < 0.67 ? "pe" : r < 0.85 ? "pd" : "bd"; if (!feridas(p)[k]) cortarMembro(p, k, a.location);
}, "sangue e corte"));
cada(20, () => { for (const p of jogadores()) { const s = est(p), f = feridas(p), l = Object.keys(f); mostrar(p); if (!l.length) { if (system.currentTick % 100 < 20) limparSobra(p); continue; } limparSobra(p); const oni = !!s.raca, t = system.currentTick;
  if (oni && t >= (s.cresceEm ?? 0)) { const k = l[0]; s.cresceEm = t + 60; acao(p, "arranca"); repetir(p, 4, 4, () => fx(p.dimension, "regenera", ponto(p, k))); depois(14, () => p.isValid && regenerar(p, k)); continue; }
  const abertos = l.filter((k) => f[k] === 1); if (l.some((k) => k[0] === "p")) ef(p, "slowness", 2, abertos.some((k) => k[0] === "p") ? 2 : 0); if (l.some((k) => k[0] === "b")) { ef(p, "weakness", 2, 0); ef(p, "mining_fatigue", 2, 0); }
  for (const k of abertos) { const v = ponto(p, k); fx(p.dimension, "sangue_pinga", v); if (Math.random() < 0.5) mancha(p.dimension, p.location); } if (!abertos.length || oni || ["Creative", "Spectator"].includes(String(p.getGameMode()))) continue;
  s.sangra = (s.sangra ?? 0) + 1; if (s.sangra % 2) continue; const h = vida(p); if (!h || h.currentValue <= 0) continue; if (h.currentValue > 1) h.setCurrentValue(h.currentValue - 1); else p.applyDamage(1000, { cause: /** @type {any} */ ("none") }); if (s.sangra % 10 === 0) aviso(p, "§4Sangrando... §7segure uma bandagem"); } }, "sangrar");
// segurou a bandagem, já usou
cada(4, () => { for (const p of jogadores()) { const s = est(p); if (mao(p)?.typeId !== N + "bandagem" || s.enfaixando) continue; const f = feridas(p), k = MEMBROS.filter((x) => f[x] === 1).at(-1); if (!k) continue; s.enfaixando = true; acao(p, "enfaixa"); som(p.dimension, "armor.equip_leather", p.location, 1.2, 1);
  depois(18, () => { s.enfaixando = false; if (!p.isValid || f[k] !== 1) return; const c = inv(p), it = mao(p); if (it?.typeId !== N + "bandagem") return aviso(p, "§7Segure a bandagem até terminar"); if (it.amount > 1) { it.amount--; c.setItem(p.selectedSlotIndex, it); } else c.setItem(p.selectedSlotIndex); f[k] = 2; guardar(p); mostrar(p); curar(p, 4); ef(p, "regeneration", 5); fx(p.dimension, "brilho", ponto(p, k)); som(p.dimension, "armor.equip_leather", p.location, 0.9, 1); aviso(p, `§aEnfaixado. §7O sangue parou`); }); } }, "bandagem");
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => tentar(() => { const s = est(p); s.verCorte = {}; s.enfaixando = false; if (!initialSpawn) { for (const k of MEMBROS) toca(p, "nada", k); s.feridas = {}; guardar(p); if (/^njkatana:(toco|faixa)_/.test(veste(p, "Offhand")?.typeId ?? "")) vestir(p, "Offhand"); limparSobra(p); } }, "renascer inteiro"));
world.afterEvents.playerDimensionChange.subscribe(({ player: p }) => { est(p).verCorte = {}; });

// ---------- Oni: perde pedaço, cresce de novo, e só para sem a cabeça ----------
/** @type {Map<string, any>} */
const onis = new Map(); const fim = new Set(), DIRETO = new Set(["void", "selfDestruct", "override"]);
export const dadosDoOni = (e) => { let o = onis.get(e.id); if (!o) onis.set(e.id, (o = { faltam: {} })); return o; };
const esc = (e) => Number(tentar(() => e.getProperty(N + "escala"), "escala") ?? 1), classe = (e) => Number(e.getProperty(N + "classe")), P = (e, k, v) => tentar(() => e.setProperty(N + k, v), "corpo do oni");
/** ganchos que onis.js preenche: voltar a caçar e sossegar */
export const ONI_FAZ = { cacar: (e) => {}, parar: (e) => {} };
world.beforeEvents.entityHurt.subscribe((ev) => {
  const e = ev.hurtEntity; if (e?.typeId !== ONI || ev.cancel) return; const q = ev.damageSource, a = q.damagingEntity; if (fim.has(e.id) || DIRETO.has(String(q.cause))) return; const o = dadosDoOni(e), h = vida(e); if (!h) return;
  if (o.morto) { ev.cancel = true; return; } if (ev.damage >= 9999) { ev.cancel = true; system.run(() => tentar(() => decapitar(e, a), "decapitar")); return; }
  if (o.joelhos) { ev.cancel = true; if (a && system.currentTick - o.desde > 8) system.run(() => tentar(() => decapitar(e, a), "decapitar")); return; }
  if (ev.damage < h.currentValue) return; ev.cancel = true; system.run(() => tentar(() => ajoelhar(e, a), "ajoelhar"));
});
function ajoelhar(e, quem) {
  if (!e.isValid) return; const o = dadosDoOni(e), d = e.dimension, v = peito(e), t = system.currentTick; if (o.joelhos || o.morto) return; o.joelhos = true; o.desde = t; e.addTag("njs_joelhos"); ONI_FAZ.parar(e); e.setProperty(N + "acao", 14); vida(e).setCurrentValue(Math.max(1, vida(e).effectiveMax * 0.06)); fx(d, "sangue", v); jorro(d, v, { x: 0, y: 0.8, z: 0 }, 1); mancha(d, e.location); som(d, "mob.ravager.stun", v, 0.8, 1); if (!o.faltam.bd || !o.faltam.be) cortarOni(e, o.faltam.be ? "bd" : "be", quem?.isValid ? quem.location : undefined, 120);
  for (const p of d.getPlayers({ location: e.location, maxDistance: 16 })) p.onScreenDisplay.setTitle(" ", { subtitle: "§cAgora! §fCorte a cabeça", fadeInDuration: 0, stayDuration: 24, fadeOutDuration: 8 });
  depois(90, () => { if (!e.isValid || o.morto) return; o.joelhos = false; e.removeTag("njs_joelhos"); e.setProperty(N + "acao", 0); const h = vida(e); h?.setCurrentValue(h.effectiveMax * 0.45); esfera(d, acima(e.location, 1), 0.4, 4, { qtd: 70, tempo: 0.8, cor: "_carmesim" }); fx(d, "regenera", peito(e)); som(d, "mob.ravager.roar", e.location, 0.7, 1); for (const p of d.getPlayers({ location: e.location, maxDistance: 16 })) aviso(p, "§4Ele se regenerou! §7Só morre sem a cabeça"); ONI_FAZ.cacar(e); });
}
/** o golpe que acaba com ele */
export function decapitar(e, quem) {
  if (!e?.isValid) return; const o = dadosDoOni(e); if (o.morto) return; o.morto = true; e.addTag("njs_joelhos"); ONI_FAZ.parar(e); const d = e.dimension, k = esc(e), w = quem?.isValid ? norm({ ...sub(e.location, quem.location), y: 0 }) : { x: 0, y: 0, z: 1 }, pesc = () => acima(e.location, 1.35 * k); P(e, "c_cab", 0); e.setProperty(N + "acao", 14);
  const p = quem?.typeId === "minecraft:player" ? quem : undefined; if (p) { if (p.isOnGround) acao(p, "decapita"); tremer(p, 0.5, 0.4); if (classe(e) > 2 && cfg(p, "cinema", true) !== false) { const f = { x: -w.z, y: 0, z: w.x }; cena(p, acima(soma(soma(e.location, f, 4.5 * k), w, -1), 1.6), acima(e.location, 1.2 * k), 0, 30); depois(20, () => p.isValid && soltarCamera(p)); } }
  voar(d, "cabeca_voa", acima(e.location, 1.55 * k), w, k); som(d, "item.trident.hit", pesc(), 0.5, 1.5); som(d, "random.anvil_land", pesc(), 1.9, 0.4); let n = 0; const id = system.runInterval(() => { if (!e.isValid || ++n > 26) { system.clearRun(id); return; } jorro(d, pesc(), { x: sorte(-0.2, 0.2), y: 1, z: sorte(-0.2, 0.2) }, 1.1); if (n % 6 === 0) mancha(d, soma(e.location, { x: sorte(-1, 1), y: 0, z: sorte(-1, 1) })); if (n > 12) fx(d, "cinza_oni", acima(e.location, k)); }, 1);
  depois(28, () => { if (!e.isValid) return; fim.add(e.id); for (let i = 0; i < 4; i++) fx(d, "cinza_oni", acima(e.location, 0.4 + i * 0.4 * k)); som(d, "random.fizz", e.location, 0.7, 1); golpeDoMod.on = true; try { if (quem?.isValid) tentar(() => e.applyDamage(99999, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: quem }), "fim do oni"); } finally { golpeDoMod.on = false; } if (e.isValid && vida(e)?.currentValue > 0) e.kill(); });
}
export function cortarOni(e, k, de, tempo) {
  const o = dadosDoOni(e), d = e.dimension, s = esc(e), v = ponto(e, k, s); if (o.faltam[k]) return; o.faltam[k] = true; P(e, "c_" + k, 0); const w = norm(soma(lado(e, k), de ? norm({ ...sub(e.location, de), y: 0 }) : lado(e, k))); voar(d, k[0] === "b" ? "braco_voa" : "perna_voa", v, w, s); let n = 0; const id = system.runInterval(() => { if (!e.isValid || ++n > 8) { system.clearRun(id); return; } jorro(d, ponto(e, k, s), { ...w, y: 0.5 }, 1); }, 2); mancha(d, v); som(d, "mob.slime.attack", v, 0.5, 1); if (k[0] === "p") ef(e, "slowness", 3, 2); else ef(e, "weakness", 3, 0);
  depois(tempo ?? Math.round(sorte(100, 180) - classe(e) * 14), () => { if (!e.isValid || o.morto) return; let i = 0; som(d, "mob.warden.heartbeat", e.location, 1.3, 1); const r = system.runInterval(() => { if (!e.isValid || ++i > 10) { system.clearRun(r); delete o.faltam[k]; return; } P(e, "c_" + k, i / 10); if (i % 2) fx(d, "regenera", ponto(e, k, s)); }, 2); });
}
world.afterEvents.entityHurt.subscribe(({ hurtEntity: e, damage, damageSource: q }) => tentar(() => { if (e?.typeId !== ONI || !e.isValid || q.cause !== "entityAttack" || !q.damagingEntity?.isValid || q.damagingEntity.typeId === ONI) return; const o = dadosDoOni(e), h = vida(e); o.bateu = system.currentTick; if (o.morto || o.joelhos || !h || damage < Math.min(14, h.effectiveMax * 0.05) || Math.random() > 0.2) return; const l = MEMBROS.filter((k) => !o.faltam[k]); if (l.length > 1) cortarOni(e, escolha(l), q.damagingEntity.location); }, "cortar oni"));
// eles cicatrizam sozinhos enquanto ninguém bate
cada(20, () => { for (const d of DIMENSOES) try { for (const e of world.getDimension(d).getEntities({ type: ONI })) { const o = dadosDoOni(e), h = vida(e); if (!h || o.morto || o.joelhos) continue; if (!o.visto) { o.visto = true; for (const k of ["c_bd", "c_be", "c_pd", "c_pe", "c_cab"]) P(e, k, 1); if (e.hasTag("njs_joelhos")) { e.removeTag("njs_joelhos"); e.setProperty(N + "acao", 0); } } if (system.currentTick - (o.bateu ?? 0) > 60 && h.currentValue < h.effectiveMax) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + h.effectiveMax * 0.02)); } } catch (x) { /* dimensão fechada */ } }, "oni cicatriza");
world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => { onis.delete(id); fim.delete(id); });
export { frente, dist, desperto };
