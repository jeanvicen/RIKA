// Estados do Suzaki: esquiva (50%), Sopro (100%), Fúria e a devolução de golpes. Tudo decidido antes de a vida baixar.
import { world, system, EntityDamageCause as C } from "@minecraft/server";
import { N, MASCARAS, tentar, cada, jogadores, agora, daqui, est, ativo, podeAgir, ladoDe, cabe, soma, menos, norma, tam, dist, peito, opcao, trocaOpcao, aviso, fala, ef, tiraEf, treme } from "./base.js";
import { part, som, peca, gesto, paraGesto, COR } from "./efeitos.js";
import { portao, golpe, vivo, vida, atira, fereExato, multiplica, empurra, emVolta } from "./combate.js";
import { rosto } from "./itens.js";

const GOLPES = new Set([C.entityAttack, C.projectile, C.magic, C.ramAttack, C.sonicBoom, C.maceSmash, C.entityExplosion]);
const INEVITAVEL = new Set([C.void, C.selfDestruct, C.override, C.starve]);
export const CHANCE = 50;

// ---------- Sopro: treina, desperta e liga ----------
export const treino = (p) => Math.min(100, Number(p.getDynamicProperty(N + "treino") ?? 0));
export const sabeSopro = (p) => treino(p) >= 100;
export const noSopro = (p) => est(p).sopro === true && ativo(p);
export function treina(p, n) {
  const t = treino(p); if (t >= 100) return; const novo = Math.min(100, t + n); p.setDynamicProperty(N + "treino", novo);
  if (novo < 100) { if (Math.floor(novo / 10) > Math.floor(t / 10)) aviso(p, `§aTreino do Sopro: §f${Math.floor(novo)}%`); return; }
  const d = p.dimension, l = p.location; gesto(p, "desperta"); som(d, "desperta", l, 1.2, 1.1); peca(d, "marca", l, { escala: 1.6, vida: 3, cor: COR.jade[0] }); part(d, "sobe", l, "jade", 60, 1.6); part(d, "clarao", peito(p), "jade", 1, 3);
  tentar(() => p.onScreenDisplay.setTitle("§aSopro", { subtitle: "§7O mundo respira, e você sente antes", fadeInDuration: 8, stayDuration: 55, fadeOutDuration: 14 })); fala(p, "§a[Suzaki] §fVocê aprendeu o Sopro. Ligue no orbe: desvio de 100% e punhos que atravessam."); ligaSopro(p, true);
}
export function ligaSopro(p, v) {
  const s = est(p); if (!!s.sopro === v) return; s.sopro = v; rosto(p); const d = p.dimension;
  if (v) { som(d, "sopro", p.location, 1, 1); peca(d, "onda", p.location, { escala: 2, vida: 0.7, cor: COR.jade[0] }); part(d, "sobe", p.location, "jade", 36, 1.2); aviso(p, "§aSopro ligado §7— nada te acerta"); } else aviso(p, "§7Sopro desligado");
}

// ---------- Fúria ----------
export const raiva = (p) => est(p).raiva ?? 0;
export const naFuria = (p) => (est(p).furia ?? 0) > agora() && ativo(p);
export const enche = (p, n) => { if (!naFuria(p)) est(p).raiva = Math.min(100, raiva(p) + n); };
export function enfurece(p) {
  const s = est(p); if (naFuria(p)) return aviso(p, "§cVocê já está em fúria"); s.raiva = Math.max(s.raiva ?? 0, 0);
  if (s.raiva < 30) return aviso(p, `§7Raiva em ${Math.floor(s.raiva)}% — precisa de 30%. Lute para encher.`);
  s.furia = agora() + Math.round(200 + s.raiva * 6); s.raiva = 0; rosto(p);
  const d = p.dimension, l = p.location; gesto(p, "desperta"); som(d, "furia", l, 1.4, 1); treme(p, 0.7, 0.7); peca(d, "onda", l, { escala: 5, vida: 0.8, cor: COR.furia[0] }); peca(d, "marca", l, { escala: 1.6, vida: 2, cor: COR.furia[0] });
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; peca(d, "chama", { x: l.x + Math.cos(a) * 1.9, y: l.y, z: l.z + Math.sin(a) * 1.9 }, { escala: 1.2, vida: 1.4, cor: COR.furia[0] }); }
  part(d, "explode", peito(p), "furia", 50, 2.4); part(d, "pedra", l, "terra", 26, 1.4); for (const e of emVolta(p, l, 6)) empurra(e, e.location.x - l.x, e.location.z - l.z, 1.6, 0.5);
  tentar(() => p.onScreenDisplay.setTitle("§4FÚRIA", { subtitle: "§cTudo que vier, volta", fadeInDuration: 2, stayDuration: 26, fadeOutDuration: 10 }));
}
export function acalma(p) { const s = est(p); s.furia = 0; rosto(p); tiraEf(p, "strength", "regeneration"); }
multiplica((p) => (naFuria(p) ? 1.8 : noSopro(p) ? 1.25 : 1));
/** devolve golpes? na fúria sempre; fora dela, se o Instinto estiver ligado no orbe */
export const devolvendo = (p) => naFuria(p) || opcao(p, "instinto", false);

