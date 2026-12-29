import { world, system, ButtonState, InputButton, EntitySwingSource } from '@minecraft/server';
import { KATANA, NS, PODER, PODERES, cfg } from './config.js';
import { add, clamp, tente, avisar, depois } from './util.js';
import { part, som, anim } from './efeitos.js';
import { est, agora, falta, recarregar, comKatana, possui, dizer, equipar, naMao } from './estado.js';
import { EXEC } from './poderes.js';
import { desfazerDisfarce } from './disfarce.js';
import { abrirMenu } from './menu.js';

const NIVEIS = [10, 22, 38];               // ticks segurando para cada nível de carga
const SEM_CARGA = new Set(['dominio', 'apocalipse', 'muralha', 'casa', 'arvore']);
export const nivelDe = t => (t >= NIVEIS[2] ? 3 : t >= NIVEIS[1] ? 2 : t >= NIVEIS[0] ? 1 : 0);

/** Porta única de entrada de todos os poderes: valida, trava repetição, executa e só então gasta a recarga. */
export function lancar(p, id, nivel = 0) {
  const s = est(p), k = PODER[id];
  if (!k || !p.isValid) return false;
  if (String(p.getGameMode()) === 'Spectator') return false;
  if (!possui(p)) { dizer(p, '§cVocê precisa carregar a katana Kurokami'); return false; }
  if (s.trava > agora() && !(id === 'dominio' && s.dominio?.aberto)) return false;
  if (s.apoc) { dizer(p, '§5O Apocalipse está em curso'); return false; }
  if (s.disfarce && s.disfarce.tipo !== id && id !== 'casa' && id !== 'arvore') desfazerDisfarce(p, s.disfarce, true);
  const f = (id === 'casa' || id === 'arvore') && s.disfarce ? 0 : falta(p, id);
  if (f > 0) { dizer(p, `§8${k.nome}: §7${Math.ceil(f)}s`); som(p.dimension, 'menu', p.location, .4, .6); return false; }
  s.trava = agora() + k.trava;
  let ok;
  try { ok = EXEC[id](p, clamp(nivel, 0, 3)); } catch (e) { avisar(e); ok = false; }
  if (ok === false) { s.trava = agora() + 8; return false; }
  recarregar(p, id, k.cd);
  return true;
}

function comecar(p) {
  const s = est(p); s.inicioUso = agora();
  if (p.isSneaking) { s.carga = undefined; return abrirMenu(p); }
  s.carga = { t0: agora(), n: 0 };
}
function soltar(p) {
  const s = est(p), c = s.carga; s.carga = undefined;
  if (!c || !comKatana(p)) return;
  lancar(p, s.eq, nivelDe(agora() - c.t0));
}

export function iniciarControles() {
  world.afterEvents.itemStartUse.subscribe(ev => tente(() => { if (ev.itemStack?.typeId === KATANA) comecar(ev.source); }));
  world.afterEvents.itemReleaseUse.subscribe(ev => tente(() => soltar(ev.source)));
  world.afterEvents.itemStopUse.subscribe(ev => tente(() => soltar(ev.source)));
  world.afterEvents.itemUse.subscribe(ev => tente(() => {
    const p = ev.source, id = ev.itemStack?.typeId ?? '';
    if (id === KATANA) {
      // aparelhos que mandam só "usar" (toque curto): vale como lançamento básico
      const t = agora();
      if (est(p).usoTick === t) return;
      est(p).usoTick = t;
      depois(2, () => { const s = est(p); if (!p.isValid || s.inicioUso >= t - 1 || s.carga) return; if (p.isSneaking) abrirMenu(p); else lancar(p, s.eq, 0); });
    } else if (id.startsWith(NS + ':selo_')) {
      const k = id.slice(NS.length + 6);
      if (p.isSneaking) abrirMenu(p); else lancar(p, k, 1);
    }
  }));
  // agachar + atacar: passa para o próximo poder
  world.afterEvents.playerSwingStart.subscribe(ev => tente(() => {
    const p = ev.player, s = est(p);
    if (ev.swingSource !== EntitySwingSource.Attack || !comKatana(p)) return;
    if (s.disfarce) return desfazerDisfarce(p, s.disfarce, true);
    if (!p.isSneaking || agora() - (s.troca ?? -99) < 6) return;
    s.troca = agora();
    const i = PODERES.findIndex(k => k.id === s.eq), n = PODERES[(i + 1) % PODERES.length];
    equipar(p, n.id); som(p.dimension, 'menu', p.location, .6, 1.2); dizer(p, '§d' + n.nome);
  }));
  // duplo agachar = Passo Entre Mundos (opcional, desligado de fábrica)
  world.afterEvents.playerButtonInput.subscribe(ev => tente(() => {
    if (ev.button !== InputButton.Sneak || ev.newButtonState !== ButtonState.Pressed) return;
    const p = ev.player, s = est(p);
    if (!cfg(p).duploPasso || !comKatana(p)) return;
    if (agora() - (s.agachou ?? -99) < 9) { s.agachou = -99; lancar(p, 'passo', 1); } else s.agachou = agora();
  }), { buttons: [InputButton.Sneak] });

  // carga: brilho, som e barra
  system.runInterval(() => {
    for (const p of world.getAllPlayers()) {
      try {
        const s = est(p), c = s.carga;
        if (!c) continue;
        if (!comKatana(p)) { s.carga = undefined; continue; }
        const t = agora() - c.t0, simples = SEM_CARGA.has(s.eq);
        if (t >= 6 && !c.pose) { c.pose = true; anim(p, 'carregar'); if (!simples) som(p.dimension, 'carga', p.location, .7); }
        const n = simples ? 0 : nivelDe(t);
        if (n > c.n) { c.n = n; som(p.dimension, 'nivel', p.location, .9, .8 + n * .22); part(p.dimension, 'anel', add(p.location, { x: 0, y: .1, z: 0 }), { raio: 1.6 + n, vida: .45 }); }
        if (t >= 6 && t % 6 < 2 && !simples) part(p.dimension, 'convergir', add(p.location, { x: 0, y: 1.2, z: 0 }), { raio: 2 + n * .6 });
      } catch (e) { avisar(e); }
    }
  }, 2);
  system.runInterval(() => { for (const p of world.getAllPlayers()) try { barra(p); } catch (e) { avisar(e); } }, 5);
}

function barra(p) {
  const s = est(p), t = agora();
  if (s.msg) { if (s.msg.ate > t) return p.onScreenDisplay.setActionBar(s.msg.t); s.msg = undefined; }
  const it = naMao(p)?.typeId;
  if (it !== KATANA) return;
  const k = PODER[s.eq], f = falta(p, s.eq); let x = `§5◆ §d${k.nome} `;
  if (s.carga && !SEM_CARGA.has(s.eq)) { const n = nivelDe(t - s.carga.t0); x += '§d' + '■'.repeat(n) + '§8' + '■'.repeat(3 - n); } else if (f > 0) x += `§8${Math.ceil(f)}s`; else x += s.eq === 'dominio' && s.dominio ? '§b(use para fechar)' : '§apronto';
  if (s.dominio) x += ' §8| §5Domínio aberto';
  if (s.escudo) x += ` §8| §bManto ${Math.ceil((s.escudo.ate - t) / 20)}s`;
  p.onScreenDisplay.setActionBar(x);
}
