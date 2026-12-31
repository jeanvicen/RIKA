// Gigante: o corpo do jogador cresce de verdade (modelo e caixa de colisão), passo a passo. Anda por cima do terreno, atravessa parede, soca e minera em blocão.
import { world, system, EntitySwingSource } from "@minecraft/server";
import { N, tentar, cada, agora, est, jogadores, ef, treme, ladoDe, solido, soma, ponto, aviso, fala, podeAgir, mao } from "./base.js";
import { part, som, peca, gesto, paraGesto } from "./efeitos.js";
import { portao, fere, emVolta, empurra, depois } from "./combate.js";
import { minera, caixa, destrocos } from "./estrago.js";
import { impacto, tremeTodos } from "./golpes.js";

export const PASSOS = 35, COLOSSO = 35, GOLEM = 2, CHEIO = 16, MEDIO = 8;        // degraus de 0,25: de 1x a 9,75x (17,5 blocos = 6 Iron Golems de 2,9). O degrau GOLEM tem a altura exata de um
const fator = (n) => (n === GOLEM ? 2.9 / 1.8 : 1 + n * 0.25);
const g = (p) => (est(p).gig ??= { n: Math.max(0, tentar(() => p.getDynamicProperty(N + "tamanho")) ?? 0), alvo: 0, novo: true });
export const degrau = (p) => g(p).n;
export const escala = (p) => fator(g(p).n);
export const gigante = (p) => g(p).n >= 4;
const poe = (p, n) => { p.triggerEvent(`nj7p:tamanho_${n}`); g(p).n = n; };
const camera = (p, liga) => tentar(() => { const s = g(p), quer = liga && p.getDynamicProperty(N + "sem_camera") !== true ? (s.n >= 22 ? "nj7p:colosso" : s.n >= 12 ? "nj7p:gigante" : s.n >= 4 ? "nj7p:medio" : undefined) : undefined; if (quer === s.cam) return; s.cam = quer; if (quer) p.camera.setCamera(quer); else p.camera.clear(); });
export const trocaCamera = (p) => { const tinha = p.getDynamicProperty(N + "sem_camera") === true; p.setDynamicProperty(N + "sem_camera", tinha ? undefined : true); g(p).cam = undefined; if (!tinha) tentar(() => p.camera.clear()); camera(p, true); return tinha; };
export const cameraLigada = (p) => p.getDynamicProperty(N + "sem_camera") !== true;

