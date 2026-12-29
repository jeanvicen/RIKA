// As 8 armas flutuantes: seguem o dono, miram o alvo travado e atiram.
import { system, EquipmentSlot, ItemStack, ItemLockMode, EntityDamageCause } from "@minecraft/server";
import { ARMAS } from "./armas.js";
import { NS, soma, sub, mul, tam, dist, norm, limita, sorteia, espalha, part, som, somPara, tremor, barra, gesto, miravel, vivo, vida, perto, centro, ferir, empurra, explode } from "./util.js";

/** estado por jogador: { idx, ent, saindo, alvo, ponto, contador, fila, segura, prox, trocaEm } */
export const ativos = new Map();
export const minhas = new Set();            // ids das entidades vivas do addon (o resto é sobra de sessão antiga)
export const ALCANCE = 64;
const GATILHO = `${NS}:gatilho`;

// ---------- mira ----------
/** Quem o jogador está mirando: raio da visão e, se passar raspando, ajuda de ~6°. */
export function procuraAlvo(p, amplo) {
  const cab = p.getHeadLocation(), dir = p.getViewDirection();
  try {
    for (const h of p.getEntitiesFromViewDirection({ maxDistance: ALCANCE, excludeFamilies: [NS, "inanimate"] })) if (miravel(h.entity, p)) return h.entity;
  } catch { /* sem visão */ }
  if (!amplo) return undefined;
  let melhor, nota = 0.9945;
  for (const e of perto(p.dimension, p.location, ALCANCE, p)) {
    if (!miravel(e, p)) continue;
    const v = sub(centro(e), cab), d = tam(v), c = (v.x * dir.x + v.y * dir.y + v.z * dir.z) / (d || 1);
    if (c > nota) { nota = c; melhor = e; }
  }
  return melhor;
}
/** Atualiza s.alvo e s.ponto. O alvo fica travado até você mirar outro, ele morrer ou se afastar. */
export function atualizaMira(p, s) {
  const novo = procuraAlvo(p, system.currentTick % 5 === 0);
  if (novo && novo.id !== s.alvo?.id) { s.alvo = novo; somPara(p, "trava", 0.5, 1.2); }
  else if (s.alvo && (!miravel(s.alvo, p) || s.alvo.dimension.id !== p.dimension.id || dist(s.alvo.location, p.location) > ALCANCE + 16)) s.alvo = undefined;
  if (s.alvo) s.ponto = centro(s.alvo);
  else {
    const cab = p.getHeadLocation(), dir = p.getViewDirection();
    let d = 24;
    try { const b = p.getBlockFromViewDirection({ maxDistance: 48 }); if (b) d = Math.max(4, dist(cab, soma(b.block.location, b.faceLocation))); } catch { /* céu */ }
    s.ponto = soma(cab, mul(dir, d));
  }
}
export function mostraMira(p, s, cor) {
  if (!s.alvo || system.currentTick % 3) return;
  try {
    const h = s.alvo.getHeadLocation(), t = system.currentTick * 0.16;
    for (let k = 0; k < 3; k++) part(p.dimension, "mira", { x: h.x + Math.cos(t + k * 2.094) * 0.55, y: h.y + 0.75, z: h.z + Math.sin(t + k * 2.094) * 0.55 }, cor, 0.13);
  } catch { /* morreu agora */ }
}
export function nomeAlvo(e) {
  try { return e.nameTag ? { text: e.nameTag } : { translate: e.localizationKey }; } catch { return { text: "alvo" }; }
}
/** Escreve a mira nas propriedades que o cliente usa pra girar os canos. */
export function poeMira(ent, s, origem) {
  const v = sub(s.ponto, origem), L = (n) => limita(n, -95, 95);
  ent.setProperty(`${NS}:mx`, L(v.x)); ent.setProperty(`${NS}:my`, L(v.y)); ent.setProperty(`${NS}:mz`, L(v.z));
  ent.setProperty(`${NS}:alvo`, !!s.alvo);
}

// ---------- gatilho ----------
export function temGatilho(p) {
  try { return p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId === GATILHO; } catch { return false; }
}
export function daGatilho(p) {
  const c = p.getComponent("minecraft:inventory")?.container;
  if (!c) return;
  for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === GATILHO) return;
  const ordem = [p.selectedSlotIndex, 0, 1, 2, 3, 4, 5, 6, 7, 8], v = ordem.find((i) => !c.getItem(i));
  if (v === undefined) { barra(p, "§eHotbar cheia: atire com o botão de ataque"); return; }
  const g = new ItemStack(GATILHO, 1);
  g.lockMode = ItemLockMode.inventory;
  c.setItem(v, g);
  p.selectedSlotIndex = v;
}
export function tiraGatilho(p) {
  try {
    const c = p.getComponent("minecraft:inventory")?.container;
    for (let i = 0; c && i < c.size; i++) if (c.getItem(i)?.typeId === GATILHO) c.setItem(i, undefined);
    const e = p.getComponent("minecraft:equippable");
    if (e?.getEquipment(EquipmentSlot.Offhand)?.typeId === GATILHO) e.setEquipment(EquipmentSlot.Offhand, undefined);
  } catch { /* saiu */ }
}

