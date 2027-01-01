// Peças que o mod inteiro usa: conta com posições, partículas, som, dano, terreno, câmera e tarefas por tick.
import { world, system, MolangVariableMap } from '@minecraft/server';
import { NS } from './config.js';
import { FILMS } from './cams.js';

export const sorte = (a) => (Math.random() * 2 - 1) * a;
export const sobe = (l, y) => ({ x: l.x, y: l.y + y, z: l.z });
export const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const longe = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const chao = (l) => ({ x: Math.floor(l.x), y: Math.floor(l.y), z: Math.floor(l.z) });
export const volta = (c, r, a, y = 0) => ({ x: c.x + Math.cos(a) * r, y: c.y + y, z: c.z + Math.sin(a) * r });
// frente, esquerda e cima de quem olha com essa rotação
export function eixos(yaw, pitch = 0) {
  const a = (yaw * Math.PI) / 180, b = (pitch * Math.PI) / 180, c = Math.cos(b), s = Math.sin(b);
  return { f: { x: -Math.sin(a) * c, y: -s, z: Math.cos(a) * c }, l: { x: Math.cos(a), y: 0, z: Math.sin(a) }, u: { x: -Math.sin(a) * s, y: c, z: Math.cos(a) * s } };
}
export const ponto = (o, e, x, y, z) => soma(soma(soma(o, e.l, x), e.u, y), e.f, z);

export const vida = (e) => e.getComponent('minecraft:health');
export const vivo = (e) => { try { return e.isValid() && vida(e).currentValue > 0; } catch { return false; } };
export const dedos = (p) => { try { return p.getDynamicProperty('dedos') ?? 0; } catch { return 0; } };
export const naForma = (p) => { try { return !!p.getDynamicProperty('forma'); } catch { return false; } };
export const forca = (p) => (1 + 0.15 * dedos(p)) * (naForma(p) ? 2.5 : 1);

const PADRAO = { terreno: true, itens: false, leve: false };
export const ajuste = (k) => world.getDynamicProperty(`${NS}:${k}`) ?? PADRAO[k];
export const troca = (k) => { const v = !ajuste(k); world.setDynamicProperty(`${NS}:${k}`, v); return v; };

export const depois = (t, f) => system.runTimeout(() => { try { f(); } catch (e) { console.warn(`[Sukuna NJ] ${e}`); } }, Math.max(1, Math.round(t)));
export const seVivo = (p, t, f) => depois(t, () => { if (vivo(p)) f(); });

const VARS = { size: 2, radius: 3, power: 5, r: 1, g: 0.1, b: 0.1, roll: 0 };
export function P(dim, id, l, vars) {
  try {
    const m = new MolangVariableMap(), v = { ...VARS, ...vars };
    for (const k in v) m.setFloat(k, v[k]);
    dim.spawnParticle(id.includes(':') ? id : `${NS}:${id}`, l, m);
  } catch { }
}
// um corte no ar: a lâmina branca e, nos golpes que importam, o rastro vermelho por trás
export function lamina(dim, c, size = 2.4, roll = 0, forte = true) {
  P(dim, 'lamina', c, { size, roll });
  if (forte) { P(dim, 'lamina_rubra', c, { size: size * 1.25, roll: roll + 6 }); P(dim, 'fagulha', c, { size: 0.6 }); }
}
// liga dois pontos com eletricidade
export function liga(dim, a, b, id = 'raio') {
  const n = Math.min(14, Math.max(2, Math.ceil(longe(a, b) / 1.3)));
  for (let k = 0; k <= n; k++) P(dim, id, { x: a.x + ((b.x - a.x) * k) / n + sorte(0.3), y: a.y + ((b.y - a.y) * k) / n + sorte(0.3), z: a.z + ((b.z - a.z) * k) / n + sorte(0.3) }, { size: 0.9 });
}
export const som = (dim, id, l, volume = 1, pitch = 1) => { try { dim.playSound(id.includes('.') ? id : `${NS}.${id}`, l, { volume, pitch }); } catch { } };
export const comando = (p, c) => { try { p.runCommand(c); } catch { } };
export const efeito = (e, id, t, amplifier = 0) => { try { e.addEffect(id, t, { amplifier, showParticles: false }); } catch { } };
export const titulo = (p, t, subtitle = '', stayDuration = 24) => { try { p.onScreenDisplay.setTitle(t, { subtitle, fadeInDuration: 2, stayDuration, fadeOutDuration: 10 }); } catch { } };
const AVISO = new Map();
export const avisa = (p, t, ticks = 26) => { AVISO.set(p.id, system.currentTick + ticks); try { p.onScreenDisplay.setActionBar(t); } catch { } };
export const avisando = (p) => (AVISO.get(p.id) ?? 0) > system.currentTick;
export function treme(dim, l, f = 0.4, seg = 0.4, raio = 32) {
  for (const o of dim.getPlayers({ location: l, maxDistance: raio })) if (!o.getDynamicProperty('sem_tremor')) comando(o, `camerashake add @s ${(f * (1 - longe(o.location, l) / (raio * 1.4))).toFixed(2)} ${seg} positional`);
}

