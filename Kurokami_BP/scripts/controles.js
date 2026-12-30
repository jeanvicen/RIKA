import { world, system, ButtonState, InputButton, EntitySwingSource } from '@minecraft/server';
import { KATANA, NS, PODER } from './config.js';
import { add, clamp, tente, avisar, depois } from './util.js';
import { part, som, apagar, semNeblina } from './efeitos.js';
import { est, agora, falta, recarregar, comKatana, possui, dizer, naMao, poderDe } from './estado.js';
import { purple, shrine, fuga, ice, path } from './feiticaria.js';
import { supernova, singularity, atomic, gate } from './cosmos.js';
import { swords, drill, cannon, dominion } from './arsenal.js';
import { abrirMenu } from './menu.js';

/** @type {Record<string, any>} */
const EXEC = { purple, shrine, fuga, ice, path, supernova, singularity, atomic, gate, swords, drill, cannon, dominion };
const TOQUE = 8;                       // ticks: menos que isso é toque, mais é segurar
const TRAVA = { atirar: 3, rasgo: 8, lanca: 8 };
const nivelDe = (k, t) => (k.estagios ? k.estagios.filter(e => t >= e).length : 0);
const TIT = { azul: '§9', vermelho: '§c', roxo: '§5', horizonte: '§9' };

/** Porta única de entrada: valida, trava repetição, executa e só então gasta a recarga. */
export function lancar(p, id, golpe, nivel = 0, carga = undefined) {
  const s = est(p), k = PODER[id], g = k?.golpes[golpe];
  if (!g || !p.isValid || String(p.getGameMode()) === 'Spectator') return false;
  if (!possui(p)) { dizer(p, '§cVocê precisa carregar a katana Kurokami'); return false; }
  const chave = id + ':' + golpe, f = falta(p, chave);
  if (s.trava > agora() && !s.dominio) return false;
  if (f > 0) { dizer(p, `§8${g[0]}: §7${Math.ceil(f)}s`); som(p.dimension, 'menu', p.location, .4, .6); return false; }
  s.trava = agora() + (TRAVA[golpe] ?? 14);
  let ok;
  try { ok = EXEC[id].golpes[golpe](p, clamp(nivel, 0, 3), carga); } catch (e) { avisar(e); ok = false; }
  if (ok === false) { s.trava = agora() + 6; return false; }
  recarregar(p, chave, g[1]);
  if (Object.keys(k.golpes).length > 1) dizer(p, (TIT[golpe] ?? '§d') + g[0], 16);
  return true;
}

function limpar(p, c) {
  for (const e of c.ents) apagar(e);
  if (c.neblina) { const f = c.neblina; depois(f === 'estrela' ? 40 : 4, () => { if (f !== 'atomico' || est(p).imune <= agora()) semNeblina(p, f); }); }
}
/** Interrompe a carga sem lançar nada. */
export function cancelar(p, s = est(p)) {
  const c = s.carga; if (!c) return;
  s.carga = undefined; limpar(p, c); tente(() => EXEC[c.id].cancelar?.(p, c));
}
function comecar(p, item) {
  const s = est(p), id = poderDe(p, item), k = PODER[id];
  s.inicioUso = agora(); cancelar(p, s);
  if (item === NS + ':selo_menu' || (p.isSneaking && !k?.agacha)) return abrirMenu(p);
  if (!k || !possui(p)) { if (k) dizer(p, '§cVocê precisa carregar a katana Kurokami'); return; }
  s.carga = { id, item, t0: agora(), n: 0, ag: p.isSneaking, ents: [], golpe: undefined, mudo: false };
}
function soltar(p) {
  const s = est(p), c = s.carga; if (!c) return;
  const t = agora() - c.t0;
  if (naMao(p)?.typeId !== c.item) return cancelar(p, s);
  s.carga = undefined;
  const g = c.golpe ?? EXEC[c.id].gesto(p, t >= TOQUE, c.ag);
  // começou em recarga: só avisa quanto falta, mesmo que ela tenha acabado no meio
  const ok = c.mudo && falta(p, c.id + ':' + g) <= 0 ? dizer(p, '§7Pronto de novo') : lancar(p, c.id, g, nivelDe(PODER[c.id], t), c);
  limpar(p, c); if (!ok) tente(() => EXEC[c.id].cancelar?.(p, c));
}

