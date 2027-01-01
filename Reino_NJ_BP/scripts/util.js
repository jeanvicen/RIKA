import { system, world } from "@minecraft/server";

export const agora = () => system.currentTick;
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const distH = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const piso = (p) => ({ x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z) });
export const mais = (p, x, y, z) => ({ x: p.x + x, y: p.y + y, z: p.z + z });
export const chave = (p) => `${p.x},${p.y},${p.z}`;
export const sorteia = (l) => l[Math.floor(Math.random() * l.length)];

/* Entidades e blocos somem a qualquer momento (chunk descarregado, morte). Isso é normal aqui e não pode derrubar o cérebro.
   Erro que não seja desses aparece no log, no máximo uma vez a cada 10 s por lugar. */
const avisado = new Map(), NORMAL = /Invalid|Unloaded|OutOfWorld|LocationOut/;
export function tentar(fn, senao, onde = "") {
  try { return fn(); } catch (e) {
    if (!NORMAL.test(String(e?.name) + String(e))) {
      const k = onde + e; if ((avisado.get(k) ?? -999) < agora() - 200) { avisado.set(k, agora()); console.warn(`[Reino] ${onde} ${e}\n${e?.stack ?? ""}`); }
    }
    return senao;
  }
}

export const som = (dim, id, pos, volume = 1, pitch = 1) => tentar(() => dim.playSound(id, pos, { volume, pitch }), undefined, "som");

/* Jogadores que contam como alvo. Lido uma vez por tick, não uma vez por mob. */
let cache = [], cacheTick = -1;
export function jogadores() {
  if (cacheTick === agora()) return cache;
  cacheTick = agora(); cache = [];
  for (const p of world.getAllPlayers()) tentar(() => {
    const modo = p.getGameMode();
    cache.push({ p, id: p.id, pos: p.location, dim: p.dimension.id, alvo: (modo === "Survival" || modo === "Adventure") && (p.getComponent("minecraft:health")?.currentValue ?? 0) > 0 });
  });
  return cache;
}
export function maisPerto(pos, dim, soAlvo = false) {
  let melhor, d = Infinity;
  for (const j of jogadores()) { if (j.dim !== dim || (soAlvo && !j.alvo)) continue; const q = dist(j.pos, pos); if (q < d) { d = q; melhor = j; } }
  return { j: melhor, d };
}