// ------------------------------------------------------------------ alvos e dano
const manso = (e) => { try { return !!e.getComponent('minecraft:is_tamed'); } catch { return false; } };
export function criaturas(dim, onde, p) {
  let l = [];
  try { l = dim.getEntities({ ...onde, excludeFamilies: ['inanimate'], excludeTypes: ['minecraft:item', 'minecraft:xp_orb'] }); } catch { }
  return l.filter((e) => e.id !== p?.id && !e.typeId.startsWith(`${NS}:`) && vivo(e) && !manso(e) && !(e.typeId === 'minecraft:player' && (world.gameRules.pvp === false || /creative|spectator/i.test(String(e.getGameMode())))));
}
// O jogo ignora golpes seguidos por meio segundo. Aqui o que chega nesse meio tempo é somado e cai junto logo depois.
const PEND = new Map();
export const ganchos = {};  // acertou(p, alvo, poder, dano): sentença e eco dos quatro braços
export function dano(p, e, n, poder, cause = 'entityAttack') {
  if (!vivo(e) || !vivo(p)) return false;
  const v = n * forca(p), t = system.currentTick, bate = (x) => { try { return e.applyDamage(x, { cause, damagingEntity: p }); } catch { return false; } };
  const q = PEND.get(e.id);
  if (q && t < q.t) {
    if (!q.soma) depois(q.t - t, () => { const x = q.soma; q.soma = 0; q.t = system.currentTick + 11; if (vivo(e) && p.isValid()) bate(x); });
    q.soma += v;
  } else {
    if (!bate(v)) return false;
    PEND.set(e.id, { t: t + 11, soma: 0 });
  }
  ganchos.acertou?.(p, e, poder, n);
  return true;
}
system.runInterval(() => { const t = system.currentTick; for (const [k, q] of PEND) if (!q.soma && t > q.t + 20) PEND.delete(k); }, 200);
export function empurra(e, de, h, v = 0.3) {
  const x = e.location.x - de.x, z = e.location.z - de.z, n = Math.hypot(x, z) || 1;
  try { e.applyKnockback(x / n, z / n, h, v); } catch { try { e.applyImpulse({ x: (x / n) * h * 0.4, y: v, z: (z / n) * h * 0.4 }); } catch { } }
}
export function area(p, c, raio, n, poder, lanca = 0, fora) {
  const l = criaturas(p.dimension, { location: c, maxDistance: raio }, p).filter((e) => !fora?.has(e.id));
  for (const e of l) { fora?.add(e.id); if (dano(p, e, n, poder) && lanca) empurra(e, c, lanca, Math.min(0.9, 0.2 + lanca * 0.15)); }
  return l;
}
// quem está na mira; sem ninguém na mira, o mais perto na frente
export function mira(p, alcance, perto = 5) {
  const ok = new Set(criaturas(p.dimension, { location: p.location, maxDistance: alcance + 4 }, p).map((e) => e.id));
  try { for (const h of p.getEntitiesFromViewDirection({ maxDistance: alcance }).sort((a, b) => a.distance - b.distance)) if (ok.has(h.entity.id)) return h.entity; } catch { }
  const v = p.getViewDirection(), l = p.location;
  return criaturas(p.dimension, { location: l, maxDistance: perto }, p).filter((e) => (e.location.x - l.x) * v.x + (e.location.z - l.z) * v.z > 0).sort((a, b) => longe(a.location, l) - longe(b.location, l))[0];
}
export function destino(p, alcance) {
  try { const b = p.getBlockFromViewDirection({ maxDistance: alcance }); if (b) return soma(b.block.location, { x: 0.5, y: 1, z: 0.5 }); } catch { }
  return soma(p.getHeadLocation(), p.getViewDirection(), alcance);
}

// ------------------------------------------------------------------ terreno
const POUPA = /bedrock|barrier|command_block|structure|jigsaw|portal|gateway|reinforced_deepslate|spawner|vault|chest|barrel|hopper|shulker|border|allow|deny/;
export const solido = (dim, l) => { try { const b = dim.getBlock(l); return !!b && !b.isAir && !b.isLiquid && !/fire|grass$|flower|vine|snow_layer/.test(b.typeId); } catch { return false; } };
const FILA = [];
export function quebra(dim, pontos) {
  if (!ajuste('terreno')) return;
  for (const l of pontos) if (FILA.length < 9000) FILA.push([dim, chao(l)]);
}
export function incendeia(dim, l, cima = 3, baixo = 4) {
  if (!ajuste('terreno')) return;
  for (let y = cima; y >= -baixo; y--) {
    const a = chao(sobe(l, y));
    if (!solido(dim, sobe(a, -1))) continue;
    try { const b = dim.getBlock(a); if (b?.isAir) b.setType('minecraft:fire'); } catch { }
    return;
  }
}
// ------------------------------------------------------------------ tarefas que rodam a cada tick
export const FX = [];
system.runInterval(() => {
  for (let n = ajuste('leve') ? 60 : 170; n > 0 && FILA.length; n--) {
    const [dim, l] = FILA.shift();
    try {
      const b = dim.getBlock(l);
      if (!b || b.isAir || b.isLiquid || POUPA.test(b.typeId)) { n += 0.75; continue; }
      if (ajuste('itens')) dim.runCommand(`setblock ${l.x} ${l.y} ${l.z} air destroy`); else b.setType('minecraft:air');
    } catch { }
  }
  for (let k = FX.length - 1; k >= 0; k--) {
    let segue = false;
    try { segue = FX[k].tick(); } catch (e) { console.warn(`[Sukuna NJ] ${e}`); }
    if (!segue) FX.splice(k, 1);
  }
}, 1);

