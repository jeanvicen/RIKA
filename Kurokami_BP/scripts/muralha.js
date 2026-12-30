import { world, system, BlockPermutation, BlockVolume } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { cfg, NS } from './config.js';
import { depois, tente, avisar, rnd, dist, add, solido } from './util.js';
import { part, som, tremer, anim, impacto } from './efeitos.js';
import { ehNatural } from './terreno.js';
import { dizer } from './estado.js';

const CHAVE = 'kurokami:muralhas', POR_JOGADOR = 3;
/** M.f = lado do portão: 0 sul (+z), 1 oeste (-x), 2 norte (-z), 3 leste (+x) */
export const TAMANHOS = [{ r: 16, h: 13, nome: 'Média (33 blocos)' }, { r: 24, h: 16, nome: 'Grande (49 blocos)' }, { r: 36, h: 20, nome: 'Colossal (73 blocos)' }];
const B = n => 'minecraft:' + n;
const TIJOLO = B('polished_blackstone_bricks'), RACHADO = B('cracked_polished_blackstone_bricks'), LISO = B('polished_blackstone'), FRISO = B('chiseled_polished_blackstone'), ARD = B('deepslate_bricks'), TELHA = B('deepslate_tiles');
const PURPURA = B('purpur_block'), VIDRO = B('purple_stained_glass'), LUZ = B('pearlescent_froglight'), CHORO = B('crying_obsidian'), LANT = B('soul_lantern'), PONTA = B('end_rod'), AMET = B('amethyst_block'), ESC = B('ladder');
const FUND = ARD, VAO = 'vao', BARRA = 'minecraft:barrier';

/** @type {any[]|undefined} */
let ms;
const obras = new Set(), estado = new Map();
export function muralhas() { if (!ms) { try { ms = JSON.parse(String(world.getDynamicProperty(CHAVE) ?? '[]')); } catch { ms = []; } } return /** @type {any[]} */ (ms); }
function salvar() { world.setDynamicProperty(CHAVE, JSON.stringify(muralhas())); }

const mod = (a, n) => ((a % n) + n) % n;
const sorte = (a, b, c) => { const h = Math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return h - Math.floor(h); };
const parede = (a, b, c) => { const h = sorte(a, b, c); return h < .76 ? TIJOLO : h < .9 ? RACHADO : ARD; };
/** local (portão em +z) -> mundo */
export function girar(f, x, z) { return f === 0 ? [x, z] : f === 1 ? [-z, x] : f === 2 ? [-x, -z] : [z, -x]; }