// ---------- invocar / trocar / dispensar ----------
function cria(p, s) {
  s.ent = p.dimension.spawnEntity(`${NS}:formacao`, p.location);
  minhas.add(s.ent.id);
  aplicaArma(s);
}
function aplicaArma(s) {
  const a = ARMAS[s.idx];
  s.ent.setProperty(`${NS}:arma`, s.idx);
  s.ent.setProperty(`${NS}:ritmo`, Math.min(20, a.cad));
  s.ent.setProperty(`${NS}:vel`, a.vel);
  s.ent.setProperty(`${NS}:feixe`, a.proj === "laser");
}
/** Ativação: igual para as 50 armas — só mudam o modelo e a cor. */
export function invoca(p, idx) {
  const a = ARMAS[idx];
  let s = ativos.get(p.id);
  if (s && !s.ent?.isValid) { ativos.delete(p.id); s = undefined; }
  if (s) { s.idx = idx; aplicaArma(s); }
  else { s = { idx, contador: 0, fila: 0, segura: false, prox: 0, alvo: undefined, ponto: p.getHeadLocation() }; ativos.set(p.id, s); cria(p, s); }
  s.fila = 0; s.prox = system.currentTick + 14;
  const l = p.location, d = p.dimension;
  gesto(p, "comando"); som(d, "invoca", l, 1);
  part(d, "onda", soma(l, { x: 0, y: 0.1, z: 0 }), a.cor, 3.2); part(d, "aura", soma(l, { x: 0, y: 0.6, z: 0 }), a.cor, 1); part(d, "runas", soma(l, { x: 0, y: 1.2, z: 0 }), a.cor, 2.6);
  p.onScreenDisplay.setTitle(`§l${a.nome}`, { subtitle: `§7${a.desc}`, fadeInDuration: 3, stayDuration: 26, fadeOutDuration: 8 });
  daGatilho(p);
}
export function dispensa(p, rapido) {
  const s = ativos.get(p.id);
  if (!s) return false;
  ativos.delete(p.id);
  if (p.isValid) { tiraGatilho(p); if (!rapido) som(p.dimension, "dispensa", p.location, 1); }
  apaga(s.ent, rapido ? 0 : 14);
  return true;
}
/** Some com animação e remove depois. */
export function apaga(ent, ticks) {
  if (!ent?.isValid) return;
  const some = () => { minhas.delete(ent.id); if (ent.isValid) ent.remove(); };
  if (!ticks) { some(); return; }
  ent.setProperty(`${NS}:saindo`, true);
  system.runTimeout(some, ticks);
}

// ---------- tiro ----------
export function aperta(p) { const s = ativos.get(p.id); if (s) s.fila = Math.max(s.fila, ARMAS[s.idx].rajada); }
export function seguraGatilho(p, sim) { const s = ativos.get(p.id); if (s) s.segura = sim; }

function atira(p, s) {
  const a = ARMAS[s.idx], d = p.dimension, l = p.location;
  s.contador = (s.contador % 999999) + 1;
  s.ent.setProperty(`${NS}:disparo`, s.contador);
  som(d, `arma_${String(s.idx).padStart(2, "0")}`, l, 1, sorteia(0.95, 1.06));
  if (a.cad >= 7) tremor(d, l, 6, limita(a.dano / 160, 0.08, 0.5), 0.18);
  if (system.currentTick >= (s.gesto ?? 0)) { gesto(p, "comando"); s.gesto = system.currentTick + 11; }
  const alvo = s.alvo, ponto = { ...s.ponto }, idx = s.idx;
  const voo = a.proj === "laser" ? 1 : limita(Math.round(dist(l, ponto) / a.vel * 20), 1, 80);
  system.runTimeout(() => {
    if (!p.isValid || p.dimension.id !== d.id) return;
    impacto(p, d, ARMAS[idx], vivo(alvo) && alvo.dimension.id === d.id ? centro(alvo) : ponto, vivo(alvo) ? alvo : undefined);
  }, voo);
}

