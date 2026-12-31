// A máscara entrega tudo: orbe e armas, que não caem, não se perdem e somem quando ela sai do rosto.
import { world, ItemStack, ItemLockMode, EquipmentSlot } from "@minecraft/server";
import { N, MASCARAS, ehMascara, tentar, cada, jogadores, est, agora, cabeca, ativo, opcao, fala } from "./base.js";
import { part, som, peca, gesto, COR } from "./efeitos.js";
import { vivo } from "./combate.js";

export const ORBE = N + "orbe", KATANA = N + "katana", PRESAS = N + "presas", AGULHAS = N + "agulhas";
const KIT = {
  [ORBE]: ["§bOrbe do Sopro", ["§7Agachar 2x: painel de poderes", "§7Ao levantar, o poder escolhido sai", "§7Usar: repete o último poder"]],
  [KATANA]: ["§3Meia-Noite", ["§7Bater: sequência de 5 cortes", "§7Usar: saque relâmpago", "§7Agachado + usar: guarda que devolve"]],
  [PRESAS]: ["§6Presas Gêmeas", ["§7Bater: sequência de 4 golpes", "§7Usar: some e reaparece nas costas do alvo"]],
  [AGULHAS]: ["§7Agulhas de Cobre", ["§7Usar: lança uma agulha", "§7Agachado + usar: leque de sete"]],
};
const bolsa = (p) => p.getComponent("minecraft:inventory").container, cursor = (p) => tentar(() => p.getComponent("minecraft:cursor_inventory")?.item?.typeId);
const cria = (id, nome, lore, trava = ItemLockMode.inventory) => { const i = new ItemStack(id, 1); i.keepOnDeath = true; i.lockMode = trava; i.nameTag = nome; i.setLore(lore); return i; };
const NOME = ["§3Máscara do Suzaki", ["§7Vista e receba tudo", "§7Tire e tudo volta ao normal"]];
const eq = (p) => p.getComponent("minecraft:equippable");

/** troca a aparência da máscara conforme o estado (fúria > sumido/oculta > sopro > normal) */
export function rosto(p) {
  const at = cabeca(p); if (!ehMascara(at?.typeId)) return; const s = est(p);
  const id = (s.sumido ?? 0) > agora() || !opcao(p, "traje") ? MASCARAS.oculta : (s.furia ?? 0) > agora() ? MASCARAS.furia : s.sopro ? MASCARAS.sopro : MASCARAS.normal;
  if (at.typeId === id) return; const n = cria(id, ...NOME, ItemLockMode.none); eq(p).setEquipment(EquipmentSlot.Head, n);
}
let aoTirar = (_p) => {}; export const quandoTirar = (f) => { aoTirar = f; };
function limpa(p) { const c = bolsa(p); for (let i = 0; i < c.size; i++) { const t = c.getItem(i)?.typeId; if (t && KIT[t]) c.setItem(i, undefined); else if (t && t !== MASCARAS.normal && ehMascara(t)) c.setItem(i, cria(MASCARAS.normal, ...NOME, ItemLockMode.none)); } }
function cuida(p) {
  const s = est(p), tem = ativo(p);
  if (tem) {
    const c = bolsa(p), vistos = new Set([cursor(p)]);
    for (let i = 0; i < c.size; i++) { const t = c.getItem(i)?.typeId; if (!t) continue; if (KIT[t]) { if (vistos.has(t)) c.setItem(i, undefined); else vistos.add(t); } }
    for (const id in KIT) if (!vistos.has(id) && c.emptySlotsCount > 0) c.addItem(cria(id, ...KIT[id]));
  } else limpa(p);
  if (tem === s.vestia) return; const antes = s.vestia; s.vestia = tem;
  if (tem) {
    rosto(p); if (antes === undefined && p.getDynamicProperty(N + "vestia")) return; p.setDynamicProperty(N + "vestia", true);
    const d = p.dimension, l = p.location; gesto(p, "desperta"); som(d, "veste", l, 1, 1); peca(d, "marca", l, { escala: 1.4, vida: 2, cor: COR.brasa[0] }); part(d, "sobe", l, "brasa", 40, 1.3); part(d, "fumaca", l, "fumaca", 16, 0.8);
    tentar(() => p.onScreenDisplay.setTitle("§3Suzaki", { subtitle: "§7O ninja da Brasa Azul", fadeInDuration: 6, stayDuration: 40, fadeOutDuration: 12 }));
    if (!p.getDynamicProperty(N + "ensinou")) { p.setDynamicProperty(N + "ensinou", true); fala(p, "§3[Suzaki] §fSegure o §bOrbe do Sopro§f e agache 2 vezes: abre o painel. Escolheu, levantou, saiu."); fala(p, "§7Para aprender o Sopro (desvio de 100%): desvie, derrube inimigos ou fique agachado e parado com o orbe na mão."); }
  } else if (antes) { p.setDynamicProperty(N + "vestia", undefined); tentar(() => aoTirar(p)); som(p.dimension, "esquiva", p.location, 0.6, 0.6); }
}
cada(6, () => { for (const p of jogadores()) if (vivo(p) && agora() - (est(p).entrou ?? 0) > 20) tentar(() => cuida(p)); });
world.afterEvents.playerSpawn.subscribe(({ player: p }) => { est(p).entrou = agora(); });
