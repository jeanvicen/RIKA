// Quem manda no Arsenal: só quem está com a katana, com ela invocada e o cristal ligado.
// O cristal vem junto com a katana e some quando ela vai embora. Tocar no cristal:
//   primeira vez = vira o dono e libera os poderes | ligado = a katana flutuante some e os poderes fecham | escondido = tudo volta
import { system, EquipmentSlot, ItemStack, ItemLockMode } from "@minecraft/server";
import { NS, soma, part, som, barra, vivo } from "./util.js";
import { dispensa } from "./formacao.js";
import { ESTADO, comDireito, presente, desce, guarda } from "./katana.js";
import { sessaoDe, noDominio, fecha } from "./dominio.js";

export const CRISTAL = `${NS}:cristal`;
const COR = [0.72, 0.4, 1], ultimo = new Map();
const estado = (p) => p.getDynamicProperty(ESTADO);

export function dono(p) { return estado(p) === "ligado" && comDireito(p) && presente(p); }
/** Só fala com quem está com a katana; para os outros o mod fica mudo. */
export function dica(p) {
  if (!comDireito(p)) return;
  barra(p, estado(p) === "oculto" ? "§dUse o Cristal de Controle pra chamar a katana" : "§dUse o Cristal de Controle pra liberar os poderes");
}

/** Deixa exatamente `n` cristais (0 ou 1) com o jogador. */
function acerta(p, n) {
  const c = p.getComponent("minecraft:inventory")?.container, eq = p.getComponent("minecraft:equippable");
  if (!c || !eq) return;
  let tem = 0;
  for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === CRISTAL && ++tem > n) c.setItem(i, undefined);
  if (eq.getEquipment(EquipmentSlot.Offhand)?.typeId === CRISTAL) eq.setEquipment(EquipmentSlot.Offhand, undefined);
  if (tem >= n) return;
  for (let i = 0; i < c.size; i++) {
    if (c.getItem(i)) continue;
    const x = new ItemStack(CRISTAL, 1);
    x.lockMode = ItemLockMode.inventory;              // não dá pra jogar fora nem passar pra outra pessoa
    c.setItem(i, x);
    return;
  }
  barra(p, "§eLibere um espaço no inventário pra receber o Cristal de Controle");
}

/** Roda algumas vezes por segundo: entrega o cristal a quem pegou a katana e corta tudo de quem ficou sem. */
export function fiscalizaDono(p, completo) {
  if (!vivo(p)) return;
  if (comDireito(p)) {
    const novo = estado(p) === undefined;
    if (novo) p.setDynamicProperty(ESTADO, "novo");
    if (novo || completo) acerta(p, 1);
    if (novo && !p.getDynamicProperty("njarsenal:guia2")) {
      p.setDynamicProperty("njarsenal:guia2", true);
      p.sendMessage("§6§lArsenal Infinito NJ§r\n§7• §fUse o Cristal de Controle§7: vira o dono e libera os poderes. Use de novo pra esconder ou chamar a katana\n§7• §fUse a katana ou agache 3x§7: menu circular (50 armas, mísseis, domínio, roupas)\n§7• §fAgache 2x§7: deitar na katana e voar\n§7• §fGatilho ou botão de ataque§7: disparar");
    }
    return;
  }
  if (sessaoDe(p)?.fase === "aberto") fecha(p);
  if (estado(p) !== undefined) { p.setDynamicProperty(ESTADO, undefined); dispensa(p); acerta(p, 0); } else if (completo) acerta(p, 0);
}

/** Tocou no cristal. Segurar o botão repete o evento, então só vale depois de soltar. */
export function usaCristal(p) {
  const agora = system.currentTick, antes = ultimo.get(p.id) ?? -99;
  ultimo.set(p.id, agora);
  if (agora - antes < 10 || !comDireito(p)) return;
  if (sessaoDe(p) || noDominio(p)) { barra(p, "§eEncerre o domínio primeiro"); return; }
  const l = soma(p.location, { x: 0, y: 1, z: 0 });
  if (estado(p) === "ligado") {
    p.setDynamicProperty(ESTADO, "oculto");
    dispensa(p); desce(p); guarda(p);
    barra(p, "§7Katana escondida e poderes fechados");
    return;
  }
  p.setDynamicProperty(ESTADO, "ligado");
  som(p.dimension, "veste", l, 1); part(p.dimension, "runas", l, COR, 1.6); part(p.dimension, "anel", l, COR, 2);
  barra(p, "§d§lVocê é o dono do Arsenal§r§d · Use a katana ou agache 3x");
}
export const esqueceDono = (id) => ultimo.delete(id);
