// Roupas: catorze estilos completos, com e sem capa, mais espadas e acessórios.
import { N, est, veste, vestir, item, dar, aviso, fx, som, acima, inv, mao, cada, jogadores, cfg, setCfg } from "./nucleo.js";
import { ESTILOS, ESPADAS } from "./dados.js";
import { acao } from "./passos.js";
import { comAsas } from "./petalas.js";
const trocar = (p, slot, id) => { const a = veste(p, slot); vestir(p, slot, id ? item(id) : undefined); if (a && !/^njsakura:(roupa_|hakama_|tabi_|asas)/.test(a.typeId)) dar(p, a); };
export function vestirEstilo(p, k) {
  const s = est(p); if (s.forma || s.gigante || s.avatar) return aviso(p, "§dVolte ao normal primeiro"); const asas = comAsas(p); trocar(p, "Chest", `roupa_${k}${asas ? "_asas" : ""}`); trocar(p, "Legs", "hakama_" + k); trocar(p, "Feet", "tabi_" + k);
  fx(p.dimension, "redemoinho_grande", p.location); fx(p.dimension, "estouro", acima(p.location, 1)); som(p.dimension, "place.cherry_leaves", p.location, 1.1, 1); acao(p, "surgir"); aviso(p, "§d" + ESTILOS[k]);
}
export function tirarRoupa(p) { for (const k of ["Chest", "Legs", "Feet"]) if (/^njsakura:(roupa_|hakama_|tabi_)/.test(veste(p, k)?.typeId ?? "")) vestir(p, k); fx(p.dimension, "estouro", acima(p.location, 1)); }
/** quem já forjou (ou ganhou) uma katana pode chamar outra pelo painel; quem nunca teve precisa forjar */
cada(40, () => { for (const p of jogadores()) { if (cfg(p, "forjou", false)) continue; const c = inv(p); for (let i = 0; i < c.size; i++) if (/^njsakura:espada_sakura/.test(c.getItem(i)?.typeId ?? "")) { setCfg(p, "forjou", true); break; } } }, "katana forjada");
export function pegarEspada(p, k) { const c = inv(p), id = N + k; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId.replace(/_nua$/, "") === id) { if (i < 9) p.selectedSlotIndex = i; else c.swapItems(i, p.selectedSlotIndex, c); return aviso(p, "§d" + ESPADAS[k]); }
  if (!cfg(p, "forjou", false) && String(p.getGameMode()) !== "Creative") { p.sendMessage("§dA Katana Sakura precisa ser forjada: §f2 Aço das Mil Pétalas, 2 Fio do Vazio e 1 Coração da Cerejeira§7. Depois disso, o painel chama ela de volta quando você quiser."); return aviso(p, "§dForje a primeira katana §7(receita no chat)"); }
  const it = item(k); if (!mao(p)) c.setItem(p.selectedSlotIndex, it); else { let v = -1; for (let i = 0; i < 9 && v < 0; i++) if (!c.getItem(i)) v = i; if (v >= 0) { c.setItem(v, it); p.selectedSlotIndex = v; } else dar(p, it); } fx(p.dimension, "junta", acima(p.location, 1.2)); som(p.dimension, "item.trident.return", p.location, 1.5, 0.8); aviso(p, `§d${ESPADAS[k]} §7• bata para sacar, use para as técnicas`); }
export function cristal(p) {
  if (est(p).forma || est(p).gigante || est(p).avatar) return aviso(p, "§dVolte ao normal primeiro"); for (const [k, id] of [["Chest", "cristal_peito"], ["Legs", "cristal_calca"], ["Feet", "cristal_bota"]]) trocar(p, k, id);
  dar(p, item("cristal_elmo")); fx(p.dimension, "redemoinho_grande", p.location); som(p.dimension, "place.cherry_leaves", p.location, 1.1, 1); acao(p, "surgir"); aviso(p, "§dArmadura de Cristal Sakura §7(o elmo está na mochila)");
}
