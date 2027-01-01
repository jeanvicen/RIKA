// O Rei toma o corpo: quando o jogador está quase morrendo, o Sukuna acorda, cura tudo e assume por 50 segundos.
// Nesse tempo quem joga não controla nada: andar, câmera, itens e golpes ficam travados e ele não sofre dano.
import { world, system, InputPermissionCategory as Input } from '@minecraft/server';
import { veste } from './dedos.js';
import { P, lamina, som, dedos, titulo } from './base.js';
import { LIBERA } from './config.js';

const SCENE = 130, BURST = 84;                 // cena do despertar e o instante em que ele explode de pé
const RAGE = 1000;                             // 50 segundos
export const LOW = 0.25, REST = 3600;          // acorda com até 25% da vida; depois dorme pelo menos 3 minutos
export const chance = (f) => Math.min(1, 0.4 + 0.03 * f);  // 1 dedo: 43%; 20 dedos: sempre
const AI = new Map(), rest = new Map();
const left = (p) => p.getDynamicProperty('poss') ?? 0;
export const possessed = (p) => { try { return left(p) > 0; } catch { return false; } };
export const clock = (p) => `${Math.ceil(Math.min(RAGE, AI.get(p.id)?.left ?? left(p)) / 20)} s`;
const hp = (p) => p.getComponent('minecraft:health');
const title = titulo;
const snd = (p, id, volume = 1, pitch = 1) => som(p.dimension, id, p.location, volume, pitch);
const cmd = (p, c) => { try { p.runCommand(c); } catch { } };
const rnd = (a) => Math.random() * 2 * a - a;

const LOCKED = [Input.Movement, Input.Camera, Input.Sneak, Input.Jump, Input.Mount, Input.Dismount];
function lock(p, on) {
  for (const c of LOCKED) try { p.inputPermissions.setPermissionCategory(c, !on); } catch { }
  p.setDynamicProperty('preso', on || undefined);
}

