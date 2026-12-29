// CHUVA DE MÍSSEIS: 48 mísseis cobrindo a área inteira, 50 de dano por impacto.
import { system } from "@minecraft/server";
import { cfg } from "./config.js";
import { NS, soma, sorteia, part, som, tremor, barra, gesto, perto, ferir, explode } from "./util.js";
import { minhas } from "./formacao.js";

export const DANO = 50, RAIO = 26, RAIO_IMPACTO = 5;
const QUEDA = 30;                               // ticks de queda (1,5 s, igual à animação)
const espera = new Map();

function chao(d, x, z, y) {
  try { const h = d.getBlockFromRay({ x, y: y + 14, z }, { x: 0, y: -1, z: 0 }, { maxDistance: 44, includePassableBlocks: false }); if (h) return h.block.location.y + 1; } catch { /* descarregado */ }
  return y;
}
export async function chuva(p) {
  const agora = system.currentTick, falta = (espera.get(p.id) ?? 0) - agora;
  if (falta > 0) { barra(p, `§cMísseis recarregando: ${Math.ceil(falta / 20)}s`); return; }
  espera.set(p.id, agora + 240);
  const d = p.dimension, c = p.location, n = cfg.misseis;
  gesto(p, "chuva"); som(d, "alarme", c, 2);
  p.onScreenDisplay.setTitle("§c§lCHUVA DE MÍSSEIS", { subtitle: "§7Olha pra cima.", fadeInDuration: 3, stayDuration: 30, fadeOutDuration: 10 });
  for (let k = 0; k < 3; k++) { part(d, "onda", soma(c, { x: 0, y: 0.15, z: 0 }), [1, 0.25, 0.15], 6 + k * 6); await system.waitTicks(5); }
  // girassol: distribuição uniforme, sem buraco na área; a ordem é embaralhada
  const pontos = [];
  for (let i = 0; i < n; i++) { const r = RAIO * Math.sqrt((i + 0.5) / n), a = i * 2.39996; pontos.push({ x: c.x + Math.cos(a) * r + sorteia(-0.8, 0.8), z: c.z + Math.sin(a) * r + sorteia(-0.8, 0.8) }); }
  for (let i = n - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pontos[i], pontos[j]] = [pontos[j], pontos[i]]; }
  som(d, "bombardeio", c, 3);
  pontos.forEach((q, i) => system.runTimeout(() => missil(p, d, { x: q.x, y: chao(d, q.x, q.z, c.y), z: q.z }, i), Math.floor(i / n * 32)));
}
function missil(dono, d, pos, i) {
  let m;
  try { m = d.spawnEntity(`${NS}:missil`, pos, { initialRotation: sorteia(-180, 180) }); minhas.add(m.id); } catch { /* fora da área carregada: ainda explode se carregar */ }
  part(d, "onda", soma(pos, { x: 0, y: 0.12, z: 0 }), [1, 0.2, 0.1], 1.6);
  if (i % 3 === 0) som(d, "missil_cai", pos, 1.6, sorteia(0.85, 1.2));
  system.runTimeout(() => {
    if (m) { minhas.delete(m.id); if (m.isValid) m.remove(); }
    explode(d, soma(pos, { x: 0, y: 0.4, z: 0 }), sorteia(4.6, 5.8), [1, 0.55, 0.18], i % 2 === 0);
    if (i % 3 === 0) tremor(d, pos, 48, 1.4, 0.5);
    for (const e of perto(d, pos, RAIO_IMPACTO, dono)) ferir(e, DANO, dono);
  }, QUEDA);
}
