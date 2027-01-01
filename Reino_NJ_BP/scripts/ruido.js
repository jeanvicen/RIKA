// Barulho: cada ação do jogador tem um nível de 0 a 100. O nível vira distância de escuta.
import { world, system, Player } from "@minecraft/server";
import { cfg } from "./config.js";
import { agora, dist, jogadores, tentar } from "./util.js";

const PASSO = 4, ALCANCE = 0.42;        // nível 100 é ouvido a 42 blocos em campo aberto
const fichas = new Map();
export const ficha = (id) => { let f = fichas.get(id); if (!f) fichas.set(id, (f = { nivel: 0, antes: null, chao: true, trilha: [], hud: "", hudTick: 0, aviso: 0 })); return f; };

/** @type {(r: any) => void} */
let ouvinte = () => {};
export const aoOuvir = (fn) => { ouvinte = fn; };
function espalha(jid, dim, pos, nivel) { tentar(() => ouvinte({ jid, dim, pos, raio: nivel * ALCANCE, tick: agora() }), undefined, "ouvir"); }

export function barulho(p, nivel, pos) {
  if (!(p instanceof Player)) return;
  tentar(() => { const f = ficha(p.id); if (p.isSneaking) nivel *= 0.6; f.nivel = Math.max(f.nivel, nivel); espalha(p.id, p.dimension.id, pos ?? p.location, nivel); }, undefined, "barulho");
}

system.runInterval(() => {
  for (const j of jogadores()) tentar(() => {
    const f = ficha(j.id), p = j.p, andou = f.antes ? dist(f.antes, j.pos) : 0, chao = p.isOnGround;
    let alvo = 0;
    if (andou > 0.12 && andou < 8) alvo = p.isSneaking ? 7 : p.isSprinting ? 52 : 24;
    if (chao && !f.chao && !p.isSneaking) alvo = Math.max(alvo, 38);
    f.antes = j.pos; f.chao = chao;
    f.nivel = Math.max(alvo, f.nivel * 0.82 - 0.5, 0);
    if (!j.alvo) return;
    if (alvo > 0 && agora() % 20 < PASSO) espalha(j.id, j.dim, j.pos, alvo);
    /* pegadas: uma a cada 2 s de caminhada, as 24 últimas */
    const u = f.trilha.at(-1);
    if (chao && (!u || (agora() - u.tick >= 40 && dist(u.pos, j.pos) > 3))) { f.trilha.push({ pos: j.pos, tick: agora(), dim: j.dim }); if (f.trilha.length > 24) f.trilha.shift(); }
  }, undefined, "ruido");
}, PASSO);

const meio = (b) => ({ x: b.location.x + 0.5, y: b.location.y + 0.5, z: b.location.z + 0.5 });
world.afterEvents.playerBreakBlock.subscribe((e) => barulho(e.player, 60, meio(e.block)));
world.afterEvents.playerPlaceBlock.subscribe((e) => barulho(e.player, 34, meio(e.block)));
world.afterEvents.blockContainerOpened.subscribe((e) => { const q = e.openSource?.entity; if (q) barulho(q, 46, meio(e.block)); });
world.afterEvents.entityHitEntity.subscribe((e) => barulho(e.damagingEntity, 70), { entityTypes: ["minecraft:player"] });
world.afterEvents.entityHurt.subscribe((e) => barulho(e.hurtEntity, 50), { entityTypes: ["minecraft:player"] });
world.afterEvents.explosion.subscribe((e) => {
  const b = e.getImpactedBlocks()[0]; const pos = b ? meio(b) : tentar(() => e.source?.location); if (!pos) return;
  let d = Infinity, perto; for (const j of jogadores()) { const q = dist(j.pos, pos); if (j.dim === e.dimension.id && q < d) { d = q; perto = j; } }
  if (perto) { if (d < 24) ficha(perto.id).nivel = 100; espalha(perto.id, e.dimension.id, pos, 150); }
});
world.afterEvents.playerLeave.subscribe((e) => { fichas.delete(e.playerId); });

/* A barra na tela. estado: 0 escondido, 1 procurando, 2 te viram */
const ESTADOS = ["§7Escondido", "§eProcurando você", "§cTe viram!"];
export function desenhaHud(estadoDe) {
  if (!cfg.hud) return;
  for (const j of jogadores()) tentar(() => {
    const f = ficha(j.id), n = Math.min(10, Math.ceil(f.nivel / 10)), cor = n > 6 ? "§c" : n > 3 ? "§e" : "§a";
    const t = `§7Barulho ${cor}${"|".repeat(n)}§8${"|".repeat(10 - n)}  ${ESTADOS[estadoDe(j.id)]}`;
    if (f.aviso > agora() || (t === f.hud && agora() - f.hudTick < 30)) return;
    f.hud = t; f.hudTick = agora(); j.p.onScreenDisplay.setActionBar(t);
  });
}
/* mensagem curta que segura a barra por alguns segundos */
export const avisa = (p, t, ticks = 60) => tentar(() => { ficha(p.id).aviso = agora() + ticks; p.onScreenDisplay.setActionBar(t); });