// ---------- os desvios ----------
/** escolhe um movimento que faça sentido para o que está vindo e sai do lugar de verdade */
export function desvia(p, de, projetil) {
  const s = est(p), t = agora(); if (t - (s.desviou ?? -99) < 5) return; s.desviou = t; const d = p.dimension, l = p.location, L = ladoDe(p);
  const v = de ? norma({ x: de.x - l.x, y: 0, z: de.z - l.z }) : { x: L.fx, y: 0, z: L.fz }, frente = v.x * L.fx + v.z * L.fz, lateral = v.x * L.dx + v.z * L.dz, livre = (x, z, k) => cabe(d, { x: l.x + x * k, y: l.y + 0.1, z: l.z + z * k });
  let lado = Math.abs(lateral) > 0.35 ? -Math.sign(lateral) : Math.random() < 0.5 ? 1 : -1; if (!livre(L.dx * lado, L.dz * lado, 1.6)) lado = -lado;
  const cor = s.sopro ? "jade" : naFuria(p) ? "furia" : "brasa", chao = p.isOnGround, sorte = Math.random();
  peca(d, "sombra", l, { yaw: p.getRotation().y, vida: 0.42, cor: COR[cor][0] }); part(d, "risco", peito(p), cor, 8, 0.7); som(d, "esquiva", l, 0.8, 0.9 + Math.random() * 0.3);
  if (projetil && frente > 0.5 && de.y - l.y > 0.9 && sorte < 0.45) return gesto(p, "esquiva_ponte", 0.15);                       // projétil no peito: verga para trás e deixa passar por cima
  if (!projetil && frente > 0.4 && sorte < 0.35 && livre(-L.fx, -L.fz, 2.4)) { gesto(p, "mortal_tras", 0.12); return tentar(() => p.applyKnockback({ x: -v.x * 1.25, z: -v.z * 1.25 }, chao ? 0.42 : 0.1)); }   // golpe de frente: mortal para trás
  if (frente < -0.3 && sorte < 0.6 && livre(L.fx, L.fz, 2.4)) { gesto(p, "rolamento", 0.12); return tentar(() => p.applyKnockback({ x: -v.x * 1.3, z: -v.z * 1.3 }, 0.08)); }                                // pelas costas: rola para a frente
  gesto(p, sorte > 0.75 ? "esquiva_giro" : lado > 0 ? "esquiva_d" : "esquiva_e", 0.15); tentar(() => p.applyKnockback({ x: L.dx * lado * 1.05, z: L.dz * lado * 1.05 }, chao ? 0.14 : 0.02));
}
/** o projétil que errou segue viagem em vez de ficar preso no corpo */
function deixaPassar(p, pr) { tentar(() => { const v = pr.getVelocity(), u = norma(tam(v) > 0.05 ? v : menos(peito(p), pr.location)); pr.teleport(soma(peito(p), u, 1.7), { keepVelocity: true }); }); }

