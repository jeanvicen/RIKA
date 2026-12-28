// Roda de poderes, escolha de raca e ajustes.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { D } from "./dados.js";
import { NS, forma, som, tenta, vivo, depois, cfgMundo, salvaMundo } from "./base.js";
import { est, guarda, poderesDe, formasDe, golpeSel, transformado, formaNatural, vestePecas, bonus, RACA, limpaBonus } from "./estado.js";
import { transforma, nasce } from "./cenas.js";
import { alternaVoo } from "./voo.js";
import { desafia, FREQ } from "./rivais.js";

const espera = (t) => new Promise((ok) => system.runTimeout(ok, t));
const aberto = new Set();
/** abre insistindo enquanto o jogador estiver com chat/pausa aberto */
async function mostra(p, f, n = 12) { for (let i = 0; i < n; i++) { if (!vivo(p)) return { canceled: true }; const r = await f.show(p); if (r.canceled && r.cancelationReason === "UserBusy") { await espera(10); continue; } return r; } return { canceled: true }; }
const UI = "textures/ui/nja/";
export async function escolheRaca(p) {
  if (est(p).raca || aberto.has(p.id)) return; aberto.add(p.id);
  try {
    while (vivo(p) && !est(p).raca) {
      const f = new ActionFormData().title(D.marcaCartas + "Escolha sua origem").body("§lEscolha sua origem§r\n§7Vale para sempre neste mundo");
      f.button("§l§cKharun§r\n24 formas, do estalo\nà singularidade", UI + "raca_kharun").button("§l§bSoberano do Vazio§r\nApaga o que quiser.\nInclusive o lugar", UI + "raca_vazio").button("§l§eZelador Celeste§r\nAsas, tempo e cura.\n3 patentes", UI + "raca_celeste");
      const r = await mostra(p, f, 60); if (r.canceled) { p.sendMessage("§7Sem pressa. Use o §cBracelete Astral§7 quando quiser escolher sua origem."); return; }
      const raca = ["kharun", "vazio", "celeste"][r.selection]; if (!raca) return;
      const c = await mostra(p, new ActionFormData().title("Certeza?").body(`Você será §l${RACA[raca]}§r para sempre neste mundo.`).button("§2É isso. Despertar.").button("§8Voltar"));
      if (!c.canceled && c.selection === 0) { nasce(p, raca); return; }
    }
  } finally { aberto.delete(p.id); }
}
const curto = (t) => t.replace(/§./g, "");
export async function roda(p, aba, pag = 0) {
  const s = est(p); if (!s.raca || aberto.has(p.id)) return; aberto.add(p.id);
  try {
    aba ??= s.aba ?? "poder";
    for (;;) {
      const formas = formasDe(s); if (aba === "forma" && !formas.length) aba = "poder"; const lista = aba === "forma" ? formas : poderesDe(s), np = Math.max(1, Math.ceil(lista.length / 8)); pag = (pag + np) % np; s.aba = aba;
      const fatia = lista.slice(pag * 8, pag * 8 + 8), atual = forma(s.forma), sel = golpeSel(s), f = new ActionFormData().title(D.marcaRadial + "Roda Astral").body(aba === "forma" ? "Formas: da mais fraca à mais forte" : "Poderes");
      for (let i = 0; i < 8; i++) { const x = fatia[i]; if (!x) f.button(""); else if (aba === "forma") f.button(x.id === s.forma ? "§cDestrans-\nformar" : `§f${x.nome}`, `${UI}forma/${x.id === s.forma ? formaNatural(s) : x.id}`); else f.button(x.id === sel.id ? `§e» ${x.nome}` : `§f${x.nome}`, `${UI}poder/${x.id}`); }
      f.button(transformado(s) ? `§6${atual.nome}\n§cVoltar ao normal` : `§6${atual.nome}`, `${UI}forma/${s.forma}`).button(np > 1 ? `§7${(pag - 1 + np) % np + 1}/${np}` : "").button(np > 1 ? `§7${(pag + 1) % np + 1}/${np}` : "");
      f.button(aba === "poder" ? "§ePoderes" : "§fPoderes", `${UI}poder/${sel.id}`).button(formas.length ? (aba === "forma" ? "§eFormas" : "§fFormas") : "", `${UI}forma/${formas.at(-1)?.id ?? "base"}`).button("§fAjustes", "textures/items/nja/bracelete").button(s.voo ? "§ePousar" : "§fVoar", `${UI}forma/vendaval`).button("§8x");
      const r = await mostra(p, f); if (r.canceled || r.selection === undefined || r.selection === 15) return; const k = r.selection; som(p.dimension, "ui", p.location, .6, k > 8 ? .9 : 1.2);
      if (k === 9) { pag--; continue; } if (k === 10) { pag++; continue; } if (k === 11) { aba = "poder"; pag = 0; continue; } if (k === 12) { aba = "forma"; pag = 0; continue; } if (k === 13) { await ajustes(p); return; } if (k === 14) { alternaVoo(p); return; }
      if (k === 8) { if (transformado(s)) transforma(p, formaNatural(s)); return; } const x = fatia[k]; if (!x) return;
      if (aba === "forma") { depois(2, () => transforma(p, x.id === s.forma ? formaNatural(s) : x.id)); s.aba = "poder"; return; }
      guarda(p, "sel", x.id); tenta(() => p.onScreenDisplay.setActionBar(`§6${curto(x.nome)} §7pronto. Use o orbe.`)); return;
    }
  } finally { aberto.delete(p.id); }
}
export async function ajustes(p) {
  const s = est(p), dono = tenta(() => p.commandPermissionLevel >= 1, false) || world.getAllPlayers().length === 1, f = new ModalFormData().title("Ajustes do Fúria Astral");
  f.dropdown("Cor do traje", D.cores.map((c) => c[1]), { defaultValueIndex: s.cor }).toggle("Corpo completo do guerreiro\n§7Ligue se o cabelo do seu personagem aparece por baixo. Esconde o personagem inteiro e usa o rosto do mod.", { defaultValue: s.inteiro }).dropdown("Tom de pele (só no corpo completo)", ["Claro", "Médio", "Escuro"], { defaultValueIndex: s.tom }).dropdown("Cena de transformação", ["Completa", "Rápida", "Instantânea"], { defaultValueIndex: s.cine }).toggle("Meus poderes quebram o terreno", { defaultValue: p.getDynamicProperty(NS + "terreno") !== false }).toggle("Mostrar energia na tela", { defaultValue: s.hud });
  if (dono) f.dropdown("Rivais aparecem (mundo)", FREQ.map((x) => x[0]), { defaultValueIndex: cfgMundo().rivais ?? 2 }); f.dropdown("Desafiar agora", ["Ninguém", "Errante de Ferrugem", "Duelista do Cometa", "Colosso de Basalto", "Nhar, o Devora-Auroras"], { defaultValueIndex: 0 });
  const r = await mostra(p, f); if (r.canceled || !r.formValues) return; const [cor, inteiro, tom, cine, ter, hud, ...resto] = r.formValues; const era = s.inteiro; guarda(p, "cor", cor); guarda(p, "inteiro", inteiro); guarda(p, "tom", tom); guarda(p, "cine", cine); guarda(p, "hud", hud); p.setDynamicProperty(NS + "terreno", ter);
  if (dono) salvaMundo({ rivais: resto[0] }); if (s.vestido) { vestePecas(p); if (era && !inteiro) { limpaBonus(p); } bonus(p); } som(p.dimension, "estilhaco", p.location, .8); const q = resto[dono ? 1 : 0]; if (q > 0) depois(10, () => desafia(p, q - 1));
}
