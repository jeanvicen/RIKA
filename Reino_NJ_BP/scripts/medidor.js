// O medidor de travamento: sobe a quantidade de mobs por degraus e mede o jogo de verdade, no aparelho de verdade.
import { world, system } from "@minecraft/server";
import { NS, ZUMBI, cfg, salva } from "./config.js";
import { agora, jogadores, tentar } from "./util.js";
import { vivos, naFila } from "./corpo.js";
import { conta, limpa, cerca, ligaCerebro, seguraFrota } from "./cerebro.js";
import { avisa } from "./ruido.js";

const DEGRAUS = [0, 12, 24, 36, 48], ACOMODA = 100, MEDE = 240;
let t = null, antes = 0;
export const medindo = () => !!t;
const pct = (l, p) => l[Math.min(l.length - 1, Math.floor(l.length * p))] ?? 0;

export function comecaTeste(p, fim, degraus = DEGRAUS) {
  if (t) return false;
  limpa(); seguraFrota(true); ligaCerebro(true);
  t = { jid: p.id, fim, fases: [...degraus.map((n) => ({ n, cerebro: true })), { n: degraus.at(-1), cerebro: false }], i: -1, ate: 0, medindo: false, limite: cfg.limite, hora: world.getTimeOfDay(), res: [] };
  cfg.limite = 64; world.setTimeOfDay(18000); return true;
}
/* ninguém morre no meio da medição */
world.beforeEvents.entityHurt.subscribe((e) => { if (t && e.hurtEntity.typeId === "minecraft:player" && e.damageSource.damagingEntity?.typeId === ZUMBI) e.cancel = true; });

function prox(p) {
  t.i++; const f = t.fases[t.i];
  if (!f) return termina(p);
  ligaCerebro(f.cerebro); t.medindo = false; t.ate = agora() + ACOMODA; t.gaps = [];
  avisa(p, `§6Medindo ${t.i + 1}/${t.fases.length}: §f${f.n} mobs${f.cerebro ? "" : " sem cérebro"}`, 360);
}
function repoe(p, n) {
  const j = jogadores().find((x) => x.id === p.id); if (!j) return;
  for (let k = 0; k < 4; k++) { const falta = n - vivos.size - naFila(); if (falta <= 0) return; cerca(j, Math.min(6, falta), 10, 24, true); }
}

export function passoTeste() {
  const h = Date.now(), gap = antes ? h - antes : 50; antes = h; if (!t) return;
  const p = world.getAllPlayers().find((x) => x.id === t.jid); if (!p) return cancela();
  if (t.i < 0) return prox(p);
  const f = t.fases[t.i];
  if (agora() % 20 === 0 && !t.medindo && agora() < t.ate - 30) repoe(p, f.n);
  if (!t.medindo) { if (agora() >= t.ate) { t.medindo = true; t.ate = agora() + MEDE; t.ini = h; Object.assign(conta, { ms: 0, pensou: 0, raios: 0, obras: 0, estouros: 0 }); } return; }
  t.gaps.push(gap);
  if (agora() < t.ate) return;
  const g = t.gaps.sort((a, b) => a - b), n = g.length;
  t.res.push({ pedido: f.n, mobs: vivos.size, cerebro: f.cerebro, tps: Math.min(20, (n * 1000) / Math.max(1, h - t.ini)), p95: pct(g, 0.95), pior: g[n - 1], ms: conta.ms / n, raios: (conta.raios * 20) / n, obras: conta.obras, estouros: conta.estouros });
  prox(p);
}
function arruma() { cfg.limite = t.limite; tentar(() => world.setTimeOfDay(t.hora)); ligaCerebro(true); seguraFrota(false); limpa(); }
export function cancela() { if (!t) return; arruma(); t = null; }

/* liso = 19 ou mais ticks por segundo e quase nenhum engasgo */
export const liso = (r) => r.tps >= 19 && r.p95 <= 75;
function termina(p) {
  const res = t.res, fim = t.fim; arruma(); t = null;
  let bom = 8; for (const r of res) { if (!r.cerebro) break; if (!liso(r)) break; bom = Math.max(bom, r.mobs); }
  cfg.limite = Math.max(8, Math.min(48, bom)); salva();
  tentar(() => world.setDynamicProperty(NS + "medida", JSON.stringify(res)));
  fim(p, res, cfg.limite);
}
const num = (x, c = 1) => x.toFixed(c).replace(".", ",");
export function relatorio(res, limite, p) {
  const i = tentar(() => p.clientSystemInfo), L = [`§7Aparelho: §f${i?.platformType ?? "?"}§7, memória nível §f${i?.memoryTier ?? "?"}`, ""];
  for (const r of res) L.push(`${liso(r) ? "§a" : r.tps >= 16 ? "§e" : "§c"}${r.mobs} mobs${r.cerebro ? "" : " sem cérebro"}§r: §f${num(r.tps)} TPS`, `§7  engasgo ${r.p95} ms, pior ${r.pior} ms, cérebro ${num(r.ms, 2)} ms, obras ${r.obras}`);
  L.push("", `§6Limite recomendado: §f${limite} mobs§7 (já aplicado)`, "", "§720 TPS é o jogo cheio. Isto não mede os quadros por segundo: repare se a tela engasgou e me conte."); return L.join("\n");
}
