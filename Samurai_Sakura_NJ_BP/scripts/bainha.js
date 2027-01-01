// A Katana Sakura mora na bainha: sai na hora do golpe e volta sozinha depois, mesmo com ela selecionada.
import { world, system, ItemStack } from "@minecraft/server";
import { N, cfg, est, tentar, jogadores, cada, depois, inv, mao, som, fx, soma, acima, frente, norm, sub, peito, ameacas } from "./nucleo.js";
import { LUTA, NA_BAINHA } from "./dados.js";
import { acao, ehLamina, ehSamurai } from "./passos.js";

const FORA = 110;   // tiques sem lutar até guardar
export const qual = (id) => (id ?? "").replace(N, "").replace(/_nua$/, "");
export const nua = (id) => /^njsakura:.*_nua$|^njsakura:espada_viva$/.test(id ?? "");
/** quem manda na lâmina: ele mesmo, ou a alma que mora nela */
export const mestre = (p) => { const a = est(p).alma && world.getEntity(est(p).alma); return a?.isValid ? a : p; };
/** "todas" (os sessenta combos misturados, sem trocar nada) ou uma respiração só */
export const escolhida = (p) => { const k = String(cfg(mestre(p), "respira2", "todas")); return LUTA[k] ? k : "todas"; };
/** a respiração do momento */
export const estilo = (p) => { const k = escolhida(p); return k !== "todas" ? k : LUTA[est(p).resp] ? est(p).resp : "sakura"; };
export const corDe = (p) => { const k = estilo(p); return k === "sakura" ? "" : "_" + k; };
const SAI = 5;   // tique em que a lâmina do saque passa cortando
/** a cor para as partículas: rosa, ou o nome da respiração */
export const tinta = (cor) => (cor || "_rosa").slice(1);
/** a cor da lâmina que está na mão: a do samurai é sempre branca */
const tom = (p) => (ehSamurai(mao(p)?.typeId) ? "neve" : tinta(corDe(p)));
/** troca o item sem perder nome, encanto nem anotação */
function trocar(p, i, id) {
  const c = inv(p), a = c.getItem(i); if (!a) return; const n = new ItemStack(id, 1); if (a.nameTag) n.nameTag = a.nameTag; n.setLore(a.getLore()); n.keepOnDeath = a.keepOnDeath; n.lockMode = a.lockMode;
  const de = a.getComponent("minecraft:enchantable"), para = n.getComponent("minecraft:enchantable"); for (const e of de?.getEnchantments() ?? []) tentar(() => para?.addEnchantment(e), "encanto da lâmina");
  for (const k of a.getDynamicPropertyIds()) n.setDynamicProperty(k, a.getDynamicProperty(k)); c.setItem(i, n);
}
export const limpo = (s) => !s.forma && !s.fora && !s.gigante && !s.pose;
/** mantém a lâmina na mão por mais um tempo */
export function segura(p) { const s = est(p); s.nuaAte = system.currentTick + FORA; s.guardando = undefined; }
/** tira da bainha com o corpo todo. devolve em quantos tiques a lâmina passa cortando (0: já estava na mão) */
export function sacar(p, gesto = "saca_es") {
  const it = mao(p), s = est(p); if (!ehLamina(it?.typeId) && !ehSamurai(it?.typeId)) return 0; segura(p); if (nua(it.typeId)) return 0;
  const c = tom(p), d = p.dimension; trocar(p, p.selectedSlotIndex, it.typeId + "_nua"); if (gesto) acao(p, gesto);
  s.jogada = undefined; s.ultimo = "saque"; s.emenda = 14; s.corteEm = system.currentTick + SAI; s.golpeAte = system.currentTick + SAI + 4; s.comboAte = s.golpeAte + 24;
  som(d, "item.trident.return", p.location, 1.9, 0.7); som(d, "mace.smash_air", p.location, 2, 0.25); const f = frente(p), boca = soma(acima(p.location, 0.95), { x: f.z, y: 0, z: -f.x }, 0.35);
  fx(d, "clarao_" + c, boca); fx(d, "fagulha_" + c, boca); fx(d, "sopro_" + c, p.location); return SAI;
}
/** guarda com calma: limpa a lâmina no ar, encosta na boca da bainha e empurra até o clique */
export function embainhar(p) {
  const s = est(p), it = mao(p); if (!it || !daBainha(it.typeId)) return; const vez = (s.guardando = {}), i = p.selectedSlotIndex;
  acao(p, ehSamurai(it.typeId) ? "guarda_sam" : "guarda_es"); som(p.dimension, "item.trident.throw", p.location, 1.9, 0.25); depois(18, () => p.isValid && s.guardando === vez && som(p.dimension, "item.trident.return", p.location, 1.5, 0.35));
  depois(NA_BAINHA, () => { if (!p.isValid || s.guardando !== vez) return; s.guardando = undefined; const a = inv(p).getItem(i); if (p.selectedSlotIndex === i && a?.typeId === it.typeId) { trocar(p, i, N + qual(it.typeId)); som(p.dimension, "random.anvil_land", p.location, 2, 0.12); const f = frente(p); fx(p.dimension, "fagulha_" + tom(p), soma(acima(p.location, 0.95), { x: f.z, y: 0, z: -f.x }, 0.35)); } });
}
const daBainha = (id) => /^njsakura:.*_nua$/.test(id ?? "");
cada(2, () => { for (const p of jogadores()) { const s = est(p), t = system.currentTick, i = p.selectedSlotIndex, it = mao(p);
  if (s.vaga !== i || t % 20 === 0) { s.vaga = i; const c = inv(p); for (let k = 0; k < c.size; k++) if (k !== i && daBainha(c.getItem(k)?.typeId)) trocar(p, k, c.getItem(k).typeId.replace(/_nua$/, "")); }
  if (!daBainha(it?.typeId)) { s.guardando = undefined; continue; } if (!limpo(s)) { trocar(p, i, it.typeId.replace(/_nua$/, "")); continue; }
  s.nuaAte ??= t + FORA; if (!s.guardando && t >= s.nuaAte && t >= (s.acaoAte ?? 0)) embainhar(p); } }, "bainha");
world.afterEvents.playerHotbarSelectedSlotChange.subscribe(({ player: p, itemStack }) => tentar(() => { const s = est(p); s.guardando = undefined; if (ehLamina(itemStack?.typeId) || ehSamurai(itemStack?.typeId)) som(p.dimension, "armor.equip_leather", p.location, 1.3, 0.5); }, "trocar de lâmina"));
export { norm, sub, peito, ameacas };