// ---------- segura e devolve ----------
function devolve(p, ag, dano, pr) {
  const d = p.dimension, cor = naFuria(p) ? "furia" : "jade"; if (!vivo(p) || !vivo(ag)) return; const flecha = pr && /arrow|trident/.test(pr.tipo);
  const v = norma(menos(ag.location, p.location)); const mao = soma(peito(p), v, 0.7);
  if (pr) {
    gesto(p, "apanha", 0.05); som(d, "apanha", mao, 1, 1); part(d, "clarao", mao, cor, 1, 0.9); part(d, "risco", mao, cor, 12, 0.8); const presa = peca(d, flecha ? "flecha" : "esfera", { x: mao.x, y: mao.y - 0.4, z: mao.z }, { escala: flecha ? 1 : 0.4, vida: 0.4, cor: COR[cor][0] }); void presa;
    daqui(6, () => { if (!vivo(p) || !vivo(ag)) return; gesto(p, "devolve", 0.15); });
    daqui(9, () => { if (!vivo(p) || !vivo(ag)) return; const de = soma(peito(p), v, 0.8); som(d, "lanca", de, 1, 0.8); atira(p, { tipo: flecha ? "flecha" : "esfera", cor, escala: flecha ? 1.2 : 0.55, de, dir: menos(peito(ag), de), vel: 2.2, alvo: ag, gira: 0.7, vida: 80, raio: 0.9, fantasma: true, so: ag.id, bate: (e, l) => { fereExato(p, e, dano); part(e.dimension, "explode", l, cor, 26, 1.4); part(e.dimension, "onda", l, cor, 1, 1.6); som(e.dimension, "impacto", l, 1, 1.1); } }); });
  } else {
    gesto(p, "apara", 0.08); som(d, "apara", mao, 1, 0.95 + Math.random() * 0.15); part(d, "risco", mao, "ouro", 18, 1.1); part(d, "clarao", mao, cor, 1, 1.1);
    daqui(4, () => { if (!vivo(p) || !vivo(ag)) return; gesto(p, "soco0", 0.1); const l = peito(ag); fereExato(p, ag, dano); part(d, "explode", l, cor, 24, 1.3); part(d, "onda", l, cor, 1, 1.8); som(d, "impacto", l, 1, 1); empurra(ag, v.x, v.z, 1.3, 0.35); });
  }
  aviso(p, `§cDevolvido: §f${Math.round(dano * 10) / 10}`);
}

// ---------- portões (só leitura aqui; o que muda o mundo vai em system.run) ----------
export const intocavel = (p, ticks) => { est(p).intocavel = Math.max(est(p).intocavel ?? 0, agora() + ticks); };
const jogador = (v) => v.typeId === "minecraft:player" && ativo(v);
portao(({ vitima: p, agressor, causa }) => jogador(p) && !INEVITAVEL.has(causa) && !golpe.certeiro && ((est(p).intocavel ?? 0) > agora() || agressor?.id === p.id), 1);
// queda com agilidade vira rolamento
portao(({ vitima: p, causa }) => { if (!jogador(p) || causa !== C.fall || !(opcao(p, "agil", false) || noSopro(p))) return false; system.run(() => { gesto(p, "rolamento", 0.12); som(p.dimension, "esquiva", p.location, 0.7, 0.7); part(p.dimension, "fumaca", p.location, "fumaca", 8, 0.5); const L = ladoDe(p); tentar(() => p.applyKnockback({ x: L.fx * 0.9, z: L.fz * 0.9 }, 0.05)); }); return true; }, 2);
// guarda da katana: apara o que vier pela frente
portao(({ vitima: p, agressor, causa, dano, ev }) => { if (!jogador(p) || !agressor || golpe.certeiro || !GOLPES.has(causa) || !((est(p).guarda ?? 0) > agora())) return false; const L = ladoDe(p), v = norma(menos(agressor.location, p.location)); if (v.x * L.fx + v.z * L.fz < 0.1) return false; const pr = recolhe(ev); system.run(() => { est(p).guarda = 0; paraGesto(p); devolve(p, agressor, dano, pr); treina(p, 3); }); return true; }, 3);
const recolhe = (ev) => { const e = tentar(() => ev.damageSource.damagingProjectile); if (!e) return undefined; const r = { tipo: e.typeId }; system.run(() => tentar(() => e.remove())); return r; };
portao(({ vitima: p, agressor, causa, dano, ev }) => {
  if (!jogador(p) || golpe.certeiro || !agressor || !GOLPES.has(causa) || !podeAgir(p) || !devolvendo(p)) return false;
  const s = est(p); if (agora() - (s.devolveu ?? -99) < 4) return true; s.devolveu = agora();                                   // vários golpes no mesmo instante: devolve um, ignora o resto
  const pr = causa === C.projectile ? recolhe(ev) : undefined; system.run(() => tentar(() => devolve(p, agressor, dano, pr))); return true;
}, 4);
portao(({ vitima: p, agressor, causa, ev }) => {
  if (!jogador(p) || golpe.certeiro || INEVITAVEL.has(causa)) return false; const pleno = noSopro(p);
  if (!pleno && (!agressor || !GOLPES.has(causa) || !opcao(p, "esquiva") || !podeAgir(p) || Math.random() * 100 >= CHANCE)) return false;
  const pr = tentar(() => ev.damageSource.damagingProjectile), de = pr ? { ...pr.location } : agressor ? { ...agressor.location } : undefined;
  if (de) system.run(() => tentar(() => { intocavel(p, 5); if (pr) deixaPassar(p, pr); desvia(p, de, !!pr); treina(p, 4); enche(p, 3); })); return true;
}, 6);

