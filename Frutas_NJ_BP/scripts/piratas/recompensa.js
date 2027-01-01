// Cartaz de procurado, mercado negro, Berries, Diário do começo e algema.
import { world, ItemStack } from "@minecraft/server";
import { NS, J, roda, tenta, jogadores, aviso, conta, entrega, ri, ef, agora, depois, sobe } from "../nucleo/base.js";
import { lista, extras, menuDiario } from "../nucleo/menu.js";
import { som, part } from "../nucleo/fx.js";
import { extra } from "../nucleo/golpes.js";
import { familia, prende } from "../nucleo/dano.js";
import { sorteia } from "../nucleo/mundo.js";
import { rei } from "../nucleo/haki.js";
import { despe } from "../nucleo/formas.js";
import { gasta } from "./navio.js";
import { FRUTAS } from "../dados/golpes.js";
const din = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, "."), B = NS + "berry", inv = (p) => p.getComponent("minecraft:inventory").container;
export const saldo = (p) => { const c = inv(p); let n = 0; for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it?.typeId === B) n += it.amount; } return n; };
export function paga(p, n) { if (saldo(p) < n) return false; const c = inv(p); for (let i = 0; i < c.size && n > 0; i++) { const it = c.getItem(i); if (it?.typeId !== B) continue; const q = Math.min(n, it.amount); n -= q; if (q === it.amount) c.setItem(i, undefined); else { it.amount -= q; c.setItem(i, it); } } return true; }
const LOJA = [["mapa_tesouro", "Mapa do Tesouro", 64], ["kairoseki", "4 Kairosekis", 48, 4], ["navio", "Navio Pirata", 160], ["bandeira", "Jolly Roger", 16], ["chapeu_palha", "Chapéu de Palha", 40], ["casaco_capitao", "Casaco de Capitão", 120], ["wado", "Wado Ichimonji", 420], ["shusui", "Shusui", 480], ["enma", "Enma", 760], ["yoru", "Yoru", 1400], [null, "Fruta do Diabo às cegas", 1600]];
const posto = (b) => b >= 30000 ? "Imperador do Mar" : b >= 12000 ? "Supernova" : b >= 4000 ? "Capitão conhecido" : b >= 800 ? "Encrenqueiro" : "Novato";
export function cartaz(p) { const d = J(p).d, l = jogadores().map((x) => [x.name, J(x).d.b]).sort((a, b) => b[1] - a[1]).slice(0, 8); lista(p, "PROCURADO", `§lVIVO OU MORTO§r\n\n§f${p.name}\n§7${d.f ? FRUTAS[d.f].nome : "sem fruta"} · ${posto(d.b)}\n§6฿ ${din(d.b)}.000§r\n§7Chefes derrotados: ${d.k}\n\n§eMais procurados por aqui§r\n${l.map(([n, b], i) => `${i + 1}. ${n}  §6฿ ${din(b)}.000§r`).join("\n")}`, [["Mercado negro", "g_moeda", () => mercado(p)]], () => menuDiario(p)); }
export function mercado(p) { lista(p, "Mercado negro", `§7Você tem §6${din(saldo(p))} Berries§7 no bolso.`, LOJA.map(([id, n, v, q = 1]) => [`${n}\n§r${saldo(p) >= v ? "§2" : "§4"}${din(v)} Berries`, id ? `textures/frutasnj/item/${id}` : "g_flor", () => { if (!paga(p, v)) { aviso(p, "§cFaltam Berries"); return; } entrega(p, id ? new ItemStack(NS + id, q) : sorteia()); som(p.dimension, "pirata_berries", p.location, 1); aviso(p, `§a${n} comprado`); mercado(p); }]), () => cartaz(p)); }
extras.diario.push(["Recompensa", "g_caveira", cartaz], ["Mercado negro", "g_moeda", mercado]);
world.afterEvents.itemUse.subscribe(({ itemStack: i, source: p }) => roda("item pirata", () => {
  const id = i?.typeId; if (id === NS + "diario") return p.isSneaking ? rei(p) : menuDiario(p); if (id === NS + "cartaz") return cartaz(p);
  if (id === NS + "saco_berries") { gasta(p); const n = ri(32, 64); entrega(p, new ItemStack(B, n)); som(p.dimension, "pirata_berries", p.location, 1); part(p.dimension, "sobe", p.location, "ouro", 8, 0.6); aviso(p, `§6+${n} Berries`); }
}));
// algema: um toque prende o poder de quem tem fruta por 30 s
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => { if (p.typeId !== "minecraft:player") return; roda("algema", () => { if (p.getComponent("minecraft:equippable").getEquipment("Mainhand")?.typeId !== NS + "algema" || !e.isValid) return; const m = extra(p, "pirata_algema", 1, "agua", (_, c) => { c.part("faisca", sobe(e.location, 1), 12, 0.5); if (e.typeId === "minecraft:player") { if (!tenta(() => world.gameRules.pvp, true)) return false; J(e).algema = agora() + 600; despe(e, true); aviso(e, "§3Algemado! Sua fruta apagou por 30 s"); } prende(e, familia(e, "frutasnj_chefe") ? 4 : 5, "agua"); }); if (m.trim()) aviso(p, "§c" + m); else gasta(p); }); });
// primeiro dia no mar
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn: n }) => { if (n) depois(60, () => { if (!p.isValid || tenta(() => p.getDynamicProperty(NS + "diario"))) return; p.setDynamicProperty(NS + "diario", true); entrega(p, new ItemStack(NS + "diario", 1)); conta(p, "Um §eDiário de Bordo§r apareceu na sua mochila. Abra para saber onde procurar as frutas."); }); });