const CENA = {
  bala: (d, p, a) => { part(d, "faiscas", p, a.cor, 0.7); part(d, "estrela", p, a.cor, 0.7); if (a.dano >= 20) part(d, "fumaca", p, a.cor, 0.7); },
  laser: (d, p, a) => { part(d, "clarao", p, a.cor, 1); part(d, "faiscas", p, a.cor, 0.8); part(d, "anel", p, a.cor, 0.9); },
  energia: (d, p, a) => { part(d, "energia", p, a.cor, 1.3); part(d, "anel", p, a.cor, 1.5); part(d, "faiscas", p, a.cor, 0.8); },
  plasma: (d, p, a, r) => { part(d, "clarao", p, a.cor, r); part(d, "bolhas", p, a.cor, r * 0.6); part(d, "anel", p, a.cor, r); part(d, "energia", p, a.cor, r * 0.7); },
  explosao: (d, p, a, r) => explode(d, p, r, a.cor),
  solar: (d, p, a, r) => { part(d, "coluna", p, a.cor, r * 0.6); explode(d, p, r, a.cor); part(d, "runas", p, a.cor, r); },
  eletrico: (d, p, a, r) => { part(d, "raio", p, a.cor, r); part(d, "clarao", p, a.cor, r * 0.7); part(d, "faiscas", p, a.cor, 1.1); },
  raio: (d, p, a, r) => { part(d, "coluna", p, a.cor, 1.6); part(d, "raio", p, a.cor, r); part(d, "clarao", p, [1, 1, 1], r * 1.2); part(d, "onda", p, a.cor, r); },
  gelo: (d, p, a, r) => { part(d, "cristais", p, a.cor, r * 0.6); part(d, "neve", p, a.cor, r * 0.8); part(d, "anel", p, a.cor, r); },
  veneno: (d, p, a, r) => { part(d, "bolhas", p, a.cor, r * 0.8); part(d, "energia", p, a.cor, r * 0.6); part(d, "onda", p, a.cor, r); },
  vazio: (d, p, a, r) => { part(d, "buraco", p, a.cor, r); part(d, "implosao", p, a.cor, r); part(d, "energia", p, a.cor, r); part(d, "anel", p, a.cor, r * 1.2); },
  onda: (d, p, a, r) => { part(d, "onda", p, a.cor, r * 1.3); part(d, "anel", p, a.cor, r); part(d, "poeira", p, a.cor, r * 0.6); },
  fogo: (d, p, a, r) => { part(d, "fogo", p, a.cor, r * 0.6); part(d, "brasas", p, a.cor, 1); },
  estelar: (d, p, a, r) => { part(d, "clarao", p, a.cor, r); part(d, "cristais", p, a.cor, r * 0.5); part(d, "runas", p, a.cor, r); part(d, "estrela", p, [1, 1, 1], r); part(d, "onda", p, a.cor, r); },
};
function aplicaEfeito(e, a, p) {
  const [n, t] = a.efeito;
  try {
    if (n === "fire") e.setOnFire(t / 20, true);
    else if (n === "puxar" || n === "empurrar") {
      const c = n === "puxar" ? sub(p, e.location) : sub(e.location, p), v = norm({ x: c.x, y: 0, z: c.z });
      empurra(e, v, n === "puxar" ? limita(tam(c) * 0.35, 0.2, 2) : 2.2, n === "puxar" ? 0.25 : 0.7);
    } else e.addEffect(n, t, { amplifier: 1 });
  } catch { /* imune */ }
}
function impacto(p, d, a, pos, alvo) {
  (CENA[a.impacto] ?? CENA.bala)(d, espalha(pos, 0.15), a, Math.max(1.4, a.area));
  if (a.area >= 3) { tremor(d, pos, 22, a.area / 12, 0.35); if (a.impacto !== "explosao" && a.impacto !== "solar") som(d, "explosao", pos, 0.7, 1.35); }
  const lista = a.area > 0 || !alvo ? perto(d, pos, Math.max(1.3, a.area), p) : [];
  if (alvo && !lista.some((e) => e.id === alvo.id)) lista.push(alvo);
  for (const e of lista) if (ferir(e, a.dano, p, EntityDamageCause.entityExplosion) > 0 && a.efeito && vivo(e)) aplicaEfeito(e, a, pos);
}

// ---------- laço ----------
export function tiqueFormacao(p, voando) {
  const s = ativos.get(p.id);
  if (!s) return;
  const agora = system.currentTick, l = p.location;
  if (!s.ent?.isValid || s.ent.dimension.id !== p.dimension.id || dist(s.ent.location, l) > 60) { apaga(s.ent, 0); cria(p, s); s.contador = 0; }
  const v = p.getVelocity(), o = { x: l.x + v.x * 2, y: l.y + (voando ? v.y * 2 : 0), z: l.z + v.z * 2 };
  s.ent.teleport(o);
  atualizaMira(p, s); poeMira(s.ent, s, o);
  const a = ARMAS[s.idx];
  mostraMira(p, s, a.cor);
  if (agora % 12 === 0) part(p.dimension, "aura", soma(l, { x: 0, y: 1.1, z: 0 }), a.cor, 1);
  if (agora % 5 === 0) {
    const h = s.alvo && vida(s.alvo);
    barra(p, { rawtext: h ? [{ text: `§l§f${a.nome} §r§8» §c` }, nomeAlvo(s.alvo), { text: ` §7${Math.ceil(h.currentValue)}/${Math.round(h.effectiveMax)}` }] : [{ text: `§l§f${a.nome} §r§8» §7mire em alguém` }] });
  }
  if (s.segura && !temGatilho(p)) s.segura = false;
  if ((s.segura || s.fila > 0) && agora >= s.prox) { s.prox = agora + a.cad; if (s.fila > 0) s.fila--; atira(p, s); }
}