/** cresce ou encolhe até o degrau pedido, com pose, poeira e o corpo abrindo espaço */
export function muda(p, alvo, cor = "terra") {
  alvo = Math.max(0, Math.min(PASSOS, alvo));
  const s = g(p); if (s.mudando || s.n === alvo) return false; levanta(p); const sobe = alvo > s.n, d = p.dimension;
  if (tentar(() => { p.triggerEvent(`nj7p:tamanho_${s.n}`); return true; }, false) !== true) { fala(p, "§c[7 Pecados NJ] §fOutro mod está controlando o corpo do jogador, então o gigante não funciona. Ponha o 7 Pecados NJ em cima dele na lista de pacotes."); return false; }
  s.mudando = true; s.alvo = alvo; gesto(p, sobe ? "cresce" : "encolhe", 0.3); p.setDynamicProperty(N + "tamanho", alvo);
  peca(d, "circulo", p.location, { escala: sobe ? 3.2 : 2, vida: 2.8, cor: 8 }); part(d, "suga", { ...p.location, y: p.location.y + 1.2 }, cor, 60, sobe ? 5 : 3); som(d, "mob.warden.sonic_charge", p.location, 1.3, sobe ? 0.6 : 1.4); som(d, "beacon.power", p.location, 1, sobe ? 0.6 : 1.5);
  let t = 0; const h = system.runInterval(() => {
    if (!tentar(() => p.isValid, false)) return system.clearRun(h); if (++t < 9 || t % 2) return;
    if (s.n === alvo || tentar(() => p.getComponent("minecraft:health").currentValue <= 0, true)) { system.clearRun(h); s.mudando = false; fim(); return; }
    const falta = Math.abs(alvo - s.n), k = falta > 14 ? 2 : 1; tentar(() => poe(p, s.n + (sobe ? k : -k))); const l = p.location, e = escala(p);
    if (sobe && s.n % 2 === 0) { const w = 0.3 * e; caixa(d, { x: l.x - w, y: l.y + 0.1, z: l.z - w }, { x: l.x + w, y: l.y + 1.8 * e, z: l.z + w }); }
    part(d, "sobe", l, cor, 8, 0.5 * e); part(d, "fumaca", { ...l, y: l.y + 0.3 }, "terra", 5, 0.5 * e); part(d, "anel", { ...l, y: l.y + e * 0.9 }, cor, 1, e * 0.9); som(d, "block.beehive.work", l, 0.7, sobe ? 1.4 - s.n * 0.05 : 0.7 + (16 - s.n) * 0.05); tremeTodos(d, l, 0.12, 0.2, 20);
  }, 1);
  const fim = () => { camera(p, true); const l = p.location; if (sobe) { impacto(p, l, { raio: Math.min(9, 3 + alvo * 0.25), dano: 5, cor: "terra", cratera: 0, forca: 1.4 }); destrocos(d, l, 1 + alvo * 0.06); som(d, "mob.ravager.roar", l, 1.4, 0.6); aviso(p, "§6Gigante! §7Andar atropela, agachar é passo leve, socar quebra em blocão"); } else { part(d, "clarao", { ...l, y: l.y + 1 }, cor, 1, 2.4); part(d, "explode", { ...l, y: l.y + 1 }, cor, 40, 1.8); aviso(p, "§7Tamanho normal de novo"); } };
  return true;
}
/** volta ao normal na hora (trocou de Pecado, morreu) */
export function normal(p) { const s = g(p); s.mudando = false; p.setDynamicProperty(N + "tamanho", undefined); passada(p, undefined); if (s.n) tentar(() => poe(p, 0)); s.n = 0; camera(p, false); levanta(p); }

/** muda de tamanho em poucos ticks e sem cerimônia (Zênite inchando de músculo) */
export function incha(p, alvo) {
  const s = g(p); if (s.mudando || s.n === alvo) return; if (tentar(() => { p.triggerEvent(`nj7p:tamanho_${s.n}`); return true; }, false) !== true) return;
  s.mudando = true; p.setDynamicProperty(N + "tamanho", alvo || undefined);
  const h = system.runInterval(() => { if (!tentar(() => p.isValid, false) || !s.mudando) return system.clearRun(h); if (s.n === alvo) { system.clearRun(h); s.mudando = false; camera(p, true); return; } tentar(() => poe(p, s.n + Math.sign(alvo - s.n))); }, 3);
}
// passada: o gigante tem andar, correr e respirar próprios, no ritmo dos passos que tremem o chão
const RITMO = { anda: 7, corre: 4.5 };
function passada(p, qual) {
  const s = g(p); if (s.passada === qual) return; s.passada = qual; s.pe = 0;
  if (!qual) return paraGesto(p, "nj7p_gig");
  gesto(p, "gig_" + qual, 0.35, "nj7p_gig");
}

// ---------- sentar e levantar ----------
export const sentado = (p) => !!est(p).senta;
export function senta(p) {
  if (sentado(p)) return levanta(p); est(p).senta = { l: { ...p.location }, t: agora() }; gesto(p, "senta", 0.4, "nj7p_senta");
  if (gigante(p)) depois(9, p, () => { const l = p.location; part(p.dimension, "fumaca", l, "terra", 24, escala(p) * 0.6); som(p.dimension, "mace.heavy_smash_ground", l, 1, 0.6); tremeTodos(p.dimension, l, 0.35, 0.4); }); aviso(p, "§7Sentou — ande ou pule para levantar");
}
export function levanta(p) { if (!est(p).senta) return; est(p).senta = undefined; paraGesto(p, "nj7p_senta"); gesto(p, "levanta", 0.25); }

