// Travesseiro Voador: flutua do lado, 2 agachadas pra deitar e sair voando.
import { system, EquipmentSlot, GameMode } from "@minecraft/server";
import { cfg } from "./config.js";
import { NS, soma, mul, norm, sorteia, espalha, part, som, barra, criativo } from "./util.js";
import { minhas } from "./formacao.js";

export const ITEM = `${NS}:travesseiro_voador`;
const POSSE = "njarsenal:travesseiros";       // quantos ele tinha quando estava no Criativo
const est = new Map();                          // id → { ent, fase: "lado" | "subindo" | "voando", anim, desde }

export const voando = (p) => est.get(p.id)?.fase === "voando";
export const noAr = (p) => { const f = est.get(p.id)?.fase; return f === "voando" || f === "subindo"; };

function equipado(p) {
  try { return p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Offhand)?.typeId === ITEM; } catch { return false; }
}
function liberado(p) { return criativo(p) || cfg.travesseiroSobrevivencia === 0; }
function lado(p) {
  const y = p.getRotation().y * Math.PI / 180, l = p.location, v = p.getVelocity();
  return { x: l.x - Math.cos(y) * 1.25 + Math.sin(y) * 0.35 + v.x * 2, y: l.y + 0.75 + v.y, z: l.z - Math.sin(y) * 1.25 - Math.cos(y) * 0.35 + v.z * 2 };
}
function remove(s) { if (s?.ent) { minhas.delete(s.ent.id); if (s.ent.isValid) s.ent.remove(); } }
export function guarda(p, id = p.id) {
  const s = est.get(id);
  if (!s) return;
  est.delete(id);
  if (s.ent?.isValid) { part(s.ent.dimension, "magia", s.ent.location, [0.7, 0.85, 1], 1); som(s.ent.dimension, "travesseiro_some", s.ent.location, 0.7); }
  remove(s);
}
function surge(p) {
  const pos = lado(p), ent = p.dimension.spawnEntity(`${NS}:travesseiro`, pos);
  minhas.add(ent.id);
  est.set(p.id, { ent, fase: "lado", anim: "", desde: system.currentTick });
  part(p.dimension, "anel", pos, [0.6, 0.85, 1], 1.4); part(p.dimension, "magia", pos, [1, 0.9, 0.6], 1); part(p.dimension, "lua", soma(pos, { x: 0, y: 0.6, z: 0 }));
  part(p.dimension, "pluma", pos); som(p.dimension, "travesseiro_surge", pos, 0.8);
  if (!p.getDynamicProperty("njarsenal:viuTrav")) { p.setDynamicProperty("njarsenal:viuTrav", true); barra(p, "§b☁ Agache 2x para deitar e voar"); }
}

/** 2 agachadas. */
export async function decola(p) {
  const s = est.get(p.id);
  if (!s || s.fase !== "lado" || !s.ent.isValid) {
    if (equipado(p) && !liberado(p)) barra(p, "§cO Travesseiro Voador só funciona no modo Criativo");
    return;
  }
  if (p.getComponent("minecraft:riding")) { barra(p, "§eDesça da montaria primeiro"); return; }
  s.fase = "subindo";
  const l = p.location, d = p.dimension;
  s.ent.teleport({ x: l.x, y: l.y + 0.15, z: l.z }, { rotation: { x: 0, y: p.getRotation().y } });
  s.ent.setProperty(`${NS}:ativo`, true); s.ent.triggerEvent(`${NS}:montar`);
  som(d, "travesseiro_decola", l, 1); part(d, "onda", soma(l, { x: 0, y: 0.1, z: 0 }), [0.6, 0.85, 1], 2.6); part(d, "magia", soma(l, { x: 0, y: 0.8, z: 0 }), [1, 0.9, 0.6], 1); part(d, "pluma", soma(l, { x: 0, y: 0.6, z: 0 }));
  for (let i = 0; i < 12; i++) {
    await system.waitTicks(1);
    if (est.get(p.id) !== s || !s.ent.isValid || !p.isValid) return;
    try { if (s.ent.getComponent("minecraft:rideable")?.addRider(p)) break; } catch { /* o componente entra no próximo tick */ }
  }
  await system.waitTicks(1);
  if (!montado(p, s)) { if (est.get(p.id) === s) pousa(p, s, false); return; }
  s.fase = "voando"; s.anim = ""; s.desde = system.currentTick;
  if (s.ent.isValid) try { s.ent.applyImpulse({ x: 0, y: 0.35, z: 0 }); } catch { /* sem física */ }
}
function montado(p, s) { try { return p.isValid && p.getComponent("minecraft:riding")?.entityRidingOn?.id === s.ent.id; } catch { return false; } }
function pousa(p, s, queda) {
  s.fase = "lado"; s.anim = "";
  if (s.ent.isValid) {
    try { s.ent.getComponent("minecraft:rideable")?.ejectRiders(); } catch { /* já desceu */ }
    s.ent.setProperty(`${NS}:ativo`, false); s.ent.triggerEvent(`${NS}:soltar`);
    try { s.ent.clearVelocity(); } catch { /* ok */ }
  }
  if (queda && p.isValid) { p.addEffect("slow_falling", 200, { showParticles: false }); s.macio = true; }
}
/** Desce na hora (domínio, morte, troca de dimensão). */
export function desce(p) { const s = est.get(p.id); if (s && s.fase !== "lado") pousa(p, s, true); }