/** Planta da muralha: que bloco vai em (x,y,z) locais. undefined = não mexe. */
export function planta(R, H, x, y, z) {
  const ax = Math.abs(x), az = Math.abs(z), m = Math.max(ax, az);
  // caminho e vão do portão
  if (ax <= 2 && z >= R - 5 && z <= R + 5) {
    if (y === -1) return ax === 0 ? PURPURA : ax === 2 ? FRISO : TIJOLO;
    if (y >= 0 && y <= 6) return VAO;
  }
  if (y < 0) return undefined;
  // torres redondas dos cantos
  const d = Math.hypot(ax - R, az - R), T = H + 6;
  if (d <= 4.4) {
    if (y > T) { const k = y - T, r = 4.9 - k * .62; if (r <= .35) return d < .5 ? (k === 8 ? AMET : k === 9 ? PONTA : undefined) : undefined; return d <= r ? (d > r - 1.1 || k < 1 ? TELHA : undefined) : undefined; }
    if (y === T) return d > 3.3 ? LUZ : TELHA;
    if (y === H || y === 0) return d > 3.3 ? FRISO : TIJOLO;
    if (d > 3.3) {
      const porta = y > H && y <= H + 2 && (ax < R - 2 || az < R - 2) && (ax === R || az === R);
      if (porta) return undefined;
      const reto = ax === R || az === R;
      if (reto && mod(y, 6) >= 3 && mod(y, 6) <= 4) return VIDRO;
      if (y === T - 1) return PURPURA;
      if (y === 2 || y === H - 1) return FRISO;
      return parede(x, y, z);
    }
    if (d < .5 && mod(y, 6) === 2) return LUZ;
    return undefined;
  }
  const noPortao = z > 0 && az >= ax, k = m - R, s = az >= ax ? x : z, as = Math.abs(s);
  // casa do portão: duas torres quadradas
  if (noPortao && as >= 6 && as <= 10) {
    const cx = as - 8, cz = k - 1, q = Math.max(Math.abs(cx), Math.abs(cz)), A = H + 4;
    if (q <= 2) {
      if (y > A) { const t = y - A; if (t <= 3) return q <= 3 - t ? TELHA : undefined; return q === 0 ? (t === 4 ? AMET : t === 5 ? PONTA : undefined) : undefined; }
      if (y === A) return q === 2 && (cx + cz) % 2 === 0 ? LUZ : TELHA;
      if (q < 2) return y === 0 ? TIJOLO : undefined;
      if (Math.abs(cx) === 2 && Math.abs(cz) === 2) return mod(y, 5) === 4 ? CHORO : LISO;
      if ((cx === 0 || cz === 0) && y > 3 && mod(y, 5) >= 1 && mod(y, 5) <= 3) return VIDRO;
      if (y === A - 1) return PURPURA;
      if (y === 2) return FRISO;
      return parede(x, y, z);
    }
  }
  // escada interna, dos dois lados do portão
  if (noPortao && k === -2 && as === 12 && y >= 0 && y <= H) return ESC;
  if (Math.abs(k) <= 1) {
    const perto = noPortao && as <= 5, topo = perto ? H + 3 : H;
    if (y > topo) {
      if (Math.abs(k) !== 1) return undefined;
      if (noPortao && k === -1 && as === 12) return undefined;
      if (y === topo + 1) return mod(s, 2) === 0 ? TIJOLO : undefined;
      if (y === topo + 2 && k === 1 && mod(s, 8) === 0) return LANT;
      return undefined;
    }
    if (y === topo) return TIJOLO;
    if (k === 0) return !perto && mod(s, 8) === 4 && (y === 5 || y === 7) ? LUZ : LISO;
    if (perto) return as === 5 || as === 3 ? LISO : parede(x, y, z);
    const b = mod(s, 8);
    if (b === 0) return mod(y, 5) === 3 ? CHORO : LISO;
    if ((b >= 3 && b <= 5 && y >= 5 && y <= 8) || (b === 4 && y === 9)) return VIDRO;
    if (y === H - 1) return PURPURA;
    if (y === H - 2 || y === 2) return FRISO;
    if (y === 0) return ARD;
    return parede(x, y, z);
  }
  // contrafortes por fora
  if (k === 2 && mod(s, 8) === 0 && !(noPortao && as <= 11) && as < R - 4) return y <= H - 3 ? (y < 2 ? FRISO : LISO) : y === H - 2 ? LUZ : undefined;
  return undefined;
}
function colunas(R) {
  const out = [], L = R + 6;
  for (let x = -L; x <= L; x++) for (let z = -L; z <= L; z++) {
    const m = Math.max(Math.abs(x), Math.abs(z));
    if ((m >= R - 2 && m <= R + 5) || (Math.abs(x) <= 2 && z >= R - 5 && z <= R + 5)) out.push([x, z]);
  }
  return out;
}
const comBase = (R, H, x, z) => { const t = planta(R, H, x, 0, z); return t && t !== VAO && t !== ESC; };

async function area(M) {
  const T = world.tickingAreaManager, id = 'kurokami_obra_' + M.i, L = M.r + 8;
  try {
    const o = { dimension: world.getDimension(M.d), from: { x: M.x - L, y: M.y - 4, z: M.z - L }, to: { x: M.x + L, y: M.y + 4, z: M.z + L } };
    if (!T.hasTickingArea(id) && T.hasCapacity(o)) await Promise.race([T.createTickingArea(id, o), system.waitTicks(100)]);
  } catch (e) { avisar(e); }
  return () => { try { if (T.hasTickingArea(id)) T.removeTickingArea(id); } catch (e) { avisar(e); } };
}