// ---------- o corpo gigante no mundo ----------
const PLANTA = /leaves|log|wood|vine|flower|sapling|grass$|_grass|fern|bush|bamboo|cactus|melon|pumpkin|snow_layer|azalea|kelp|sugar|wheat|carrot|potato|beetroot|cane|fence|glass|torch|lantern|cobweb|mushroom|wool|carpet/;
const mov = (p) => tentar(() => p.inputInfo.getMovementVector(), { x: 0, y: 0 });
cada(2, () => {
  for (const p of jogadores()) {
    const s = g(p);
    if (s.novo) { s.novo = false; s.alvo = s.n; if (s.n) { tentar(() => poe(p, s.n)); camera(p, true); } }
    const st = est(p).senta, m = mov(p), anda = Math.hypot(m.x, m.y) > 0.15 || (globalThis.andaGigante?.[p.name] ?? false);
    if (st && agora() - st.t > 12 && (anda || p.isJumping || p.isSneaking)) levanta(p);
    if (s.n < 4) { if (s.passada) passada(p, undefined); continue; } const e = escala(p), d = p.dimension, l = p.location, w = 0.3 * e;
    if (agora() % 10 < 2) { ef(p, "resistance", 40, e >= 4 ? 2 : 1); ef(p, "strength", 40, e >= 4 ? 3 : 1); ef(p, "speed", 40, e >= 4 ? 2 : 1); ef(p, "jump_boost", 40, e >= 4 ? 2 : 1); }
    if (p.isOnGround && (s.queda ?? 0) > 3 * 1.2) impacto(p, l, { raio: Math.min(8, 2 + s.queda * 0.5), dano: 4 + s.queda, cor: "terra", cratera: Math.min(4, s.queda * 0.35), forca: 1.3 });
    s.queda = p.isOnGround ? 0 : Math.max(s.queda ?? 0, (s.topo ?? l.y) - l.y); s.topo = p.isOnGround ? l.y : Math.max(s.topo ?? l.y, l.y);
    if (!s.mudando) passada(p, st || !p.isOnGround ? "parado" : anda ? (p.isSprinting ? "corre" : "anda") : "parado");
    if (!anda || !p.isOnGround || s.mudando || !podeAgir(p)) continue;
    const a = p.getRotation().y * Math.PI / 180, mx = m.x || 0, my = m.y || (anda && !m.x ? 1 : 0), t = Math.hypot(mx, my) || 1, dx = (mx * Math.cos(a) - my * Math.sin(a)) / t, dz = (mx * Math.sin(a) + my * Math.cos(a)) / t, leve = p.isSneaking, passo = Math.floor(e * 0.5);
    // o que passa do joelho: planta sempre cai; parede só cai com passo normal
    if (!leve && agora() % 4 < 2) { const f = { x: l.x + dx * (w + 0.7), z: l.z + dz * (w + 0.7) }, B = (y, dy, fi) => caixa(d, { x: f.x - w, y: l.y + y, z: f.z - w }, { x: f.x + w, y: l.y + dy, z: f.z + w }, fi); const q = B(0.1, passo - 0.1, (id) => PLANTA.test(id)) || 0, r = B(passo + 0.1, 1.8 * e, () => true) || 0; if (r > 3) { part(d, "fumaca", { x: f.x, y: l.y + e, z: f.z }, "terra", 10, w); part(d, "caco", { x: f.x, y: l.y + e, z: f.z }, "terra", 14, 2); som(d, "random.explode", l, 0.5, 1.2); } void q; }
    // degrau: sobe até meia perna sem precisar pular
    let alto = 0; for (const o of [-w * 0.8, 0, w * 0.8]) for (let y = passo; y >= 1; y--) if (y > alto && solido(tentar(() => d.getBlock({ x: l.x + dx * (w + 0.35) - dz * o, y: l.y + y - 0.5, z: l.z + dz * (w + 0.35) + dx * o })))) alto = y;
    if (alto) tentar(() => p.applyKnockback({ x: dx * 0.55, z: dz * 0.55 }, 0.3 + alto * 0.13));
    const R = p.isSprinting ? RITMO.corre : RITMO.anda, antes = Math.floor((s.pe ?? 0) / R); s.pe = (s.pe ?? 0) + 1; if (Math.floor(s.pe / R) === antes) continue; s.lado = !s.lado; const pe = { x: l.x - dz * w * (s.lado ? 0.6 : -0.6), y: l.y + 0.05, z: l.z + dx * w * (s.lado ? 0.6 : -0.6) };
    if (leve) { som(d, "step.gravel", pe, 0.6, 0.6); continue; }
    part(d, "fumaca", pe, "terra", 6, w * 0.7); part(d, "caco", pe, "terra", 6, 1); som(d, "mob.irongolem.walk", pe, 1.2, 0.5); som(d, "random.explode", pe, 0.16, 0.5); tremeTodos(d, pe, Math.min(0.22, 0.03 * e) * (p.isSprinting ? 1.4 : 1), 0.18, 12 + e * 3); if (p.isSprinting) { part(d, "anel", pe, "terra", 1, w * 1.8); if (e >= 5) destrocos(d, pe, 0.3 + e * 0.04); } if (e >= 4) peca(d, "rachadura", pe, { escala: 0.12 * e, vida: 1.8, cor: 2 });
    for (const v of emVolta(p, l, w + 1.2)) { fere(p, v, 2 + e * 0.8); empurra(v, v.location.x - l.x, v.location.z - l.z, 0.7, 0.35); }
  }
});
// ---------- soco de gigante: alcance do corpo grande, blocão e gente voando ----------
world.afterEvents.playerSwingStart.subscribe(({ player: p, swingSource }) => tentar(() => {
  if (swingSource !== EntitySwingSource.Attack && swingSource !== EntitySwingSource.Mine) return; const s = g(p); if (s.n < 4 || s.mudando || (s.soco ?? 0) > agora() || !podeAgir(p) || sentado(p)) return; s.soco = agora() + 7;
  const e = escala(p), d = p.dimension, l = p.location, L = ladoDe(p), v = p.getViewDirection(), olho = { x: l.x + L.fx * 0.3 * e, y: l.y + 1.45 * e, z: l.z + L.fz * 0.3 * e }, longe = 2.2 * e + 3; s.braco = !s.braco; gesto(p, v.y < -0.35 ? "soco_baixo" : s.braco ? "soco_d" : "soco_e", 0.12);
  const b = tentar(() => d.getBlockFromRay(olho, v, { maxDistance: longe, includePassableBlocks: false, includeLiquidBlocks: false })), q = b ? ponto(b) : soma(olho, v, longe * 0.7);
  depois(3, p, () => {
    if (b) { const r = Math.min(3, 0.9 + e * 0.28), n = minera(p, { x: q.x + v.x * 0.5, y: q.y + v.y * 0.5, z: q.z + v.z * 0.5 }, r, mao(p)); if (n) { destrocos(d, q, 0.35 + e * 0.11); part(d, "fumaca", q, "terra", 10, r * 0.7); part(d, "caco", q, "terra", 16, 2); part(d, "onda", q, "luz", 1, r * 1.2); som(d, "random.explode", q, 0.6, 1); som(d, "dig.stone", q, 1.2, 0.6); treme(p, 0.1, 0.15); } }
    for (const x of new Set([...emVolta(p, q, 1.2 + e * 0.45), ...emVolta(p, soma(l, { x: L.fx, y: 0, z: L.fz }, e * 0.6), 0.8 + e * 0.35)])) { fere(p, x, 3 + e * 1.4); empurra(x, L.fx, L.fz, 1 + e * 0.35, 0.4 + e * 0.05); part(d, "explode", x.location, "terra", 16, 1); }
  });
}));
portao(({ vitima: p, causa }) => p.typeId === "minecraft:player" && gigante(p) && (causa === "fall" || causa === "suffocation" || causa === "contact"), 1);
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => { if (!initialSpawn) tentar(() => normal(p)); });
