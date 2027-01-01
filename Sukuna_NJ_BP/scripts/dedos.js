// Os 20 dedos: corações, força, cura aos poucos, roupa e o que cada dedo libera.
import { world, system, ItemStack, EquipmentSlot, ItemLockMode } from '@minecraft/server';
import { NS, MAX, PODERES, IDS } from './config.js';
import { dedos, naForma, vida, vivo, efeito, titulo, P, som, sobe, lamina, treme, depois } from './base.js';

const ROUPA = new RegExp(`^${NS}:(marcas|forma|yuji|yujim)_`);
const LUGAR = [[EquipmentSlot.Chest, 'chest'], [EquipmentSlot.Head, 'head'], [EquipmentSlot.Legs, 'legs'], [EquipmentSlot.Feet, 'feet']];
const possuido = (p) => (p.getDynamicProperty('poss') ?? 0) > 0;
// um único lugar de armadura livre basta: a peça desenha o corpo inteiro
export function veste(p) {
  const eq = p.getComponent('minecraft:equippable'), f = dedos(p), marcado = f >= MAX || (f > 0 && possuido(p)), pano = f > 0 && !p.getDynamicProperty('sem_roupa');
  const tipo = naForma(p) ? 'forma' : marcado ? (pano ? 'yujim' : 'marcas') : pano ? 'yuji' : undefined;
  let posto = !tipo;
  for (const [lugar, fim] of LUGAR) {
    const it = eq.getEquipment(lugar), nosso = ROUPA.test(it?.typeId ?? '');
    if (!posto && (!it || nosso)) {
      posto = true;
      const id = `${NS}:${tipo}_${fim}`;
      if (it?.typeId !== id) { const n = new ItemStack(id, 1); n.keepOnDeath = true; n.lockMode = ItemLockMode.slot; eq.setEquipment(lugar, n); }
    } else if (nosso) eq.setEquipment(lugar, undefined);
  }
}
const mochila = (p) => p.getComponent('minecraft:inventory').container;
export const acha = (p, teste) => { const c = mochila(p), r = []; for (let i = 0; i < c.size; i++) if (teste(c.getItem(i)?.typeId ?? '')) r.push(i); return r; };
export function entrega(p, id) {
  if (acha(p, (t) => t === id).length || !mochila(p).emptySlotsCount) return;
  const it = new ItemStack(id, 1);
  it.keepOnDeath = true; it.lockMode = ItemLockMode.inventory;
  mochila(p).addItem(it);
}
export const tira = (p, teste) => { for (const i of acha(p, teste)) mochila(p).setItem(i, undefined); };
export const ehPoder = (t) => t.startsWith(`${NS}:poder_`);
// um poder por vez na mochila: trocar na roda muda o item no mesmo lugar
export function empunha(p, poder) {
  const c = mochila(p), ids = acha(p, ehPoder), i = ids.includes(p.selectedSlotIndex) ? p.selectedSlotIndex : ids[0];
  const it = new ItemStack(`${NS}:poder_${poder}`, 1);
  it.keepOnDeath = true; it.lockMode = ItemLockMode.inventory;
  for (const k of ids) if (k !== i) c.setItem(k, undefined);
  if (i !== undefined) c.setItem(i, it); else if (c.emptySlotsCount) c.addItem(it);
}

function corpo(p, f) {
  const quer = { health_boost: f - 1, strength: Math.floor(f / 5), speed: f >= 20 ? 2 : f >= 10 ? 1 : 0, jump_boost: Math.floor(f / 7), fire_resistance: 0 };
  for (const k in quer) {
    const a = quer[k] + (k === 'speed' && naForma(p) ? 1 : 0), e = p.getEffect(k);
    if (!e || e.amplifier !== a || e.duration < 400) { if (e && e.amplifier > a) p.removeEffect(k); efeito(p, k, 1200, a); }
  }
}
const LIMPA = ['health_boost', 'strength', 'speed', 'jump_boost', 'fire_resistance'];
export function setDedos(p, n, festa = true) {
  const antes = dedos(p), f = Math.max(0, Math.min(MAX, Math.floor(n)));
  p.setDynamicProperty('dedos', f || undefined);
  if (f < MAX) p.setDynamicProperty('forma', undefined);
  if (!f) { for (const k of LIMPA) try { p.removeEffect(k); } catch { } tira(p, (t) => t.startsWith(`${NS}:`) && t !== `${NS}:dedo`); veste(p); return; }
  if (f < antes) try { p.removeEffect('health_boost'); } catch { }
  corpo(p, f);
  veste(p);
  if (!acha(p, ehPoder).length) empunha(p, 'desmantelar');
  if (!festa || f <= antes) return;
  const dim = p.dimension, l = { ...p.location }, novos = IDS.filter((k) => PODERES[k].dedos > antes && PODERES[k].dedos <= f);
  depois(2, () => { if (vivo(p)) vida(p).setCurrentValue(vida(p).effectiveMax); });
  P(dim, 'suga', sobe(l, 1), { radius: 3, r: 0.9, g: 0.02, b: 0.05 });
  for (let k = 0; k < 8; k++) depois(6 + k, () => { lamina(dim, sobe(l, 0.4 + k * 0.28), 1.6 + k * 0.1, k * 47, k % 3 === 0); P(dim, 'onda', sobe(l, 0.1), { radius: 1 + k * 0.5 }); });
  som(dim, f >= MAX ? 'risada' : 'batida', l, 2, f >= MAX ? 0.85 : 0.7 + f * 0.02);
  treme(dim, l, 0.2 + f * 0.02, 0.5, 16);
  titulo(p, f >= MAX ? '§4§lO REI ACORDOU' : `§4§l${f} §8/ §4${MAX}`, novos.length ? `§c${novos.map((k) => PODERES[k].nome).join(', ')}` : '§7mais um dedo', 40);
  if (novos.length) p.sendMessage(`§4§lSukuna §r§7liberou: §f${novos.map((k) => PODERES[k].nome).join('§7, §f')}§7. Agache 2 vezes para abrir a roda.`);
  if (f === MAX) { P(dim, 'coluna', sobe(l, 8)); p.sendMessage('§4§lOs 20 dedos se juntaram. §r§cEnergia sem fim, domínio sem cansaço e a forma de quatro braços.'); }
}
world.afterEvents.itemCompleteUse.subscribe(({ source: p, itemStack }) => {
  if (itemStack?.typeId !== `${NS}:dedo` || p.typeId !== 'minecraft:player') return;
  if (dedos(p) >= MAX) return void p.sendMessage('§4Sukuna: §7você já tem os 20 dedos.');
  setDedos(p, dedos(p) + 1);
});
// a vida volta 2% por vez; com mais dedos, mais rápido (com 20, duas vezes por segundo)
system.runInterval(() => {
  const t = system.currentTick;
  for (const p of world.getAllPlayers()) {
    try {
      const f = dedos(p);
      if (!f) { if (t % 40 === 0 && acha(p, (x) => x.startsWith(`${NS}:`) && x !== `${NS}:dedo`).length) setDedos(p, 0); continue; }
      if (t % 5 === 0 && p.getComponent('minecraft:onfire')) p.extinguishFire(false);
      if (!vivo(p)) continue;
      if (t % 40 === 0) { corpo(p, f); veste(p); if (!acha(p, ehPoder).length) empunha(p, 'desmantelar'); }
      const cada = Math.round(40 - 1.5 * f), h = vida(p);
      if (t % cada === 0 && h.currentValue < h.effectiveMax) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + h.effectiveMax * 0.02));
    } catch { }
  }
}, 1);
