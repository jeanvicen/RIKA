// Todos os poderes moram aqui: o painel lê esta lista e a bola de cristal repete o último escolhido.
import { system } from "@minecraft/server";
import { est, tentar, aviso, cfg, setCfg, desperto, quemVe } from "./nucleo.js";

/** @type {Map<string, {id:string,cat:string,nome:string,desc:string,icone:string,f:(p:any)=>any,cd:number,op:any}>} */
export const PODERES = new Map();
/** op.solto: funciona até sem corpo; op.menu: abre tela, não fica armado; op.jardim: só dentro do Jardim Eterno */
export const poder = (cat, id, nome, desc, icone, f, cd = 12, op = {}) => PODERES.set(id, { id, cat, nome, desc, icone: "textures/njsakura/icones/" + icone, f, cd, op });
export const daCategoria = (cat) => [...PODERES.values()].filter((x) => x.cat === cat);
export function lancar(p, id, armar = true) {
  const x = PODERES.get(id), s = est(p), t = system.currentTick; if (!x || !p.isValid) return false;
  if (s.fora && !x.op.solto) { aviso(p, "§dVolte ao corpo primeiro §7(agache 2 vezes)"); return false; }
  if ((s.selado ?? 0) > t) { aviso(p, `§5Poderes trancados por §f${((s.selado - t) / 20).toFixed(1)}s`); return false; }
  if ((s.cd[id] ?? 0) > t) { aviso(p, `§7${x.nome} volta em §f${((s.cd[id] - t) / 20).toFixed(1)}s`); return false; }
  s.cd[id] = t + x.cd; if (armar && !x.op.menu) { setCfg(p, "armado", id); const v = est(quemVe(p)).viva; if (v) { v.poder = id; v.arma = -1; } }
  tentar(() => x.f(p), "poder " + id); return true;
}
export function repetirUltimo(p) { const id = String(cfg(p, "armado", "") || ""); if (!PODERES.has(id)) { aviso(p, "§dAgache 2 vezes para abrir o painel"); return; } if (desperto(p)) lancar(p, id); }
