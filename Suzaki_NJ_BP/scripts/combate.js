// Combate: quem pode ser alvo, mira com ajuda para o celular, dano, selos que prendem e projéteis que perseguem.
import { world, EntityDamageCause } from "@minecraft/server";
import { N, tentar, cada, agora, daqui, impede, ef, tiraEf, dist, soma, menos, norma, tam, angulos, peito, ponto as bateuEm } from "./base.js";
import { COR, part, peca, mexe, apaga } from "./efeitos.js";

export const vida = (e) => tentar(() => e.getComponent("minecraft:health"));
export const vivo = (e) => tentar(() => e.isValid && (vida(e)?.currentValue ?? 0) > 0, false);
/** roda f daqui a n ticks se o jogador ainda estiver vivo e no mundo */
export const depois = (n, p, f) => daqui(n, () => { if (vivo(p)) f(); });
const nosso = (e) => e.typeId.startsWith(N);
const deles = (p, e) => tentar(() => e.getComponent("minecraft:tameable")?.tamedToPlayerId === p.id, false);
const pvp = () => tentar(() => world.gameRules.pvp !== false, true);

// ---------- rivais: quem trocou golpes com o jogador no último minuto ----------
const rivais = new Map();
export function marcaRival(a, b) { let m = rivais.get(a.id); if (!m) rivais.set(a.id, m = new Map()); m.set(b.id, agora() + 1200); }
const rival = (p, e) => (rivais.get(p.id)?.get(e.id) ?? 0) > agora();
world.afterEvents.entityHurt.subscribe(({ hurtEntity: v, damageSource: { damagingEntity: a } }) => tentar(() => { if (!a || !v || a.id === v.id) return; if (v.typeId === "minecraft:player") marcaRival(v, a); if (a.typeId === "minecraft:player") marcaRival(a, v); }));
world.afterEvents.playerLeave.subscribe(({ playerId }) => rivais.delete(playerId));
cada(1200, () => { for (const m of rivais.values()) for (const [k, t] of m) if (t < agora()) m.delete(k); });

/** pode ser mirado direto? (qualquer ser vivo que não seja do próprio jogador) */
export const miravel = (p, e) => tentar(() => e.id !== p.id && !nosso(e) && e.typeId !== "minecraft:armor_stand" && vivo(e) && !deles(p, e) && (e.typeId !== "minecraft:player" || (pvp() && !["Creative", "Spectator"].includes(String(e.getGameMode())))), false);
/** entra no dano em área? só monstros e rivais: vaca, aldeão e amigo ficam de fora */
export const hostil = (p, e) => miravel(p, e) && (rival(p, e) || tentar(() => e.getComponent("minecraft:type_family")?.hasTypeFamily("monster"), false));
export const emVolta = (p, centro, raio, dim = p.dimension) => tentar(() => dim.getEntities({ location: centro, maxDistance: raio, excludeTypes: ["minecraft:item", "minecraft:xp_orb"] }), []).filter((e) => hostil(p, e));
export const aliados = (p, raio) => tentar(() => p.dimension.getPlayers({ location: p.location, maxDistance: raio }), []).filter((o) => o.id !== p.id && !rival(p, o) && !rival(o, p));

/** alvo na mira; se errar por pouco, pega quem está mais perto do centro da tela */
export function mira(p, alcance = 24) {
  const olho = p.getHeadLocation(), v = p.getViewDirection();
  const bate = tentar(() => p.dimension.getBlockFromRay(olho, v, { maxDistance: alcance, includePassableBlocks: false, includeLiquidBlocks: false }));
  const parede = bate ? dist(olho, bateuEm(bate)) : alcance;
  let alvo = tentar(() => p.getEntitiesFromViewDirection({ maxDistance: alcance }), []).find((h) => h.distance <= parede + 1 && miravel(p, h.entity))?.entity;
  if (!alvo) {
    let melhor = 0.955;
    for (const e of tentar(() => p.dimension.getEntities({ location: soma(olho, v, alcance / 2), maxDistance: alcance / 2 + 3 }), [])) {
      if (!hostil(p, e)) continue;
      const d = menos(peito(e), olho), t = tam(d); if (t > parede + 1 || t < 0.5) continue;
      const c = (d.x * v.x + d.y * v.y + d.z * v.z) / t; if (c > melhor) { melhor = c; alvo = e; }
    }
  }
  const ponto = alvo ? peito(alvo) : soma(olho, v, Math.max(0.5, parede - 0.2));
  return { alvo, ponto, bloco: bate, dir: v, olho };
}

