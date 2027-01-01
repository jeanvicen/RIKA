// Transformações: roupa no lugar do peitoral (o seu é guardado e volta), força, resistência e voo.
import { world, ItemStack, EquipmentSlot } from "@minecraft/server";
import { NS, J, roda, tenta, agora, cada, jogadores, ef, aviso, conta, livre } from "./base.js";
import { ativa, semPoder } from "./dano.js";
import { pousa } from "./voo.js";
import { part, som, gesto } from "./fx.js";
const V = (k, corre, cor, p) => ({ k, corre, cor, part: p });
/** dano = multiplicador; def = corte de dano; ef = efeitos [id, nível]; dura em s (0 = até você desligar) */
export const FORMAS = {
  gear2: { nome: "Gear 2", dano: 1.25, dura: 60, ef: [["speed", 2], ["haste", 1]], part: ["fumaca", "nuvem"] },
  gear4: { nome: "Gear 4", item: "gomu_gear4", dano: 1.55, def: 0.35, dura: 40, ef: [["jump_boost", 4], ["speed", 1]], part: ["fumaca", "nuvem"] },
  gear5: { nome: "Gear 5", item: "gomu_gear5", dano: 1.6, def: 0.4, ef: [["jump_boost", 5], ["speed", 2], ["regeneration", 1]], part: ["fumaca", "nuvem"] },
  mera_corpo: { nome: "Corpo de Fogo", dano: 1.25, def: 0.15, ef: [["speed", 1]], voa: V(0.5, 0.95, "fogo", "chama"), part: ["chama", "fogo"] }, mera_desperto: { nome: "Mar de Chamas", dano: 1.45, def: 0.3, ef: [["speed", 1]], voa: V(0.6, 1.1, "fogo", "chama"), part: ["chama", "fogo"] },
  hie_corpo: { nome: "Corpo de Gelo", dano: 1.2, def: 0.35, ef: [], part: ["floco", "gelo"] }, hie_desperto: { nome: "Era Glacial", dano: 1.45, def: 0.4, ef: [["speed", 0]], part: ["floco", "gelo"] },
  goro_corpo: { nome: "Amaru", dano: 1.35, def: 0.2, ef: [["speed", 1]], voa: V(0.55, 1.05, "raio", "raiozinho"), part: ["raiozinho", "raio"] }, goro_desperto: { nome: "Deus do Trovão", dano: 1.5, def: 0.3, ef: [["speed", 2]], voa: V(0.65, 1.2, "raio", "raiozinho"), part: ["raiozinho", "raio"] },
  pika_corpo: { nome: "Corpo de Luz", dano: 1.25, def: 0.15, ef: [["speed", 3]], voa: V(0.65, 1.3, "luz", "faisca"), part: ["faisca", "luz"] }, pika_desperto: { nome: "Espelhos de Luz", dano: 1.45, def: 0.25, ef: [["speed", 3]], voa: V(0.7, 1.4, "luz", "faisca"), part: ["faisca", "luz"] },
  yami_corpo: { nome: "Corpo de Treva", dano: 1.35, def: 0.2, ef: [], part: ["fumaca", "treva"] }, yami_desperto: { nome: "Noite Sem Fim", dano: 1.55, def: 0.3, ef: [], part: ["fumaca", "treva"] },
  gura_corpo: { nome: "Punhos de Tremor", dano: 1.3, def: 0.15, ef: [["strength", 0]], part: ["faisca", "tremor"] }, gura_desperto: { nome: "Mundo Rachado", dano: 1.5, def: 0.35, ef: [["strength", 1]], part: ["faisca", "tremor"] },
  ope_corpo: { nome: "Sala de Bolso", dano: 1.2, def: 0.15, ef: [["speed", 1]], part: ["faisca", "sala"] }, ope_desperto: { nome: "K-ROOM", dano: 1.55, def: 0.25, ef: [["speed", 1]], part: ["faisca", "sala"] },
  magu_corpo: { nome: "Corpo de Magma", dano: 1.35, def: 0.25, ef: [], part: ["chama", "magma"] }, magu_desperto: { nome: "Terra em Erupção", dano: 1.55, def: 0.35, ef: [], part: ["chama", "magma"] },
  suna_corpo: { nome: "Corpo de Areia", dano: 1.2, def: 0.15, ef: [], voa: V(0.5, 0.95, "areia", "fumaca"), part: ["fumaca", "areia"] }, suna_desperto: { nome: "Deserto Vivo", dano: 1.45, def: 0.3, ef: [], voa: V(0.55, 1.05, "areia", "fumaca"), part: ["fumaca", "areia"] },
  hana_demonio: { nome: "Demonio Fleur", dano: 1.6, def: 0.35, ef: [["strength", 1]], voa: V(0.45, 0.85, "petala", "petala"), part: ["petala", "petala"] },
  uo_hibrida: { nome: "Homem-Dragão", dano: 1.35, def: 0.35, ef: [["strength", 1], ["regeneration", 0]], part: ["chama", "dragao"] }, uo_completa: { nome: "Dragão Azul", dano: 1.55, def: 0.45, some: true, ef: [["regeneration", 0]], voa: V(0.55, 1.05, "dragao", "chama"), part: ["chama", "dragao"] }, uo_daiko: { nome: "Kaen Daiko", dano: 1.75, def: 0.5, some: true, ef: [["regeneration", 1]], voa: V(0.6, 1.15, "fogo", "chama"), part: ["chama", "fogo"] },
};
const SL = EquipmentSlot.Chest, eq = (p) => p.getComponent("minecraft:equippable"), inv = (p) => p.getComponent("minecraft:inventory").container, GUARDA = NS + "guardado";
const ehForma = (i) => i?.typeId.startsWith(NS + "f_");
export const cabe = (p) => { const i = eq(p).getEquipment(SL); return !i || ehForma(i) || inv(p).emptySlotsCount > 0; };
/** veste a transformação. Devolve false (com aviso) se não couber guardar o peitoral. */
export function veste(p, id, desp = false) {
  const j = J(p), f = FORMAS[id]; if (!f) throw new Error("forma " + id); if (j.forma) despe(p, true);
  if (f.item ?? id !== "gear2") {
    const peito = eq(p).getEquipment(SL), nome = f.item ?? id;
    if (peito && !ehForma(peito)) { if (inv(p).emptySlotsCount < 1) { aviso(p, "§cAbra um espaço no inventário para guardar o peitoral"); return false; } peito.setDynamicProperty(GUARDA, true); inv(p).addItem(peito); eq(p).setEquipment(SL, undefined); }
    const i = new ItemStack(NS + "f_" + nome, 1); i.lockMode = "slot"; i.keepOnDeath = false; eq(p).setEquipment(SL, i);
  }
  j.forma = { ...f, id, ate: desp ? Infinity : f.dura ? agora() + f.dura * 20 : Infinity, desde: agora() }; aplica(p, j); return true;
}
export function despe(p, calado = false) {
  const j = J(p), f = j.forma; if (!f) return; j.forma = null; if (j.voo && f.voa) pousa(p); tenta(() => { for (const [e] of f.ef) p.removeEffect(e); if (f.some) p.removeEffect("invisibility"); });
  limpa(p); if (!calado) { part(p.dimension, "fumaca", p.location, "nuvem", 10, 0.7); som(p.dimension, "abre", p.location, 0.5, 0.7); aviso(p, `§7${f.nome} acabou`); }
}
/** tira roupa de forma esquecida e devolve o peitoral guardado */
function limpa(p) {
  const e = eq(p), c = inv(p); if (ehForma(e.getEquipment(SL))) e.setEquipment(SL, undefined);
  for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (!it) continue; if (ehForma(it)) c.setItem(i, undefined); else if (tenta(() => it.getDynamicProperty(GUARDA)) && !e.getEquipment(SL)) { it.setDynamicProperty(GUARDA, undefined); e.setEquipment(SL, it); c.setItem(i, undefined); } }
}
const aplica = (p, j) => { for (const [e, n] of j.forma.ef) ef(p, e, 50, n); if (j.forma.some) ef(p, "invisibility", 50); };
cada(20, "formas", (t) => { for (const p of jogadores()) { const j = J(p), f = j.forma; if (!f) { if (t % 100 < 20) { if (ehForma(eq(p).getEquipment(SL))) limpa(p); } continue; } if (!ativa(p)) { const m = semPoder(p); despe(p); if (m) aviso(p, `§cSem poder: ${m}`); continue; } if (t > f.ate) { despe(p); continue; } if (f.item ?? f.id !== "gear2") if (!ehForma(eq(p).getEquipment(SL))) { despe(p); continue; } aplica(p, j); if (f.part) part(p.dimension, f.part[0], { x: p.location.x, y: p.location.y + 1, z: p.location.z }, f.part[1], 3, 0.6); } });
world.afterEvents.playerSpawn.subscribe(({ player: p }) => roda("limpar forma", () => { const j = J(p); j.forma = null; j.desp = null; j.voo = null; j.def = null; limpa(p); }));
// roupa de forma jogada no chão ou largada na morte
world.afterEvents.entitySpawn.subscribe(({ entity: e }) => { if (e?.isValid && e.typeId === "minecraft:item") tenta(() => { const i = e.getComponent("minecraft:item").itemStack; if (ehForma(i) || i.typeId === NS + "haki_bracos") e.remove(); }); });
