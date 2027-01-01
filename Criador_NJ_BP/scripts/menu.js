// O menu: quinze poderes, os modos de cada um e dois ajustes.
import { system } from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";
import { N, barra } from "./base.js";
import { PODERES, ativo, escolhe, falta } from "./poderes.js";
import { podeQuebrar, trocaQuebrar } from "./terreno.js";
import { cinema } from "./forca.js";

/* o jogo recusa a tela enquanto outra fecha: tenta de novo por um instante */
async function mostra(f, p, vezes = 20) { for (; ;) { const r = await f.show(p); if (!r.canceled || r.cancelationReason !== FormCancelationReason.UserBusy || vezes-- <= 0 || !p.isValid) return r; await system.waitTicks(5); } }
export async function menu(p) {
  const [a, am] = ativo(p), f = new ActionFormData().title("Criador da Existência").body(`§6Agora: §f${a.nome}, ${am.nome}\n§7Use o Núcleo pra soltar. Agache e bata no ar pra trocar de modo.\n§cVocê não é imortal: proteja-se.`);
  for (const q of PODERES) f.button((q === a ? "§l" : "") + q.nome + `§r\n§8${q.modos.length > 1 ? q.modos.length + " modos" : q.modos[0].nome}`, `textures/criador/poderes/${q.id}`);
  f.button(`Quebrar o cenário: ${podeQuebrar() ? "ligado" : "desligado"}\n§8vale pro mundo todo`, "textures/criador/poderes/cenario"); f.button(`Câmera de cinema: ${cinema(p) ? "ligada" : "desligada"}\n§8no Julgamento Divino`, "textures/criador/poderes/camera");
  const r = await mostra(f, p); if (r.canceled || !p.isValid) return; const i = r.selection;
  if (i === PODERES.length) { trocaQuebrar(); return menu(p); } if (i > PODERES.length) { p.setDynamicProperty(N + "cinema", !cinema(p)); return menu(p); }
  const q = PODERES[i]; if (q.modos.length === 1) return void escolhe(p, q.id, q.modos[0].id);
  const g = new ActionFormData().title(q.nome); for (const m of q.modos) { const t = falta(p, q, m); g.button(`${m.nome}${t ? ` §4(${Math.ceil(t / 20)} s)` : ""}§r\n§8${m.dica}`, `textures/criador/poderes/${q.id}`); } g.button("Voltar");
  const s = await mostra(g, p); if (s.canceled || !p.isValid) return; if (s.selection >= q.modos.length) return menu(p); escolhe(p, q.id, q.modos[s.selection].id); barra(p, `§6${q.nome} §8| §f${q.modos[s.selection].nome}\n§7Use o Núcleo pra soltar`);
}
