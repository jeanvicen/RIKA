// Comer a fruta, ganhar o Orbe (preso ao dono, volta sempre) e usar: toque = golpe, agachado = menu, agachado + soco = próximo golpe.
import { world, system, ItemStack } from "@minecraft/server";
import { NS, J, roda, tenta, agora, cada, jogadores, salva, aviso, conta, opcoes, golpeDe, mao, suja, entrega, depois } from "./base.js";
import { solta, resta, custo } from "./golpes.js";
import { semPoder } from "./dano.js";
import { despe } from "./formas.js";
import { pousa } from "./voo.js";
import { part, som, treme, gesto, peca } from "./fx.js";
import { FRUTAS } from "../dados/golpes.js";
import { menuOrbe } from "./menu.js";
const ehOrbe = (i) => i?.typeId.startsWith(NS + "orbe_");
/** vira dono da fruta */
export function come(p, f) {
  const j = J(p), d = j.d, F = FRUTAS[f]; d.f = f; d.xp = 0; d.n = 1; d.sel = F.golpes[0].id; j.cd = {}; salva(p); cuidaOrbe(p);
  som(p.dimension, "pirata_comer", p.location, 1); treme(p.dimension, p.location, 0.3, 0.6); part(p.dimension, "suga", { ...p.location, y: p.location.y + 1 }, F.corNome, 16, 2); peca(p.dimension, "anel", p.location, { cor: F.cor, escala: 3, vida: 1.2 });
  depois(12, () => { part(p.dimension, "clarao", { ...p.location, y: p.location.y + 1 }, F.corNome, 1, 2.5); part(p.dimension, "sobe", p.location, F.corNome, 20, 1); });
  tenta(() => p.onScreenDisplay.setTitle("§6" + F.nome, { subtitle: F.pt + " · " + F.tipo, fadeInDuration: 8, stayDuration: 50, fadeOutDuration: 16 }));
  conta(p, `Você comeu a §e${F.nome}§r (gosto horrível, parabéns). É pra vida toda.\n§7${F.passiva}\n§fToque com o Orbe§7 para atacar · §fagachado + toque§7 abre o menu · §fagachado + soco§7 troca o golpe.\n§cO mar não gosta mais de você.`);
}
export function perde(p) { const j = J(p); despe(p, true); pousa(p); j.desp = null; j.def = null; j.sala = null; j.d.f = null; j.d.sel = null; j.d.n = 1; j.d.xp = 0; salva(p); cuidaOrbe(p); }
/** garante exatamente um orbe certo no inventário */
export function cuidaOrbe(p) {
  const j = J(p), c = p.getComponent("minecraft:inventory")?.container, quer = j.d.f ? NS + "orbe_" + j.d.f : null; if (!c) return; let tem = 0;
  const cur = tenta(() => p.getComponent("minecraft:cursor_inventory")), naMao = cur?.item; if (ehOrbe(naMao)) { if (naMao.typeId === quer) tem++; else tenta(() => cur.clear()); }
  for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (!ehOrbe(it)) continue; if (it.typeId !== quer || tem) c.setItem(i, undefined); else tem++; }
  const e = p.getComponent("minecraft:equippable"), off = e.getEquipment("Offhand"); if (ehOrbe(off)) { if (off.typeId !== quer || tem) e.setEquipment("Offhand", undefined); else tem++; }
  if (!quer || tem) return; const it = new ItemStack(quer, 1), F = FRUTAS[j.d.f]; it.lockMode = "inventory"; it.keepOnDeath = true; it.setLore(["§7" + F.pt, "§7Toque: golpe · Agachado: menu"]); if (c.addItem(it)) { if (agora() % 200 < 20) aviso(p, "§cAbra um espaço: seu Orbe quer voltar"); }
}
cada(20, "orbe", () => { for (const p of jogadores()) cuidaOrbe(p); });
world.afterEvents.playerSpawn.subscribe(({ player: p }) => depois(5, () => { if (p.isValid) cuidaOrbe(p); }));
world.afterEvents.entitySpawn.subscribe(({ entity: e }) => { if (e?.isValid && e.typeId === "minecraft:item") tenta(() => { if (ehOrbe(e.getComponent("minecraft:item").itemStack)) e.remove(); }); });
world.afterEvents.itemCompleteUse.subscribe(({ itemStack: i, source: p }) => {
  if (!i?.typeId.startsWith(NS + "fruta_")) return; const f = i.typeId.slice((NS + "fruta_").length), j = J(p); if (!FRUTAS[f]) return;
  if (!j.d.f) return come(p, f); if (opcoes().canonica) { conta(p, "§4Duas frutas no mesmo corpo. O mar avisou."); part(p.dimension, "fumaca", p.location, "treva", 20, 1); return depois(10, () => p.kill()); }
  if (!String(p.getGameMode()).includes("Creative")) entrega(p, new ItemStack(i.typeId, 1)); aviso(p, "§cSeu corpo já tem um demônio. Só cabe uma fruta.");
});
/** próximo golpe da mesma aba */
export function proximo(p) { const j = J(p), F = FRUTAS[j.d.f]; if (!F) return; const at = golpeDe(j.d.f, j.d.sel) ?? F.golpes[0], l = F.golpes.filter((g) => g.aba === at.aba && g.nivel <= j.d.n && (g.aba !== "despertar" || j.desp)); if (!l.length) return; j.d.sel = l[(l.indexOf(at) + 1) % l.length].id; suja(p); som(p.dimension, "random.click", p.location, 0.4, 1.4); hud(p, true); }
export function usa(p) { const j = J(p); if (j.cena > agora()) return; if (p.isSneaking && !j.voo) return menuOrbe(p); const m = solta(p, j.d.sel); if (m.trim()) aviso(p, "§c" + m); }
world.afterEvents.itemUse.subscribe(({ itemStack: i, source: p }) => { if (ehOrbe(i)) roda("usar orbe", () => usa(p)); });
world.afterEvents.playerSwingStart.subscribe(({ player: p, heldItemStack: i }) => { if (ehOrbe(i) && p.isSneaking) roda("trocar golpe", () => { const j = J(p), t = agora(); if (t - (j.troca ?? 0) < 5) return; j.troca = t; proximo(p); }); });
export function hud(p, ja) {
  const j = J(p), d = j.d; if (!d.cf.hud || !ja && (j.avisoAte ?? 0) > agora()) return; const F = FRUTAS[d.f], g = golpeDe(d.f, d.sel), m = semPoder(p), q = resta(p, d.sel), n = Math.round(10 * d.xp / custo(d.n));
  const l1 = m ? `§cSem poder: ${m}` : `§e${g?.nome ?? "agache e toque"} ${q > 0 ? `§c${q.toFixed(1)}s` : "§a●"}`, l2 = `§7Maestria §f${d.n} §a${"|".repeat(n)}§8${"|".repeat(10 - n)}${d.ha || d.ho ? ` §9Haki ${Math.round(j.gas)}%` : ""}${j.desp ? ` §6${Math.max(0, Math.ceil((j.desp.ate - agora()) / 20))}s` : ""}`;
  p.onScreenDisplay.setActionBar(l1 + "\n" + l2);
}
cada(4, "painel", () => { for (const p of jogadores()) if (ehOrbe(mao(p))) hud(p); });
