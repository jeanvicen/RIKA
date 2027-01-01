// Nível, XP e atributos do dono.
import { N, somDe, part, peca, tentar } from "./base.js";
import { dados, salva } from "./arsenal.js";
import { coroado } from "./coroados.js";
export const ATRIB = { for: ["Força", "+6% no seu dano"], vit: ["Vitalidade", "-3% no dano que você toma"], agi: ["Agilidade", "poderes voltam 3% mais rápido e a Arrancada vai mais longe"], int: ["Inteligência", "+5% no dano e no alcance dos poderes"], lid: ["Liderança", "+5% no dano das sombras"] };
export const precisa = (nv) => Math.round(40 * nv ** 1.35);
export function ganhaXp(p, n) {
  if (!coroado(p)) return; const d = dados(p); d.xp += n; let subiu = 0; while (d.xp >= precisa(d.nv) && d.nv < 100) { d.xp -= precisa(d.nv); d.nv++; d.pts += 2; subiu++; }
  if (subiu) { somDe(p, "nivel"); peca(p.dimension, "fx_pilar", p.location, { escala: 1.3, vida: 2 }); part(p.dimension, "runa", p.location, { n: 16, raio: 1.2 }); tentar(() => p.onScreenDisplay.setTitle(`§5NÍVEL ${d.nv}`, { fadeInDuration: 5, stayDuration: 30, fadeOutDuration: 12, subtitle: `§d+${subiu * 2} pontos de atributo` })); } salva(p);
}