/** Usar o poder: ergue a muralha; perto de uma muralha sua, abre o painel dela. */
export function abrirMuralha(p) {
  const l = p.location, d = p.dimension;
  const minha = muralhas().find(m => m.d === d.id && m.dono === p.id && Math.max(Math.abs(m.x - l.x), Math.abs(m.z - l.z)) < m.r + 12);
  if (minha) { painel(p, minha); return false; }
  const t = TAMANHOS.find(k => k.r === cfg(p).muralha) ?? TAMANHOS[1];
  if (muralhas().some(m => m.d === d.id && Math.max(Math.abs(m.x - l.x), Math.abs(m.z - l.z)) < m.r + t.r + 14)) { dizer(p, '§cJá tem outra muralha encostada aqui'); return false; }
  if (muralhas().filter(m => m.dono === p.id).length >= POR_JOGADOR) { dizer(p, `§cVocê já tem ${POR_JOGADOR} muralhas. Remova uma no menu`); return false; }
  const x = Math.floor(l.x), z = Math.floor(l.z); let y = Math.floor(l.y + .1);
  if (!p.isOnGround) { const b = d.getBlockBelow({ x: x + .5, y: y + .5, z: z + .5 }, { maxDistance: 24, includePassableBlocks: false }); if (!b) { dizer(p, '§cPreciso de chão firme para erguer a muralha'); return false; } y = b.y + 1; }
  if (y + t.h + 18 > d.heightRange.max) { dizer(p, '§cAlto demais para uma muralha'); return false; }
  const f = Math.round((((p.getRotation().y % 360) + 360) % 360) / 90) % 4;
  const M = { i: Date.now().toString(36), dono: p.id, nome: p.name, d: d.id, x, y, z, r: t.r, h: t.h, f, modo: 'auto', pronta: false };
  muralhas().push(M); salvar();
  anim(p, 'muralha');
  depois(12, () => { const c = { x: x + .5, y, z: z + .5 }; som(d, 'muralha', c); impacto(d, add(c, { x: 0, y: .4, z: 0 }), 5); part(d, 'rachadura', { ...c, y: y + .08 }, { tam: 7, vida: 7 }); part(d, 'anel', { ...c, y: y + .2 }, { raio: t.r, vida: 1.4 }); erguer(M, p).catch(avisar); });
  dizer(p, '§5A terra obedece: §dMuralha do Vazio');
  return true;
}
const ponto = (M, x, y, z) => { const [a, b] = girar(M.f, x, z); return { x: M.x + a, y: M.y + y, z: M.z + b }; };

async function erguer(M, p) {
  obras.add(M.i);
  const solta = await area(M), dim = world.getDimension(M.d), cs = colunas(M.r), escada = tente(() => BlockPermutation.resolve(ESC, { facing_direction: [2, 5, 3, 4][M.f] }));
  // ninguém vira recheio de parede
  for (const q of dim.getPlayers()) { const a = Math.max(Math.abs(q.location.x - M.x), Math.abs(q.location.z - M.z)); if (Math.abs(q.location.y - M.y) < 24 && a > M.r - 3 && a < M.r + 5) tente(() => q.teleport({ x: M.x + .5, y: M.y + .1, z: M.z + .5 })); }
  let n = 0, pulados = 0;
  const pode = b => b.isAir || b.isLiquid || ehNatural(b.typeId);
  try {
    // fundação: desce até achar chão
    for (const [x, z] of cs) {
      if (!comBase(M.r, M.h, x, z)) continue;
      for (let k = 1; k <= 16; k++) { const l = ponto(M, x, -k, z); try { const b = dim.getBlock(l); if (!b || !(b.isAir || b.isLiquid || (ehNatural(b.typeId) && !solido(b)))) break; b.setType(FUND); if (++n % 260 === 0) await system.waitTicks(1); } catch (e) { avisar(e); break; } }
    }
    for (let y = -1; y <= M.h + 16; y++) {
      let postos = 0;
      for (const [x, z] of cs) {
        const t = planta(M.r, M.h, x, y, z);
        if (!t) continue;
        try {
          const b = dim.getBlock(ponto(M, x, y, z));
          if (!b) { pulados++; continue; }
          if (t === VAO) { if (!b.isAir && pode(b)) { b.setType('minecraft:air'); postos++; } }
          else if (pode(b)) { if (t === ESC) { if (escada) b.setPermutation(escada); } else b.setType(t); postos++; } else if (b.typeId !== t) pulados++;
        } catch (e) { avisar(e); pulados++; }
        if (postos && postos % 260 === 0) await system.waitTicks(1);
      }
      for (let i = 0; i < 5; i++) { const s = rnd(-M.r, M.r), l = Math.random() < .5 ? ponto(M, s, y, Math.random() < .5 ? M.r : -M.r) : ponto(M, Math.random() < .5 ? M.r : -M.r, y, s); part(dim, 'poeira', l, { x: 2, z: 2 }); }
      if (y % 5 === 0) tremer(dim, { x: M.x, y: M.y, z: M.z }, M.r + 20, .18, .5);
      await system.waitTicks(3);
    }
    M.pronta = true; salvar();
    garantirPortao(M, dim);
    const c = ponto(M, 0, 4, M.r); impacto(dim, { x: c.x + .5, y: c.y, z: c.z + .5 }, 5); som(dim, 'portao', c, 1, .8);
    if (p?.isValid) dizer(p, pulados > 60 ? '§dMuralha pronta! §7Desviei das construções que já estavam aí' : '§dMuralha pronta! §7O portão abre quando você chega perto');
  } finally { obras.delete(M.i); solta(); }
}