function carregando(p) {
  const s = est(p), c = s.carga; if (!c) return;
  if (naMao(p)?.typeId !== c.item) return cancelar(p, s);
  const k = PODER[c.id], X = EXEC[c.id], t = agora() - c.t0, dim = p.dimension;
  if (t < TOQUE) return;
  if (!c.golpe) { c.golpe = X.gesto(p, true, c.ag); c.mudo = falta(p, c.id + ':' + c.golpe) > 0; }
  if (c.mudo || !k.estagios || !X.carregar) return;
  const n = nivelDe(k, t);
  if (n > c.n) { c.n = n; som(dim, 'nivel', p.location, .9, .8 + n * .22); part(dim, 'anel', add(p.location, { x: 0, y: .1, z: 0 }), { raio: 1.6 + n, vida: .45, cor: k.cor }); }
  X.carregar(p, c, t);
  if (k.auto && t >= k.auto) soltar(p);
}

export function iniciarControles() {
  const meu = id => id === KATANA || !!id?.startsWith(NS + ':selo_');
  world.afterEvents.itemStartUse.subscribe(ev => tente(() => { const id = ev.itemStack?.typeId; if (meu(id)) comecar(ev.source, id); }));
  world.afterEvents.itemReleaseUse.subscribe(ev => tente(() => soltar(ev.source)));
  world.afterEvents.itemStopUse.subscribe(ev => tente(() => soltar(ev.source)));
  world.afterEvents.itemUse.subscribe(ev => tente(() => {
    // aparelhos que mandam só "usar" (toque curto) valem como toque
    const p = ev.source, id = ev.itemStack?.typeId ?? '', t = agora(), s = est(p);
    if (!meu(id) || s.usoTick === t) return;
    s.usoTick = t;
    depois(2, () => { if (!p.isValid || s.inicioUso >= t - 1 || s.carga) return; comecar(p, id); if (s.carga) soltar(p); });
  }));
  // agachar + atacar no ar: menu
  world.afterEvents.playerSwingStart.subscribe(ev => tente(() => {
    const p = ev.player, s = est(p);
    if (ev.swingSource !== EntitySwingSource.Attack || !p.isSneaking || !comKatana(p) || agora() - (s.troca ?? -99) < 12) return;
    s.troca = agora(); cancelar(p, s); abrirMenu(p);
  }));
  // pulo: asas (duplo) e pilar (agachado), só com blocos em volta
  world.afterEvents.playerButtonInput.subscribe(ev => tente(() => {
    if (ev.newButtonState !== ButtonState.Pressed) return;
    const p = ev.player, s = est(p);
    if (!s.blocos || s.asas || poderDe(p, naMao(p)?.typeId) !== 'dominion') return;
    if (p.isSneaking) { s.pulou = -99; lancar(p, 'dominion', 'pilar'); return; }
    if (agora() - (s.pulou ?? -99) < 10) { s.pulou = -99; lancar(p, 'dominion', 'asas'); } else s.pulou = agora();
  }), { buttons: [InputButton.Jump] });

  system.runInterval(() => { for (const p of world.getAllPlayers()) try { carregando(p); } catch (e) { avisar(e); } }, 2);
  system.runInterval(() => { for (const p of world.getAllPlayers()) try { barra(p); } catch (e) { avisar(e); } }, 5);
}

function barra(p) {
  const s = est(p), t = agora();
  if (s.msg) { if (s.msg.ate > t) return p.onScreenDisplay.setActionBar(s.msg.t); s.msg = undefined; }
  const id = poderDe(p, naMao(p)?.typeId), k = PODER[id];
  if (!k) return;
  let x = `§5◆ §d${k.nome} `;
  const c = s.carga;
  if (c && k.estagios && !c.mudo) { const n = nivelDe(k, t - c.t0); x += '§d' + '■'.repeat(n) + '§8' + '■'.repeat(3 - n); }
  else {
    const esp = Object.entries(k.golpes).map(([g, v]) => [v[0], falta(p, id + ':' + g)]).filter(v => /** @type {number} */ (v[1]) > 0);
    x += esp.length ? '§8' + esp.map(([g, f]) => `${Object.keys(k.golpes).length > 1 ? g + ' ' : ''}${Math.ceil(/** @type {number} */ (f))}s`).join(' · ') : '§apronto';
  }
  if (s.dominio) x += ' §8| §5Domínio aberto';
  if (s.blocos) x += ` §8| §a${s.blocos.n} blocos`;
  p.onScreenDisplay.setActionBar(x);
}
