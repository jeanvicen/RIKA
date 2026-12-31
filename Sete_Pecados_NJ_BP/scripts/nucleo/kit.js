// Kit: monta um Pecado inteiro a partir de uma ficha (arma, energia, poderes, transformações, roupas). Painéis, custo, recarga e itens saem prontos.
import { world, system } from "@minecraft/server";
import { N, registrar, tentar, cada, agora, est, jogadores, cabeca, mao, recarga, recarregar, segundos, aviso, ativo, podeAgir, peito } from "./base.js";
import { part, som, peca, gesto, CIRCULO, COR } from "./efeitos.js";
import { fere, depois, preso } from "./combate.js";
import { veste } from "./itens.js";
import { menu } from "./painel.js";
import { ligada, alterna, chance } from "./esquiva.js";
import { registraRoupas, botoes, estreia } from "./roupas.js";

const I = (n) => "textures/nj7p/itens/" + n;
/**
 * f = { id, nome, cor, circulo, vestes[], vesteNome, titulo, subtitulo, ensina[], arma:{id,nome}, roupas:[[id,nome]],
 *       energia:{ nome, max, regen (por s), cor }, poderes:{ id:{ nome, desc, custo, cd, gesto, f(p) } },
 *       formas:[{ id, nome, desc, qual (índice em vestes), dura (s, 0 = sem fim), cd, cansaco, minimo, entra(p), sai(p), pode(p) }],
 *       extras(p) -> botões, topo(p) -> texto, forca(p) -> multiplicador, barato(p) -> multiplicador de custo, passivo(p) a cada 10 ticks }
 */
