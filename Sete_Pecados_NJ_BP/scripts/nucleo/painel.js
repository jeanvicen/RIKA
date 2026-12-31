// Painéis: agachar duas vezes abre o do Pecado que está na cabeça. Segurando o controle abre um, sem ele abre o outro.
import { world, system } from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";
import { tentar, est, agora, ativo, mao, podeAgir, aviso } from "./base.js";
import { voando } from "./voo.js";

const JANELA = 16;           // ticks entre as duas agachadas (cabe o botão de agachar do celular)
/** botoes: [{ t: texto, i: ícone, f: ação }]; devolve depois de rodar a ação escolhida */
export async function menu(p, titulo, corpo, botoes) {
  const s = est(p); if (s.menu) return; s.menu = true;
  try {
    const f = new ActionFormData().title(titulo).body(corpo); for (const b of botoes) f.button(b.t, b.i);
    for (let n = 0; n < 12; n++) {
      const r = await f.show(p);
      if (r.canceled) { if (r.cancelationReason === FormCancelationReason.UserBusy) { await system.waitTicks(8); continue; } return; }
      s.menu = false; if (podeAgir(p)) await botoes[r.selection]?.f?.(); return;
    }
  } catch (e) { if (tentar(() => p.isValid, false)) console.warn("[7 Pecados NJ] painel: " + e); } finally { s.menu = false; }
}
export function abre(p) {
  const x = ativo(p); if (!x || voando(p) || !podeAgir(p) || est(p).canta) return;
  const m = mao(p); if (m?.typeId === x.controle.id) return x.painelControle(p);
  if (x.maoVazia && m) return aviso(p, "§7Esvazie a mão para abrir o painel geral, ou segure o " + x.controle.nome);
  return x.painelGeral(p);
}
export function agachou(p) { const s = est(p), t = agora(), d = t - (s.agacho ?? -99); s.agacho = t; if (d > 1 && d <= JANELA) { s.agacho = -99; tentar(() => abre(p)); } }
world.afterEvents.entityStartSneaking.subscribe(({ entity: p }) => { if (p.typeId === "minecraft:player") agachou(p); });