// ------------------------------------------------------------------ modelos 3D de efeito (lâmina, flecha, trono, céu)
const VIVAS = new Set();
export function modelo(dim, tipo, l, props = {}) {
  try {
    const e = dim.spawnEntity(`${NS}:${tipo}`, l);
    VIVAS.add(e.id);
    for (const k in props) e.setProperty(`${NS}:${k}`, props[k]);
    return e;
  } catch { return undefined; }
}
export const some = (e) => { try { VIVAS.delete(e.id); e.remove(); } catch { } };
system.runInterval(() => {  // sobra de quando o mundo fechou no meio de um efeito
  for (const d of new Set(world.getAllPlayers().map((p) => p.dimension))) for (const t of ['lamina', 'flecha', 'trono', 'ceu']) for (const e of d.getEntities({ type: `${NS}:${t}` })) if (!VIVAS.has(e.id)) try { e.remove(); } catch { }
}, 100);
// faz um modelo voar em linha reta; passo(at, distância) devolve false para parar
export function voa(p, { tipo, o, d, vel, alcance, props, passo, fim }) {
  const yaw = (Math.atan2(-d.x, d.z) * 180) / Math.PI, pitch = (-Math.asin(Math.max(-1, Math.min(1, d.y))) * 180) / Math.PI, dim = p.dimension;
  const e = modelo(dim, tipo, o, { giro: yaw, queda: pitch, ...props });
  let t = 0;
  FX.push({ tick() {
    t += vel;
    const at = soma(o, d, t);
    try { e?.teleport(at); } catch { }
    if (passo(at, t) === false || t >= alcance) { some(e); fim?.(at, t); return false; }
    return true;
  } });
}

// ------------------------------------------------------------------ câmera de cinema
const FILME = new Map();
export const filmando = (p) => FILME.has(p.id);
export function corta(p) { if (FILME.delete(p.id)) { try { p.camera.clear(); } catch { } } }
const poe = (p, location, rotation, t) => { try { p.camera.setCamera('minecraft:free', { location, rotation, ...(t ? { easeOptions: { easeTime: t, easeType: 'Linear' } } : {}) }); } catch { } };
// devolve true se a cena vai passar. Com outro jogador por perto não passa, para ninguém apanhar sem ver.
export function filma(p, nome, obrigada = false) {
  if (!obrigada && (p.getDynamicProperty('sem_camera') || p.dimension.getPlayers({ location: p.location, maxDistance: 32 }).some((o) => o.id !== p.id))) return false;
  const r = p.getRotation(), olhos = nome === 'flecha', e = eixos(r.y, olhos ? r.x : 0), base = olhos ? p.getHeadLocation() : { ...p.location }, { len, steps } = FILMS[nome], t0 = system.currentTick, selo = {};
  let k = 0;
  FILME.set(p.id, selo);
  FX.push({ tick() {
    if (FILME.get(p.id) !== selo) return false;
    const t = system.currentTick - t0;
    if (!vivo(p) || t > len || (!obrigada && t > 12 && p.isSneaking)) { corta(p); return false; }
    if (!selo.livre) while (k < steps.length && steps[k][0] <= t) {
      const [, q, ease] = steps[k++];
      poe(p, ponto(base, e, q.x, q.y, q.z), { x: Math.max(-89, Math.min(89, q.rx + (olhos ? r.x : 0))), y: r.y + q.ry }, ease);
    }
    return true;
  } });
  return true;
}
// plano montado na hora: a câmera larga o trilho e olha o impacto de longe
export function plano(p, de, para, t = 0) {
  const s = FILME.get(p.id);
  if (!s) return;
  s.livre = true;
  const x = para.x - de.x, y = para.y - de.y, z = para.z - de.z;
  poe(p, de, { x: (-Math.atan2(y, Math.hypot(x, z)) * 180) / Math.PI, y: (Math.atan2(-x, z) * 180) / Math.PI }, t);
}
world.afterEvents.playerLeave.subscribe(({ playerId }) => { FILME.delete(playerId); AVISO.delete(playerId); });