function anima(p, s) {
  const v = p.getVelocity(), ve = s.ent.getVelocity(), h = Math.max(Math.hypot(v.x, v.z), Math.hypot(ve.x, ve.z)), agora = system.currentTick;
  const qual = h > (s.anim === "voar" ? 0.07 : 0.13) ? "voar" : "deitar";
  if (agora - s.desde < 3 || (qual === s.anim && agora < s.reenvia)) return h;
  s.anim = qual; s.reenvia = agora + 40;                 // reenvia pra quem acabou de chegar perto também ver
  try { p.playAnimation(`animation.${NS}.${qual}`, { controller: `${NS}_deitar`, blendOutTime: 0.35, stopExpression: "!q.is_riding" }); } catch { /* saiu */ }
  return h;
}

/** Roda todo tick. Devolve true no tick em que o jogador desceu (agachou voando). */
export function tiqueTravesseiro(p) {
  const agora = system.currentTick;
  let s = est.get(p.id), desceu = false;
  if (agora % 5 === 0 || !s) {
    const quer = agora % 5 === 0 && equipado(p) && liberado(p) && p.getGameMode() !== GameMode.Spectator && (vidaOk(p));
    if (quer && !s) { surge(p); return false; }
    if (s && !quer && agora % 5 === 0) { if (s.fase === "voando") pousa(p, s, true); guarda(p); return false; }
  }
  if (!s) return false;
  if (!s.ent.isValid || s.ent.dimension.id !== p.dimension.id) { remove(s); est.delete(p.id); return s.fase === "voando"; }
  const pos = s.ent.location;
  if (s.fase === "voando") {
    if (!montado(p, s)) { pousa(p, s, true); desceu = true; }
    else {
      const h = anima(p, s) ?? 0, v = p.getVelocity();
      if (agora % 5 === 0) part(p.dimension, "nuvenzinha", pos);
      if (agora % 9 === 0) part(p.dimension, "magia", soma(pos, { x: 0, y: 0.5, z: 0 }), agora % 2 ? [1, 0.88, 0.55] : [0.65, 0.85, 1], 1);
      if (h > 0.12) {
        if (agora % 3 === 0) part(p.dimension, "vento", soma(pos, mul(norm(v), 2)), [0.8, 0.94, 1], 1, mul(norm(v), -1));
        if (agora >= (s.somVento ?? 0)) { som(p.dimension, "travesseiro_vento", pos, 0.5, sorteia(0.95, 1.08)); s.somVento = agora + 42; }
      } else if (agora >= (s.somMimo ?? 0)) { som(p.dimension, "travesseiro_mimo", pos, 0.45, sorteia(0.95, 1.05)); part(p.dimension, "lua", soma(pos, { x: 0, y: 1.2, z: 0 })); s.somMimo = agora + 170; }
      if (agora % 100 < 40 && agora - s.desde < 100) barra(p, "§b☁ Mova pra voar · Pulo sobe · Olhe pra baixo pra descer · Agache pra sair");
    }
  }
  if (s.fase === "lado") {
    s.ent.teleport(lado(p), { rotation: { x: 0, y: p.getRotation().y } });
    if (agora % 14 === 0) part(p.dimension, "magia", espalha(pos, 0.2), agora % 28 ? [1, 0.88, 0.55] : [0.65, 0.85, 1], 1);
    if (s.macio && (p.isOnGround || p.isInWater)) { s.macio = false; try { p.removeEffect("slow_falling"); } catch { /* ok */ } }
  }
  return desceu;
}
const vidaOk = (p) => (p.getComponent("minecraft:health")?.currentValue ?? 0) > 0;

// ---------- exclusivo do Criativo ----------
/** Roda a cada segundo: no Criativo anota quantos ele tem; fora dele some com o excedente. */
export function fiscaliza(p) {
  const c = p.getComponent("minecraft:inventory")?.container, eq = p.getComponent("minecraft:equippable");
  if (!c || !eq) return;
  const onde = [];
  if (eq.getEquipment(EquipmentSlot.Offhand)?.typeId === ITEM) onde.push(-1);
  for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === ITEM) onde.push(i);
  const posse = Number(p.getDynamicProperty(POSSE) ?? 0);
  if (criativo(p)) { if (posse !== onde.length) p.setDynamicProperty(POSSE, onde.length); return; }
  const pode = cfg.travesseiroSobrevivencia === 2 ? 0 : posse;
  if (onde.length <= pode) return;
  for (const i of onde.slice(pode)) { if (i < 0) eq.setEquipment(EquipmentSlot.Offhand, undefined); else c.setItem(i, undefined); }
  p.sendMessage("§b☁ O Travesseiro Voador é exclusivo do modo Criativo.");
}
export function barraColeta(ev) {
  try { if (ev.item?.getComponent("minecraft:item")?.itemStack.typeId === ITEM && !(ev.entity.typeId === "minecraft:player" && criativo(ev.entity))) ev.cancel = true; } catch { /* item sumiu */ }
}