// ---------- o Sopro sente antes: sai da frente do projétil enquanto ele ainda vem ----------
const VOA = /arrow|trident|snowball|egg|fireball|skull|shulker_bullet|potion|wind_charge|llama_spit|ender_pearl/;
cada(2, () => {
  for (const p of jogadores()) {
    if (!noSopro(p) || devolvendo(p) || agora() - (est(p).desviou ?? -99) < 8) continue; const c = peito(p);
    for (const e of tentar(() => p.dimension.getEntities({ location: c, maxDistance: 7, excludeTypes: ["minecraft:item", "minecraft:xp_orb", "minecraft:player"] }), [])) {
      if (!VOA.test(e.typeId) || tentar(() => e.getComponent("minecraft:projectile")?.owner?.id) === p.id) continue; const v = e.getVelocity(), k = tam(v); if (k < 0.25) continue;
      const q = menos(c, e.location), t = (q.x * v.x + q.y * v.y + q.z * v.z) / (k * k); if (t < 0 || t > 5) continue;
      if (dist(soma(e.location, v, t), c) < 1.3) { intocavel(p, 8); desvia(p, { ...e.location }, true); treina(p, 2); break; }
    }
  }
});

// ---------- raiva enche apanhando, batendo e derrubando ----------
world.afterEvents.entityHurt.subscribe(({ hurtEntity: v, damage, damageSource: { damagingEntity: a } }) => tentar(() => { if (v.typeId === "minecraft:player" && ativo(v)) { enche(v, Math.min(25, damage * 4)); const h = vida(v); if (h && h.currentValue > 0 && h.currentValue <= h.effectiveMax * 0.3 && raiva(v) >= 30 && opcao(v, "furia_auto")) enfurece(v); } if (a?.typeId === "minecraft:player" && a.id !== v.id && ativo(a)) enche(a, 2); }));
world.afterEvents.entityDie.subscribe(({ damageSource: { damagingEntity: a } }) => tentar(() => { if (a?.typeId === "minecraft:player" && ativo(a)) { enche(a, 8); treina(a, 3); } }));

cada(10, () => {
  for (const p of jogadores()) {
    const s = est(p), d = p.dimension; if (!ativo(p)) continue;
    if (s.furia && s.furia <= agora()) { acalma(p); aviso(p, "§7A fúria passou"); }
    if (naFuria(p)) { ef(p, "regeneration", 30, 1); part(d, "chama", soma(p.location, { x: 0, y: 0.3, z: 0 }), "furia", 4, 0.5); part(d, "brasa", peito(p), "furia", 7, 0.6); }
    else if (s.sopro) part(d, "brasa", peito(p), "jade", 3, 0.7);
  }
});
/** tirou a máscara: nada continua ligado */
export function apagaEstados(p) { const s = est(p); s.sopro = false; s.furia = 0; s.guarda = 0; tiraEf(p, "strength", "regeneration", "speed", "jump_boost", "invisibility"); }
export const maos = (p) => (naFuria(p) ? "furia" : noSopro(p) ? "jade" : "brasa");
export { trocaOpcao, MASCARAS };