// ---------- dano ----------
/** golpe nosso em andamento: os portões sabem que veio do script e não do soco comum do jogo */
export const golpe = { nosso: false, certeiro: false };
const poder = [];                                    // multiplicadores (fúria etc.)
export const multiplica = (f) => poder.push(f);
export function fere(p, e, n, o = {}) {
  if (!vivo(e) || !vivo(p) || (e.typeId === "minecraft:player" && !miravel(p, e))) return false;
  const k = o.exato ? 1 : poder.reduce((a, f) => a * (tentar(() => f(p, e), 1) ?? 1), 1), antes = { ...golpe };
  golpe.nosso = true; golpe.certeiro = !!o.exato;
  try { return e.applyDamage(n * k, { cause: o.causa ?? EntityDamageCause.magic, damagingEntity: p }); } catch { return false; } finally { Object.assign(golpe, antes); }
}
/** devolve exatamente n de vida perdida: nem armadura nem o tempo de invulnerabilidade mudam a conta */
export function fereExato(p, e, n) {
  const antes = vida(e)?.currentValue; if (antes === undefined || !vivo(e)) return false;
  fere(p, e, n, { exato: true }); if (!vivo(e)) return true;
  if (antes - n > 0) tentar(() => vida(e).setCurrentValue(antes - n)); else fere(p, e, n * 4 + 20, { exato: true });
  return true;
}
export const empurra = (e, dx, dz, h, v) => tentar(() => { const d = Math.hypot(dx, dz) || 1; e.applyKnockback({ x: dx / d * h, z: dz / d * h }, v); }) ?? tentar(() => { const d = Math.hypot(dx, dz) || 1; e.applyImpulse({ x: dx / d * h * 0.5, y: v * 0.5, z: dz / d * h * 0.5 }); });

// ---------- prender (atordoado) e selar (fora do tempo: não age e não se fere) ----------
const TRAVA = ["slowness", "weakness", "mining_fatigue"];
const presos = new Map();                            // id -> { e, l, dim, fim, selo, aoFim }
export function prende(e, ticks, o = {}) {
  const v = presos.get(e.id); if (v?.selo && !o.selo) return;
  presos.set(e.id, { e, l: { ...e.location }, dim: e.dimension.id, fim: agora() + ticks, selo: !!o.selo, aoFim: o.aoFim });
}
export const preso = (e) => presos.has(e.id);
export const selado = (e) => presos.get(e.id)?.selo === true;
export function solta(e) { const v = presos.get(e.id); if (!v) return; presos.delete(e.id); tiraEf(e, ...TRAVA); tentar(() => v.aoFim?.()); }
impede((p) => presos.has(p.id));
cada(2, () => {
  for (const [id, v] of presos) {
    const e = v.e;
    if (!vivo(e) || e.dimension.id !== v.dim) { presos.delete(id); tentar(() => v.aoFim?.()); continue; }
    if (agora() >= v.fim) { solta(e); continue; }
    for (const f of TRAVA) ef(e, f, 12, 250);
    if (dist(e.location, v.l) > 0.35) tentar(() => { e.teleport(v.l, { keepVelocity: false }); e.clearVelocity(); });
  }
});