export async function derrubar(M, p) {
  if (obras.has(M.i)) return false;
  obras.add(M.i);
  const solta = await area(M), dim = world.getDimension(M.d), cs = colunas(M.r);
  let falhou = 0, n = 0;
  try {
    porta(M, dim, true, true); for (const e of portoes(M, dim)) e.remove();
    som(dim, 'muralha', { x: M.x, y: M.y, z: M.z }, 1, 1.2);
    for (let y = M.h + 16; y >= -1; y--) {
      for (const [x, z] of cs) {
        const t = planta(M.r, M.h, x, y, z);
        if (!t || t === VAO) continue;
        try { const b = dim.getBlock(ponto(M, x, y, z)); if (!b) { falhou++; continue; } if (b.typeId === t) { b.setType(y === -1 ? 'minecraft:dirt' : 'minecraft:air'); if (++n % 300 === 0) await system.waitTicks(1); } } catch (e) { avisar(e); falhou++; }
      }
      for (let i = 0; i < 4; i++) part(dim, 'desintegrar', ponto(M, rnd(-M.r, M.r), y, M.r), { larg: 2, alt: .6 });
      await system.waitTicks(2);
    }
    for (const [x, z] of cs) if (comBase(M.r, M.h, x, z)) for (let k = 1; k <= 16; k++) { try { const b = dim.getBlock(ponto(M, x, -k, z)); if (b?.typeId !== FUND) break; b.setType('minecraft:air'); if (++n % 300 === 0) await system.waitTicks(1); } catch { falhou++; break; } }

    if (!falhou) { ms = muralhas().filter(k => k.i !== M.i); salvar(); estado.delete(M.i); }
    if (p?.isValid) dizer(p, falhou ? '§eParte da muralha estava longe demais. Chegue mais perto e remova de novo' : '§dMuralha desfeita');
    return !falhou;
  } finally { obras.delete(M.i); solta(); }
}

