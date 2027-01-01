// Coroa, Orbe e Adaga: quem usa a coroa ganha o resto, e nada disso se perde.
import { world, system, ItemStack, ItemLockMode, EquipmentSlot } from "@minecraft/server";
import { N, tentar, jogadores, vivo, alto, part, som, somDe, treme, peca, gesto, aviso } from "./base.js";
import { dados, inicio, total, esquece } from "./arsenal.js";
import { coroa, coroado } from "./coroados.js";
import { recolhe } from "./sombras.js";
import { adagas, limpa } from "./poderes.js";
import { solta } from "./cena.js";
import { abre, tudo } from "./menu.js";
const COROA = N + "coroa", ORBE = N + "orbe", ADAGA = N + "adaga", bolsa = (p) => p.getComponent("minecraft:inventory")?.container;
function varre(p, f) { const c = bolsa(p); if (c) for (let i = 0; i < c.size; i++) { const s = c.getSlot(i); if (s.hasItem() && s.typeId.startsWith(N)) f(s, i, c); } }
function tem(p, id) { let n = 0; varre(p, (s) => { if (s.typeId === id) n++; }); return n; }
function da(p, id) { const c = bolsa(p); if (!c?.emptySlotsCount) return false; const i = new ItemStack(id, 1); i.keepOnDeath = true; i.lockMode = ItemLockMode.inventory; c.addItem(i); return true; }
const tira = (p, ...ids) => varre(p, (s) => { if (ids.includes(s.typeId)) s.setItem(undefined); });
export const temAdaga = (p) => tem(p, ADAGA) > 0;
export function adaga(p) { if (temAdaga(p)) { tira(p, ADAGA); somDe(p, "recolhe", 0.5, 1.4); } else if (da(p, ADAGA)) { somDe(p, "adaga"); part(p.dimension, "estilhaco", alto(p.location, 1), { n: 12, raio: 1 }); aviso(p, "§dUse a Adaga para arremessar três lâminas"); } else aviso(p, "§7Abra espaço no inventário"); }
function veste(p) {
  coroa(p, true); const novo = inicio(p); gesto(p, "ergue"); somDe(p, "levante", 0.8); treme(p, 0.3, 0.8); peca(p.dimension, "fx_circulo", p.location, { escala: 2.4, vida: 3 }); peca(p.dimension, "fx_pilar", p.location, { escala: 1.2, vida: 2.2 }); part(p.dimension, "nuvem", p.location, { n: 12, raio: 2 }); part(p.dimension, "runa", p.location, { n: 14, raio: 1.5 }); part(p.dimension, "anel", p.location, { raio: 5 });
  if (novo) { tentar(() => p.onScreenDisplay.setTitle("§5MONARCA DAS SOMBRAS", { fadeInDuration: 10, stayDuration: 50, fadeOutDuration: 20, subtitle: `§d${total(p)} sombras esperam a sua ordem` })); p.sendMessage("§5◆ §dUse o Orbe das Sombras para abrir os poderes. §7Agache e use para recolher tudo."); } else aviso(p, `§5◆ §d${total(p)} sombras aguardam`);
}
function despe(p) { coroa(p, false); recolhe(p); limpa(p); solta(p); tira(p, ORBE, ADAGA); aviso(p, "§7A corte volta ao Arsenal"); }
let giro = 0;
system.runInterval(() => {
  giro++; for (const p of jogadores()) tentar(() => {
    if (!vivo(p)) return; const q = p.getComponent("minecraft:equippable"), c = q?.getEquipment(EquipmentSlot.Head), sim = c?.typeId === COROA;
    if (sim && !c.keepOnDeath) { c.keepOnDeath = true; q.setEquipment(EquipmentSlot.Head, c); } if (sim && !coroado(p)) veste(p); else if (!sim && coroado(p)) despe(p);
    if (giro % 4) return; varre(p, (s) => { if (s.typeId === COROA && !s.keepOnDeath) s.keepOnDeath = true; }); const n = tem(p, ORBE);
    if (!sim) { if (n || temAdaga(p)) tira(p, ORBE, ADAGA); return; } if (!n && p.getComponent("minecraft:cursor_inventory")?.item?.typeId !== ORBE && !da(p, ORBE)) aviso(p, "§7Abra um espaço no inventário para o Orbe das Sombras"); if (n > 1) { let k = 0; varre(p, (s) => { if (s.typeId === ORBE && k++) s.setItem(undefined); }); }
    if (giro % 8 === 0) part(p.dimension, "rastro", alto(p.location, 2.1), { n: 2, raio: 0.5 });
  });
}, 5);
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => {
  if (i.typeId !== ORBE && i.typeId !== ADAGA) return; if (!coroado(p)) { aviso(p, "§7O Orbe só responde a quem usa a Coroa"); return; } if (i.typeId === ADAGA) { adagas(p); return; }
  if (p.isSneaking) { tudo(p); return; } somDe(p, "orbe"); part(p.dimension, "vortice", alto(p.location, 1.2), { raio: 1.4 }); abre(p);
});
world.afterEvents.entityDie.subscribe(({ deadEntity: p }) => { if (p.typeId !== "minecraft:player" || !coroado(p)) return; recolhe(p); limpa(p); solta(p); }, { entityTypes: ["minecraft:player"] });
world.afterEvents.playerLeave.subscribe(({ playerId: i }) => { coroa({ id: i }, false); esquece(i); });
