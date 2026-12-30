import { world, system, BlockPermutation } from '@minecraft/server';
import { NS } from './config.js';
import { avisar, tente } from './util.js';

/**
 * Blocos emprestados: o poder tira (ou põe) blocos e eles voltam sozinhos.
 * Cada empréstimo é gravado no mundo, então fechar o jogo no meio não deixa buraco nem ponte sobrando.
 */
const CHAVE = NS + ':emp:', ALF = Array.from({ length: 94 }, (_, i) => String.fromCharCode(33 + i)).filter(c => c !== '"' && c !== '\\').join(''), N = ALF.length;
const SOLTO = /(sand|gravel|concrete_powder)$/;
/** @type {Set<any>} */
const ativos = new Set();
let serie = 0;

/** itens: [posição, bloco que deve voltar, tipo colocado por cima (opcional)] */
export function emprestimo(dim, volta, vazio = false) {
  const e = {
    id: `${Date.now().toString(36)}${serie++}`, dim, itens: /** @type {any[]} */ ([]), ate: system.currentTick + volta, vazio, gravado: false, andando: false,
    gravar() { if (this.itens.length) tente(() => { world.setDynamicProperty(CHAVE + this.id, empacotar(this)); this.gravado = true; }); },
    /** muda o prazo de devolução */
    liberar(t) { this.ate = system.currentTick + t; },
  };
  ativos.add(e);
  return e;
}
function empacotar(e) {
  const o = { x: Infinity, y: Infinity, z: Infinity };
  for (const [l] of e.itens) { o.x = Math.min(o.x, l.x); o.y = Math.min(o.y, l.y); o.z = Math.min(o.z, l.z); }
  const pal = /** @type {any[]} */ ([]), ind = new Map(); let b = '';
  const de = (perm, sub) => { const st = perm.getAllStates(), k = perm.type.id + JSON.stringify(st) + (sub ?? ''); let i = ind.get(k); if (i === undefined) { ind.set(k, i = pal.length); pal.push([perm.type.id, st, sub ?? 0]); } return i; };
  for (const [l, perm, sub] of e.itens) {
    const d = [l.x - o.x, l.y - o.y, l.z - o.z], i = de(perm, sub);
    if (Math.max(...d) >= N) continue;
    b += ALF[d[0]] + ALF[d[1]] + ALF[d[2]] + ALF[Math.floor(i / N)] + ALF[i % N];
  }
  return JSON.stringify({ d: e.dim.id, o: [o.x, o.y, o.z], p: pal, b, v: e.vazio ? 1 : 0 });
}
function abrir(id, txt) {
  const j = JSON.parse(txt), pal = j.p.map(([t, s, sub]) => [BlockPermutation.resolve(t, s), sub || undefined]), itens = /** @type {any[]} */ ([]);
  for (let i = 0; i < j.b.length; i += 5) {
    const c = [0, 1, 2, 3, 4].map(k => ALF.indexOf(j.b[i + k])), [perm, sub] = pal[c[3] * N + c[4]];
    itens.push([{ x: j.o[0] + c[0], y: j.o[1] + c[1], z: j.o[2] + c[2] }, perm, sub]);
  }
  const e = emprestimo(world.getDimension(j.d), 20, !!j.v); e.id = id; e.itens = itens; e.gravado = true;
}

function devolver(e) {
  e.andando = true;
  const itens = e.itens.sort((a, b) => a[0].y - b[0].y), sobra = /** @type {any[]} */ ([]);
  const a = { x: Infinity, y: Infinity, z: Infinity }, b = { x: -Infinity, y: -Infinity, z: -Infinity };
  for (const [l] of itens) for (const k of ['x', 'y', 'z']) { a[k] = Math.min(a[k], l[k]); b[k] = Math.max(b[k], l[k]); }
  const gente = () => { try { return e.dim.getEntities({ location: { x: a.x - 1, y: a.y - 2, z: a.z - 1 }, volume: { x: b.x - a.x + 3, y: b.y - a.y + 4, z: b.z - a.z + 3 }, excludeTypes: ['minecraft:item', 'minecraft:xp_orb'], excludeFamilies: ['kurokami_vfx'] }).map(q => q.location); } catch { return []; } };
  system.runJob((function* () {
    let quem = gente();
    for (let i = 0; i < itens.length; i++) {
      const [l, perm, sub] = itens[i];
      try {
        const bl = e.dim.getBlock(l);
        if (!bl) { sobra.push(itens[i]); continue; }
        if (!(sub ? bl.typeId === sub : bl.isAir || bl.isLiquid || SOLTO.test(bl.typeId))) continue;      // alguém construiu aqui: fica
        // bloco sólido não volta em cima de ninguém
        if (perm.type.id !== 'minecraft:air' && quem.some(q => Math.abs(q.x - l.x - .5) < .95 && Math.abs(q.z - l.z - .5) < .95 && q.y > l.y - 2.1 && q.y < l.y + 1)) { sobra.push(itens[i]); continue; }
        bl.setPermutation(perm);
      } catch (x) { sobra.push(itens[i]); avisar(x); }
      if (i % 20 === 19) { yield; if (i % 100 === 99) quem = gente(); }
    }
    e.itens = sobra; e.andando = false;
    if (sobra.length) { e.liberar(20); return; }
    ativos.delete(e);
    if (e.gravado) tente(() => world.setDynamicProperty(CHAVE + e.id, undefined));
  })());
}
/** Alguém ainda dentro do túnel ou em cima da ponte? */
function ocupado(e) {
  for (const p of e.dim.getPlayers()) {
    const q = p.location;
    if (e.itens.some(([l]) => Math.abs(l.x + .5 - q.x) < 1.6 && Math.abs(l.z + .5 - q.z) < 1.6 && Math.abs(l.y - q.y) < 2.6)) return true;
  }
  return false;
}
export const emprestados = () => [...ativos].reduce((n, e) => n + e.itens.length, 0);
export function iniciarEmprestimos() {
  for (const k of world.getDynamicPropertyIds()) if (k.startsWith(CHAVE)) {
    try { abrir(k.slice(CHAVE.length), String(world.getDynamicProperty(k))); } catch (x) { avisar(x); }
  }
  system.runInterval(() => {
    const t = system.currentTick;
    for (const e of ativos) {
      if (e.andando || e.ate > t) continue;
      try {
        if (!e.itens.length) { ativos.delete(e); continue; }
        if (e.vazio && ocupado(e)) { e.liberar(20); continue; }
        if (!e.dim.isChunkLoaded(e.itens[0][0])) { e.liberar(60); continue; }
        devolver(e);
      } catch (x) { avisar(x); e.liberar(60); }
    }
  }, 5);
}
