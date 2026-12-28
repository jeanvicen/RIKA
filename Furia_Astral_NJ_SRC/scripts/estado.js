// Estado do jogador: raca (permanente), forma, energia, traje.
import { world, system, ItemStack, ItemLockMode, EquipmentSlot } from "@minecraft/server";
import { D } from "./dados.js";
import { NS, forma, tenta, vivo } from "./base.js";

const mapa = new Map();
export const RACA = { kharun: "Kharun", vazio: "Soberano do Vazio", celeste: "Zelador Celeste" };
const natural = (r) => (r === "vazio" ? "vazio" : r === "celeste" ? "celeste1" : "base");
export function est(p) {
  let s = mapa.get(p.id);
  if (!s) {
    const g = (k, d) => tenta(() => p.getDynamicProperty(NS + k), undefined) ?? d;
    s = { id: p.id, raca: g("raca"), cor: g("cor", 0), tom: g("tom", 1), inteiro: g("inteiro", false), cine: g("cine", 0), hud: g("hud", true), vestido: g("vestido", false), sel: g("sel", ""), forma: "base", ki: 100, recarga: {}, voo: false, hist: [], ocupado: 0, selo: 0, imune: 0 };
    s.forma = natural(s.raca); mapa.set(p.id, s);
  }
  return s;
}
export const esquece = (id) => mapa.delete(id);
export const guarda = (p, k, v) => { est(p)[k] = v; tenta(() => p.setDynamicProperty(NS + k, v)); };
export const formaNatural = (s) => natural(s.raca);
export const transformado = (s) => s.forma !== natural(s.raca);
export const kiMax = (s) => (s.raca === "kharun" ? 100 + 9 * forma(s.forma).cor : 260);
export const formasDe = (s) => (s.raca === "kharun" ? D.formas.slice(1, 25) : s.raca === "celeste" ? D.formas.slice(26, 29) : []);
export function poderesDe(s) {
  if (s.raca === "vazio") return D.vazio;
  if (s.raca === "celeste") { const n = Number(s.forma.slice(-1)) || 1; return D.celeste.filter((g) => g.pat <= n); }
  return [...forma(s.forma).golpes, ...D.universais];
}
export function golpeSel(s) { const l = poderesDe(s); return l.find((g) => g.id === s.sel) ?? l[0]; }

const SLOTS = [[EquipmentSlot.Feet, "bota"], [EquipmentSlot.Legs, "perna"], [EquipmentSlot.Chest, "peito"], [EquipmentSlot.Head, "cab"]];
function idPeca(s, k) {
  if (k === "cab") return `${NS}cab_${s.forma}`;
  return `${NS}${k}_${s.raca}_${D.cores[s.cor]?.[0] ?? "carmim"}${k === "peito" && s.inteiro ? "_" + D.tons[s.tom] : ""}`;
}
export const nossa = (id) => /^nja:(cab_|peito_|perna_|bota_)/.test(id ?? "");
export function devolve(p, item) {
  const c = p.getComponent("minecraft:inventory")?.container;
  const sobra = c ? c.addItem(item) : item;
  if (sobra) tenta(() => p.dimension.spawnItem(sobra, p.location));
}
/** veste so os espacos que mudaram; armadura comum volta para a mochila */
export function vestePecas(p, quais = ["bota", "perna", "peito", "cab"]) {
  const s = est(p), eq = p.getComponent("minecraft:equippable");
  if (!eq || !s.raca) return;
  for (const [slot, k] of SLOTS) {
    if (!quais.includes(k)) continue;
    const id = idPeca(s, k), at = tenta(() => eq.getEquipment(slot));
    if (at?.typeId === id) continue;
    const it = new ItemStack(id, 1); it.lockMode = ItemLockMode.slot; it.keepOnDeath = true;
    eq.setEquipment(slot, it);
    if (at && !nossa(at.typeId)) devolve(p, at);
  }
}
export function tiraPecas(p) {
  const eq = p.getComponent("minecraft:equippable");
  for (const [slot] of SLOTS) if (nossa(tenta(() => eq.getEquipment(slot))?.typeId)) eq.setEquipment(slot, undefined);
}
export function temItem(p, id) {
  const c = p.getComponent("minecraft:inventory")?.container; if (!c) return -1;
  for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === id) return i;
  return -1;
}
export function daItem(p, id, preso) {
  if (temItem(p, id) >= 0) return;
  const it = new ItemStack(id, 1); if (preso) { it.lockMode = ItemLockMode.inventory; it.keepOnDeath = true; }
  devolve(p, it);
}
export function tiraItem(p, id) { const c = p.getComponent("minecraft:inventory")?.container; let i; while (c && (i = temItem(p, id)) >= 0) c.setItem(i, undefined); }
export const naMao = (p) => tenta(() => p.getComponent("minecraft:equippable").getEquipment(EquipmentSlot.Mainhand)?.typeId, undefined);

/** bonus passivos: reaplicados a cada 2 s, somem sozinhos se o traje sair */
export function bonus(p) {
  const s = est(p); if (!s.raca || !s.vestido) return;
  const f = forma(s.forma), n = s.raca === "kharun" ? f.cor : s.raca === "vazio" ? 22 : 14 + 4 * (Number(s.forma.slice(-1)) - 1);
  const ef = (id, amp, t = 90) => tenta(() => p.addEffect(id, t, { amplifier: amp, showParticles: false }));
  if (n > 0) {
    ef("strength", Math.min(12, Math.floor(n / 2))); ef("speed", Math.min(4, Math.floor(n / 5)) + (f.passiva === "rapidez" ? 2 : 0)); ef("jump_boost", Math.min(3, 1 + Math.floor(n / 9)));
    ef("resistance", Math.min(3, Math.floor(n / 7) + (["casco", "tita"].includes(f.passiva) ? 1 : 0)));
    const hb = p.getEffect("health_boost"), amp = Math.min(14, Math.floor(n / 2)); if (!hb || hb.amplifier !== amp || hb.duration < 200) { const v = tenta(() => p.getComponent("minecraft:health").currentValue, 20); tenta(() => p.removeEffect("health_boost")); ef("health_boost", amp, 12000); if (v > 0) tenta(() => { const h = p.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, v)); }); }
  } else tenta(() => p.removeEffect("health_boost"));
  ef("night_vision", 0, 400);
  if (["regenera", "absoluta", "soberana"].includes(f.passiva) || s.raca === "celeste") ef("regeneration", 1);
  if (["aquatica"].includes(f.passiva)) { ef("water_breathing", 0); ef("conduit_power", 0); }
  if (["chama", "furia", "tita", "absoluta"].includes(f.passiva) || s.raca !== "kharun") ef("fire_resistance", 0);
  if (f.passiva === "furia" && vivo(p)) { const h = p.getComponent("minecraft:health"); if (h && h.currentValue < h.effectiveMax * .4) ef("strength", 14); }
  if (f.passiva === "sombra" && world.getTimeOfDay() > 12500) { ef("strength", Math.min(12, Math.floor(n / 2)) + 5); ef("regeneration", 1); }
  if (s.inteiro) ef("invisibility", 0, 400);
}
export function limpaBonus(p) { for (const e of ["strength", "speed", "jump_boost", "resistance", "health_boost", "night_vision", "regeneration", "water_breathing", "conduit_power", "fire_resistance", "invisibility"]) tenta(() => p.removeEffect(e)); }
export const agora = () => system.currentTick;
export const todos = () => world.getAllPlayers().filter(vivo);