// ---------------------------------------------------------------- portão
function centro(M) { const c = ponto(M, 0, 0, M.r); return { x: c.x + .5, y: c.y, z: c.z + .5 }; }
function portoes(M, dim) { return dim.getEntities({ type: NS + ':portao', location: centro(M), maxDistance: 3 }); }
function garantirPortao(M, dim) {
  const es = portoes(M, dim);
  for (const e of es.slice(1)) e.remove();
  if (es[0]) return es[0];
  const e = dim.spawnEntity(NS + ':portao', centro(M));
  e.setProperty(NS + ':yaw', [0, 90, 180, -90][M.f]); e.setProperty(NS + ':aberto', false);
  return e;
}
/** Troca a barreira invisível do vão (5x7). */
function porta(M, dim, abre, forca = false) {
  const st = estado.get(M.i);
  if (!forca && st?.aberto === abre) return;
  const a = ponto(M, -2, 0, M.r), b = ponto(M, 2, 6, M.r);
  const v = new BlockVolume({ x: Math.min(a.x, b.x), y: a.y, z: Math.min(a.z, b.z) }, { x: Math.max(a.x, b.x), y: b.y, z: Math.max(a.z, b.z) });
  dim.fillBlocks(v, abre ? 'minecraft:air' : BARRA, { blockFilter: { includeTypes: abre ? [BARRA] : ['minecraft:air'] } });
  estado.set(M.i, { aberto: abre });
}
function vigiar() {
  for (const M of muralhas()) {
    if (!M.pronta || obras.has(M.i)) continue;
    try {
      const dim = world.getDimension(M.d), c = centro(M);
      const ps = world.getAllPlayers().filter(p => p.isValid && p.dimension.id === M.d && dist(p.location, c) < 70);
      if (!ps.length || !dim.isChunkLoaded(c)) continue;
      const e = garantirPortao(M, dim), ab = !!estado.get(M.i)?.aberto;
      const podem = ps.filter(p => String(p.getGameMode()) !== 'Spectator' && (M.modo === 'auto' || (M.modo === 'dono' && p.id === M.dono)));
      let quer = M.modo === 'aberto' || podem.some(p => dist(p.location, c) < (ab ? 8 : 6.5));
      if (!quer && ab && dim.getEntities({ location: c, maxDistance: 2.6, excludeTypes: [NS + ':portao', 'minecraft:item'] }).length && ps.some(p => dist(p.location, c) < 3)) quer = true;
      if (!estado.has(M.i)) { porta(M, dim, quer, true); e.setProperty(NS + ':aberto', quer); } else if (quer !== ab) { mexer(M, dim, e, quer, c); }
    } catch (x) { avisar(x); }
  }
}
function mexer(M, dim, e, abre, c) {
  e.setProperty(NS + ':aberto', abre); som(dim, 'portao', add(c, { x: 0, y: 3, z: 0 }), 1, abre ? 1 : .9);
  part(dim, 'poeira', c, { x: 2.4, z: 2.4 }); part(dim, 'flash', add(c, { x: 0, y: 3.9, z: 0 }), { tam: 2.5 });
  estado.set(M.i, { aberto: abre });
  // a passagem libera quando a folha já saiu da frente; ao fechar, trava no fim do giro
  depois(abre ? 9 : 16, () => { if (estado.get(M.i)?.aberto === abre) porta(M, dim, abre, true); });
}
/** Painel da muralha: quem pode passar e desfazer. */
export function painel(p, M) {
  const MODO = { auto: 'Abre para qualquer jogador', dono: 'Abre só para você', trancado: 'Trancado', aberto: 'Sempre aberto' };
  const f = new ActionFormData().title('§5Muralha do Vazio').body(`§7Tamanho: §f${M.r * 2 + 1} blocos\n§7Portão: §f${MODO[M.modo]}\n`)
    .button('Abre para qualquer jogador', 'textures/ui/kurokami/muralha').button('Abre só para mim', 'textures/ui/kurokami/manto').button('Trancar', 'textures/ui/kurokami/terreno').button('Deixar aberto', 'textures/ui/kurokami/portal').button('§cDesfazer esta muralha', 'textures/ui/kurokami/divisor');
  f.show(p).then(r => {
    if (r.canceled || r.selection === undefined || !p.isValid) return;
    if (r.selection === 4) return confirmar(p, M);
    M.modo = ['auto', 'dono', 'trancado', 'aberto'][r.selection]; salvar(); som(p.dimension, 'menu', p.location); dizer(p, '§dPortão: §f' + MODO[M.modo]);
  }).catch(avisar);
}
function confirmar(p, M) {
  new ActionFormData().title('§5Desfazer muralha?').body('§7Só os blocos da muralha somem. O que você construiu ou encostou nela fica.').button('§cDesfazer').button('Cancelar').show(p).then(r => { if (r.selection === 0) derrubar(M, p).catch(avisar); }).catch(avisar);
}
export function listar(p) {
  const l = muralhas().filter(m => m.dono === p.id);
  if (!l.length) return dizer(p, '§7Você ainda não tem muralhas');
  const f = new ActionFormData().title('§5Suas muralhas');
  for (const m of l) f.button(`${m.r * 2 + 1} blocos §8(${m.x}, ${m.y}, ${m.z})`, 'textures/ui/kurokami/muralha');
  f.show(p).then(r => { if (r.selection !== undefined) painel(p, l[r.selection]); }).catch(avisar);
}
export function iniciarMuralha() {
  system.runInterval(() => tente(vigiar), 5);
  // obra interrompida (jogo fechado no meio): termina quando o dono voltar por perto
  system.runInterval(() => tente(() => {
    for (const M of muralhas()) if (!M.pronta && !obras.has(M.i)) {
      const p = world.getAllPlayers().find(q => q.dimension.id === M.d && Math.hypot(q.location.x - M.x, q.location.z - M.z) < M.r + 40);
      if (p) erguer(M, p).catch(avisar);
    }
  }), 200);
}