export function setup(api) {  // as técnicas vêm do main.js
  const later = (p, t, fn) => system.runTimeout(() => { try { if (p.isValid() && possessed(p) && hp(p).currentValue > 0) fn(); } catch (e) { console.warn(`[Sukuna NJ] ${e}`); } }, t);
  const shield = (p, t) => { try { p.addEffect('resistance', t, { amplifier: 255, showParticles: false }); } catch { } };

  const begin = (p) => {
    const time = RAGE + SCENE, now = system.currentTick, s = api.st(p);
    p.setDynamicProperty('poss', time);
    AI.set(p.id, { left: time, next: now + SCENE + 4, dom: 0, cool: {}, ang: Math.random() * 6.283, last: { ...p.location }, stuck: 0 });
    s.carga = null;
    shield(p, time + 40);
    lock(p, true);
    try { p.extinguishFire(false); } catch { }
    // ele não deixa o corpo morrer: um terço da vida na hora, o resto enquanto se levanta
    const h = hp(p), mend = (q) => { try { if (h.currentValue > 0) h.setCurrentValue(Math.max(h.currentValue, h.effectiveMax * q)); } catch { } };
    mend(0.35);
    for (let k = 1; k <= 13; k++) later(p, k * 8, () => { mend(0.35 + k * 0.05); if (k % 2) P(p.dimension, 'cura', { x: p.location.x, y: p.location.y + 0.2, z: p.location.z }); });
    try { veste(p); } catch { }
    cmd(p, 'camera @s fade time 0.1 0.25 0.9 color 0 0 0');
    api.filma(p);
    title(p, '§8§lvocê caiu...', '§7tudo escurece', 26);
    for (const [t, v, q] of [[4, 1.4, 0.6], [22, 1.6, 0.65], [38, 1.9, 0.75], [50, 2.2, 0.9], [60, 2.4, 1.05], [68, 2.6, 1.2], [75, 2.8, 1.35]]) later(p, t, () => {
      snd(p, 'batida', v, q); cmd(p, `camerashake add @s ${(v / 9).toFixed(2)} 0.2 positional`);
      P(p.dimension, 'suga', { x: p.location.x, y: p.location.y + 0.9, z: p.location.z }, { radius: 1.5 + v, r: 0.9, g: 0.02, b: 0.05 });
    });
    later(p, 42, () => { title(p, '§4§lNÃO.', '§cEu não deixei você morrer.', 34); snd(p, 'risada', 1.4, 0.7); });
    later(p, BURST, () => burst(p));
    for (const o of p.dimension.getPlayers({ location: p.location, maxDistance: 64 })) if (o.id !== p.id) title(o, '§4§lSukuna despertou', `§c${p.name} não está mais no controle. Corre.`, 50);
  };

  const burst = (p) => {  // ele se ergue: clarão, coluna de energia, onda que arremessa tudo e um anel de fogo
    const l = { ...p.location }, dim = p.dimension, on = (y) => ({ x: l.x, y: l.y + y, z: l.z });
    title(p, '§4§lAGORA É A MINHA VEZ', '§cSukuna assumiu o seu corpo', 44);
    snd(p, 'risada', 2.6, 0.9); snd(p, 'explosao_funda', 2.4, 0.5); snd(p, 'rugido', 1.8, 0.6);
    cmd(p, 'camera @s fade time 0 0.05 0.5 color 190 0 12'); cmd(p, 'camerashake add @s 1.1 1.4 rotational');
    P(dim, 'clarao', on(1), { radius: 7 }); P(dim, 'impacto', on(1), { size: 7 }); P(dim, 'pedra', l, { radius: 2.5, power: 9 });
    P(dim, 'gota', on(0.1), { radius: 7 });
    for (const y of [8, 20]) P(dim, 'coluna', on(y));
    for (let k = 1; k <= 7; k++) system.runTimeout(() => P(dim, 'onda', on(0.2), { radius: k * 2.6 }), k);
    for (let k = 0; k < 30; k++) system.runTimeout(() => {
      const a = k * 0.9, r = 2 + k * 0.32;
      lamina(dim, { x: l.x + Math.cos(a) * r, y: l.y + 0.4 + (k % 6) * 0.6, z: l.z + Math.sin(a) * r }, 2.4 + k * 0.05, rnd(80), k % 5 === 0);
    }, 1 + (k >> 1));
    api.area(p, l, 14, 70, 'desmantelar', 2.4);
    for (let k = 0; k < 20; k++) { const a = k * 0.314; api.incendeia(dim, { x: l.x + Math.cos(a) * 7, y: l.y, z: l.z + Math.sin(a) * 7 }, 3, 5); }
  };

  const end = (p, why) => {
    const a = AI.get(p.id);
    p.setDynamicProperty('poss', undefined);
    AI.delete(p.id);
    lock(p, false);
    if (why === 'morte') return;
    rest.set(p.id, system.currentTick + REST);
    if (a?.dom) api.fecha(p);
    api.corta(p);
    try { veste(p); p.removeEffect('resistance'); } catch { }
    shield(p, 100);  // 5 s para sair do meio do estrago
    try { p.addEffect('slow_falling', 160, { showParticles: false }); p.addEffect('nausea', 80, { showParticles: false }); } catch { }
    cmd(p, 'camera @s fade time 0.15 0.35 0.9 color 0 0 0');
    api.pose(p, 'desperta', 0.3);
    title(p, '§f§lVocê voltou', '§7Sukuna adormeceu de novo', 44);
    P(p.dimension, 'fumaca', { x: p.location.x, y: p.location.y + 1, z: p.location.z });
    snd(p, 'trono_fecha', 1, 1.2);
  };

  world.afterEvents.entityHurt.subscribe(({ hurtEntity: p }) => {
    try {
      if (p.typeId !== 'minecraft:player' || dedos(p) < 1 || possessed(p) || (rest.get(p.id) ?? 0) > system.currentTick) return;
      const h = hp(p);
      if (h.currentValue <= 0 || h.currentValue / h.effectiveMax > LOW) return;
      snd(p, 'batida', 1.5, 0.8);
      if (Math.random() < chance(dedos(p))) begin(p);
    } catch (e) { console.warn(`[Sukuna NJ] ${e}`); }
  });
  world.afterEvents.entityDie.subscribe(({ deadEntity: p }) => {
    try { if (p.typeId === 'minecraft:player') { if (possessed(p)) end(p, 'morte'); rest.delete(p.id); } } catch { }
  });
  world.afterEvents.playerLeave.subscribe(({ playerId }) => { AI.delete(playerId); });
  // com o Sukuna no corpo, nada do que o jogador aperta funciona
  for (const ev of ['itemUse', 'playerBreakBlock', 'playerInteractWithBlock', 'playerInteractWithEntity']) {
    try { world.beforeEvents[ev].subscribe((e) => { const p = e.source ?? e.player; if (p?.typeId === 'minecraft:player' && possessed(p)) e.cancel = true; }); } catch { }
  }

  const tamed = (e) => { try { return !!e.getComponent('minecraft:is_tamed'); } catch { return false; } };
  const face = (p, at) => { try { p.teleport(p.location, { facingLocation: at, keepVelocity: true }); } catch { } };

  function orbit(p, a) {  // câmera de cinema girando em volta dele, sem entrar em parede
    const h = p.getHeadLocation(), t = (a.ang += 0.035);
    let d = { x: Math.cos(t), y: 0.34 + 0.12 * Math.sin(t * 1.7), z: Math.sin(t) }, r = 6.5;
    const n = Math.hypot(d.x, d.y, d.z);
    d = { x: d.x / n, y: d.y / n, z: d.z / n };
    try { const b = p.dimension.getBlockFromRay(h, d, { maxDistance: 7.5, includePassableBlocks: false, includeLiquidBlocks: false }); if (b) r = Math.max(1.6, Math.hypot(b.block.x + 0.5 - h.x, b.block.y + 0.5 - h.y, b.block.z + 0.5 - h.z) - 1); } catch { }
    try {
      p.camera.setCamera('minecraft:free', { location: { x: h.x + d.x * r, y: h.y + d.y * r, z: h.z + d.z * r },
        rotation: { x: (Math.asin(d.y) * 180) / Math.PI, y: (Math.atan2(d.x, -d.z) * 180) / Math.PI }, easeOptions: { easeTime: 0.25, easeType: 'Linear' } });
    } catch { }
  }

  function act(p, a, now) {
    const s = api.st(p), l = p.location, dim = p.dimension, f = dedos(p), can = (k) => f >= LIBERA[k];
    if (a.dom && now > a.dom) { a.dom = 0; if (s.trono) api.fecha(p); }
    if (api.filmando(p)) return;
    const list = api.criaturas(dim, { location: l, maxDistance: 40 }, p).filter((e) => !tamed(e));
    const d = (e) => Math.hypot(e.location.x - l.x, e.location.y - l.y, e.location.z - l.z);
    if (!a.prey?.isValid() || !list.includes(a.prey) || now > (a.swap ?? 0)) { a.prey = list.sort((x, y) => d(x) - d(y))[Math.floor(Math.random() * Math.min(3, list.length))]; a.swap = now + 50; }
    const e = a.prey, q = e ? d(e) : 99;

    // final: os últimos segundos são sempre do Fuga
    if (!a.last1 && a.left < 215) {
      a.last1 = true;
      if (s.trono) { a.dom = 0; api.fecha(p); }
      const far = list.filter((x) => d(x) > 14).sort((x, y) => d(x) - d(y))[0], w = Math.random() * 6.283;
      const at = far ? { x: far.location.x, y: far.location.y + 0.5, z: far.location.z } : { x: l.x + Math.cos(w) * 34, y: l.y - 2, z: l.z + Math.sin(w) * 34 };
      a.next = now + 400;
      a.root = now + 110;
      title(p, '§6§lFLECHA INFERNAL', '§eQueime.', 26);
      face(p, at);
      if (can('flecha')) return void later(p, 2, () => { api.flecha(p, 3); });
      if (can('teia')) return void later(p, 2, () => { api.pose(p, 'solta_teia'); api.teia(p, 2); });
      return void later(p, 2, () => { api.pose(p, 'solta_desmantelar'); api.desmantelar(p, 2); });
    }
    // corre sozinho até a presa; se travar em alguma coisa, pula
    if (now % 2 === 0 && p.isOnGround && now > (a.root ?? 0)) {
      if (e && q > 3.2) {
        const h = Math.hypot(e.location.x - l.x, e.location.z - l.z) || 1, moved = Math.hypot(l.x - a.last.x, l.z - a.last.z);
        a.stuck = moved < 0.12 ? a.stuck + 1 : 0;
        a.last = { ...l };
        if (now % 6 === 0) face(p, { x: e.location.x, y: e.location.y + 1, z: e.location.z });
        try { p.applyKnockback((e.location.x - l.x) / h, (e.location.z - l.z) / h, 0.55, a.stuck > 2 ? 0.55 : 0); } catch { }
        if (a.stuck > 2) a.stuck = 0;
      } else if (!e && now % 30 === 0) {
        a.way = Math.random() * 6.283;
        face(p, { x: l.x + Math.cos(a.way) * 9, y: l.y + 1.6, z: l.z + Math.sin(a.way) * 9 });
      } else if (!e && a.way !== undefined) try { p.applyKnockback(Math.cos(a.way), Math.sin(a.way), 0.5, now % 20 === 0 ? 0.45 : 0); } catch { }
    }
    // tudo em volta pega fogo
    if (now % 6 === 0) { const w = Math.random() * 6.283, r = 3 + Math.random() * 9; api.incendeia(dim, { x: l.x + Math.cos(w) * r, y: l.y, z: l.z + Math.sin(w) * r }, 4, 6); }
    if (now % 20 === 0) for (const o of list) if (d(o) < 9) try { o.setOnFire(5, true); } catch { }
    if (now < a.next) return;

    a.next = now + 14 + Math.floor(Math.random() * 8);
    if (!e) {
      if (can('desmantelar')) later(p, 2, () => { api.pose(p, 'solta_desmantelar'); api.desmantelar(p, 1); });
      a.next += 26;
      return;
    }
    const at = { x: e.location.x, y: e.location.y + 1, z: e.location.z }, ready = (k) => now > (a.cool[k] ?? 0);
    face(p, at);
    if (!a.opened && can('trono') && a.left < 900 && a.left > 520) {
      a.opened = true; a.dom = now + 330; a.next = now + 140; a.root = now + 140;
      return void later(p, 2, () => { api.trono(p, 1); });
    }
    const op = [];
    if (q < 5) { if (can('eclipse')) op.push('bf', 'bf', 'rajada'); if (can('chute')) op.push('kick'); if (can('fatiar')) op.push('giro'); }
    if (q < 16 && can('fatiar')) op.push('fatiar', 'fatiar');
    if (q < 10 && can('teia') && ready('teia') && p.isOnGround) op.push('teia');
    if (can('desmantelar') && ready('desmantelar')) op.push('desmantelar', 'rede');
    if (q > 6 && can('trovao') && ready('trovao')) op.push('trovao');
    if (q > 8 && can('corte') && ready('corte')) op.push('corte');
    const k = op[Math.floor(Math.random() * op.length)];
    if (!k) return;
    a.cool[k] = now + ({ teia: 360, desmantelar: 120, rede: 120, trovao: 160, corte: 420 }[k] ?? 0);
    if (k === 'rajada') a.next += 24;
    if (q > 6) a.next += 14;  // longe: abre espaço para correr entre um golpe e outro
    a.root = now + ({ teia: 34, corte: 40, trovao: 22, rajada: 30 }[k] ?? 8);
    later(p, 2, () => {
      if (k === 'bf' || k === 'kick') { if (e.isValid()) api.golpe(p, e, k === 'kick'); return; }
      if (k === 'rajada') return api.VAR().eclipse(p);
      if (k === 'giro') return api.VAR().fatiar(p);
      if (k === 'rede') return api.VAR().rede(p, 1);
      api.pose(p, k === 'fatiar' ? 'fatiar' : `solta_${k}`);
      api[k](p, k === 'fatiar' ? undefined : 2);
    });
  }

  system.runInterval(() => {
    const now = system.currentTick;
    for (const p of world.getAllPlayers()) {
      try {
        if (!possessed(p)) { if (p.getDynamicProperty('preso')) { lock(p, false); try { p.camera.clear(); } catch { } } continue; }
        let a = AI.get(p.id);
        if (!a) {  // voltou ao mundo no meio
          AI.set(p.id, a = { left: Math.min(RAGE, left(p)), next: now + 40, dom: 0, cool: {}, ang: 0, last: { ...p.location }, stuck: 0 });
          lock(p, true); shield(p, a.left + 40);
        }
        if (--a.left <= 0 || dedos(p) < 1) { end(p); continue; }
        if (now % 20 === 0) p.setDynamicProperty('poss', a.left);
        if (/spectator/i.test(String(p.getGameMode()))) continue;
        if (now % 5 === 0) P(p.dimension, 'furia', { x: p.location.x, y: p.location.y + 0.1, z: p.location.z });
        if (now % 40 === 0) snd(p, 'batida', 0.8, 1);
        if (a.left > RAGE) continue;  // ainda na cena do despertar
        if (now % 4 === 0 && !api.filmando(p)) orbit(p, a);
        act(p, a, now);
      } catch (e) { console.warn(`[Sukuna NJ] ${e}`); }
    }
  }, 1);
  return { toggle: (p) => (possessed(p) ? end(p) : dedos(p) < 1 ? p.sendMessage('§4Sukuna: §rabsorva um dedo primeiro.') : begin(p)) };
}