export function criaKit(f) {
  const E = f.energia, k = { ficha: f };
  k.e = (p) => (est(p)["k_" + f.id] ??= { v: E.max, sel: tentar(() => p.getDynamicProperty(N + "sel_" + f.id)) ?? Object.keys(f.poderes)[0], fim: 0 });
  k.qual = (p) => f.vestes.indexOf(cabeca(p)?.typeId);
  k.ativo = (p) => ativo(p)?.id === f.id;
  k.forma = (p) => f.formas?.find((x) => x.qual === k.qual(p));
  k.forca = (p) => tentar(() => f.forca?.(p), 1) ?? 1;
  k.fere = (p, e, n, o) => fere(p, e, n * k.forca(p), o);
  k.dano = (p, n) => n * k.forca(p);
  const custo = (p, m) => Math.ceil(m.custo * (tentar(() => f.barato?.(p), 1) ?? 1));
  k.gasta = (p, n) => { const s = k.e(p); if (s.v < n) return false; s.v -= n; return true; };
  k.enche = (p, n) => { const s = k.e(p); s.v = Math.max(0, Math.min(E.max, s.v + n)); };

  k.usa = (p, id) => {
    const m = f.poderes[id], s = k.e(p); if (!m || !podeAgir(p) || est(p).canta) return false;
    const cd = recarga(p, f.id + id); if (cd) { aviso(p, `§8${m.nome}: ${segundos(cd)}s`); return false; }
    const c = custo(p, m); if (s.v < c) { aviso(p, `§c${E.nome} insuficiente §7(${Math.floor(s.v)}/${c})`); som(p.dimension, "random.fizz", p.location, 0.4, 1.6); return false; }
    let r; try { r = m.f(p); } catch (e) { console.warn(`[7 Pecados NJ] ${f.id}/${id}: ${e}\n${e?.stack}`); return false; }
    if (r === false) return false; if (typeof r === "string") { aviso(p, "§7" + r); return false; }
    s.v = Math.max(0, s.v - c); recarregar(p, f.id + id, m.cd); if (m.gesto !== null) gesto(p, m.gesto ?? "conjura"); return true;
  };
  world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => { if (i?.typeId === f.arma.id && !est(p).menu) system.run(() => { if (k.ativo(p)) k.usa(p, k.e(p).sel); }); });

  // ---------- transformações ----------
  k.entra = (p, x) => {
    if (k.qual(p) === x.qual) return k.sai(p);
    const cd = recarga(p, f.id + "_f_" + x.id); if (cd) return aviso(p, `§7${x.nome} volta em ${segundos(cd)}s`);
    const nao = tentar(() => x.pode?.(p)); if (typeof nao === "string") return aviso(p, "§7" + nao);
    if (x.minimo && k.e(p).v < x.minimo) return aviso(p, `§c${E.nome} precisa de ${x.minimo}`);
    if (x.cd) recarregar(p, f.id + "_f_" + x.id, x.cd + (x.dura ?? 0));
    const d = p.dimension, l = p.location, c = { ...l, y: l.y + 1.1 }, cor = x.cor ?? f.cor;
    gesto(p, x.gesto ?? "desperta"); peca(d, "circulo", l, { escala: 1.5, vida: 2.8, cor: CIRCULO[x.circulo ?? f.circulo] }); part(d, "suga", c, cor, 50, 3); som(d, "beacon.activate", l, 1, 1.1);
    depois(x.espera ?? 10, p, () => {
      const era = k.forma(p); if (era) tentar(() => era.sai?.(p)); veste(p, PECADO, x.qual); const s = k.e(p); s.fim = x.dura ? agora() + x.dura * 20 : 0; if (x.enche !== false) s.v = E.max;
      peca(d, "pilar", l, { escala: 1.3, vida: 1.3, cor: COR[cor][0] }); peca(d, "impacto", l, { escala: 1.3, vida: 0.9, cor: COR[cor][0] }); part(d, "clarao", c, cor, 1, 4); part(d, "explode", c, cor, 60, 2.6); part(d, "anel", l, cor, 1, 7);
      som(d, "item.trident.thunder", l, 0.9, 1); som(d, "random.levelup", l, 0.6, 0.7); aviso(p, "§l" + x.nome + "!"); tentar(() => x.entra?.(p));
    });
  };
  k.sai = (p, cansou) => {
    const x = k.forma(p); k.e(p).fim = 0; veste(p, PECADO, 0); tentar(() => x?.sai?.(p, cansou)); part(p.dimension, "fumaca", peito(p), f.cor, 16, 0.9); som(p.dimension, "beacon.deactivate", p.location, 1, 0.9); aviso(p, "§7" + (x?.nome ?? "Forma") + " se desfez");
  };

  // ---------- energia ----------
  const barra = (p) => { const s = k.e(p), q = Math.round(s.v / E.max * 20), m = f.poderes[s.sel], cd = recarga(p, f.id + s.sel); return `${E.cor}${m.nome}${cd ? ` §8${segundos(cd)}s` : ""}  §8[${E.cor}${"|".repeat(q)}§8${"|".repeat(20 - q)}] §f${Math.floor(s.v)}${s.fim ? ` §e${segundos(Math.max(0, s.fim - agora()))}s` : ""}`; };
  cada(10, () => {
    for (const p of jogadores()) {
      const s = k.e(p), on = k.ativo(p); if (on || s.v < E.max) k.enche(p, E.regen / 2); if (!on) continue;
      if (s.fim && agora() >= s.fim) k.sai(p, true); else if (!s.fim && k.forma(p)?.dura) s.fim = agora() + k.forma(p).dura * 20;      // voltou ao mundo já transformado
      tentar(() => f.passivo?.(p)); if (mao(p)?.typeId === f.arma.id && !est(p).canta && !preso(p) && (est(p).quieto ?? 0) < agora()) aviso(p, barra(p));
    }
  });

  // ---------- painéis ----------
  const topo = (p) => `${E.nome}: ${E.cor}${Math.floor(k.e(p).v)}/${E.max}§r${f.topo ? "\n" + tentar(() => f.topo(p), "") : ""}`;
  const linha = (p, id, m, sel) => ({ t: `§l${m.nome}${sel ? " §2(na arma)" : ""}§r\n§8${recarga(p, f.id + id) ? `recarrega em ${segundos(recarga(p, f.id + id))}s` : m.desc} · ${custo(p, m)}`, i: I(`${f.id}_${id}`) });
  const escolhe = (p) => menu(p, f.arma.nome, topo(p) + "\nEscolha o poder da arma. Depois é só usar o item.", Object.entries(f.poderes).map(([id, m]) => ({ ...linha(p, id, m, k.e(p).sel === id), f() { k.e(p).sel = id; p.setDynamicProperty(N + "sel_" + f.id, id); som(p.dimension, "random.orb", p.location, 0.6, 0.8); part(p.dimension, "runa", p.location, f.cor, 12, 0.9); aviso(p, `${E.cor}${m.nome} §7pronto`); } })));
  const tudo = (p) => menu(p, f.titulo, topo(p) + "\nOs poderes daqui saem na hora.", [
    ...(tentar(() => f.extras?.(p), []) ?? []),
    ...(f.formas ?? []).map((x) => ({ t: `§l${x.nome}${k.qual(p) === x.qual ? " §2(ativa)" : ""}§r\n§8${recarga(p, f.id + "_f_" + x.id) && k.qual(p) !== x.qual ? `recarrega em ${segundos(recarga(p, f.id + "_f_" + x.id))}s` : x.desc}`, i: I(f.vestes[x.qual].slice(5)), f: () => k.entra(p, x) })),
    ...Object.entries(f.poderes).map(([id, m]) => ({ ...linha(p, id, m), f: () => { k.usa(p, id); } })),
    ...botoes(p, f.id),
    { t: `§lEsquiva: ${ligada(p) ? `§2ligada (${chance()}%)` : "§4desligada"}§r\n§8Toque para trocar`, i: I("m_esquiva"), f: () => aviso(p, alterna(p) ? "§aEsquiva ligada" : "§7Esquiva desligada") },
  ]);
  registraRoupas(f.id, f.roupas ?? []);
  const PECADO = registrar({
    id: f.id, nome: f.nome, cor: f.cor, circulo: f.circulo, vestes: f.vestes, vesteNome: f.vesteNome, vesteLore: ["§7Item permanente", "§7Agachar 2x sem a arma: poderes, formas e roupas"], titulo: f.titulo, subtitulo: f.subtitulo, ensina: f.ensina,
    controle: { id: f.arma.id, nome: f.arma.nome, lore: ["§7Usar: solta o poder escolhido", "§7Agachar 2x: escolhe o poder"] }, painelControle: escolhe, painelGeral: tudo, herdou: f.herdou, chanceEsquiva: f.chanceEsquiva,
    aoDesbloquear(p) { estreia(p, f.id); f.aoDesbloquear?.(p); }, aoVestir: f.aoVestir,
    aoTirar(p) { const s = k.e(p); s.fim = 0; tentar(() => f.aoTirar?.(p)); },
    aoEsquivar(p, lado) { part(p.dimension, "explode", peito(p), f.cor, 16, 0.7); tentar(() => f.aoEsquivar?.(p, lado)); },
  });
  k.pecado = PECADO; return k;
}