// ---------- portão do dano: todos os escudos do mod decidem aqui, antes de a vida baixar ----------
const portoes = [];
/** f({ vitima, agressor, causa, dano, ev }) -> true cancela o golpe. Só leitura: mudanças no mundo vão em system.run */
export const portao = (f, ordem = 5) => { portoes.push([ordem, f]); portoes.sort((a, b) => a[0] - b[0]); };
world.beforeEvents.entityHurt.subscribe((ev) => {
  const c = { vitima: ev.hurtEntity, agressor: ev.damageSource.damagingEntity, causa: ev.damageSource.cause, dano: ev.damage, ev };
  for (const [, f] of portoes) if (tentar(() => f(c), false) === true) { ev.cancel = true; return; }
});
const SEMPRE = new Set(["void", "selfDestruct", "override", "suicide"]);
portao(({ vitima, agressor, causa }) => !SEMPRE.has(causa) && (selado(vitima) || (agressor && presos.has(agressor.id))), 0);

// ---------- projéteis ----------
const tiros = new Set();
/** o = { tipo, cor (nome), rola, escala, de, dir, vel, alvo, gira (0..1), vida (ticks), raio, bate(e, loc), fim(loc), rastro } */
export function atira(p, o) {
  if (tiros.size > 90) return undefined;
  const a = angulos(o.dir), e = peca(p.dimension, o.tipo ?? "esfera", o.de, { yaw: a.yaw, pitch: a.pitch, escala: o.escala ?? 0.6, vida: (o.vida ?? 60) / 20 + 1, cor: COR[o.cor]?.[0] ?? 0, rola: o.rola });
  const t = { p, e, dim: p.dimension, l: { ...o.de }, d: norma(o.dir), morre: agora() + (o.vida ?? 60), espera: agora() + (o.espera ?? 0), acertou: new Set(), ...o }; tiros.add(t); return t;
}
export const cancelaTiros = (dim, centro, raio, menosDe) => { let n = 0; for (const t of tiros) if (t.dim.id === dim.id && t.p.id !== menosDe && dist(t.l, centro) <= raio) { tiros.delete(t); apaga(t.e); n++; } return n; };
const barreiras = []; export const barreira = (f) => barreiras.push(f);
cada(1, () => {
  for (const t of tiros) {
    const fim = (hit) => { tiros.delete(t); apaga(t.e); tentar(() => t.fim?.(t.l, hit)); };
    if (!tentar(() => t.p.isValid, false) || agora() >= t.morre) { fim(false); continue; }
    if (agora() < t.espera) continue;
    if (t.alvo && !vivo(t.alvo)) t.alvo = undefined;
    if (t.alvo) { const q = norma(menos(peito(t.alvo), t.l)), g = t.gira ?? 0.2; t.d = norma({ x: t.d.x + (q.x - t.d.x) * g, y: t.d.y + (q.y - t.d.y) * g, z: t.d.z + (q.z - t.d.z) * g }); }
    const prox = soma(t.l, t.d, t.vel);
    const pe = tentar(() => t.dim.getBlockFromRay(t.l, t.d, { maxDistance: t.vel, includePassableBlocks: false, includeLiquidBlocks: false }));
    if (barreiras.some((f) => tentar(() => f(t.dim, t.l, prox, t.p), false))) { part(t.dim, "explode", t.l, "brasa", 10, 0.8); fim(false); continue; }
    if (pe && !t.fantasma) { t.l = bateuEm(pe); fim(true); continue; }
    t.l = prox; const a = angulos(t.d); mexe(t.e, { x: t.l.x, y: t.l.y - 0.5 * (t.escala ?? 0.6), z: t.l.z }, a.yaw, a.pitch); if (t.rastro !== false) tentar(() => t.anda?.(t.l, t.d)), part(t.dim, "rastro", t.l, t.cor, 1, 0.34 * (t.escala ?? 0.6) + 0.1);
    const r = t.raio ?? 0.9; let parou = false;
    for (const e of tentar(() => t.dim.getEntities({ location: t.l, maxDistance: r + 1.6 }), [])) {
      if (t.acertou.has(e.id) || !(t.so ? e.id === t.so : e.id === t.alvo?.id || hostil(t.p, e)) || dist(peito(e), t.l) > r + 0.6) continue;
      t.acertou.add(e.id); tentar(() => t.bate?.(e, t.l)); if (!t.atravessa) { parou = true; break; }
    }
    if (parou) fim(true);
  }
});
