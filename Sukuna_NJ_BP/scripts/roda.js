// A roda dos poderes: agachar duas vezes rápido abre. O desenho fica no pacote de recursos (ui/server_form.json).
import { world, system } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { NS, PODERES, IDS } from './config.js';
import { dedos, avisa, som, filmando } from './base.js';
import { empunha } from './dedos.js';
import { st } from './poderes.js';

export const MARCA = '§s§u§k';  // a tela redonda só aparece quando o título começa com isto
const PASSO = new Map(), aberta = new Set();
export async function abreRoda(p) {
  if (aberta.has(p.id)) return;
  aberta.add(p.id);
  const f = dedos(p), t = system.currentTick, s = st(p), form = new ActionFormData().title(`${MARCA}§r§4§lSUKUNA`).body(`§c${f}§8/§c20 §7dedos\n§8@0neajx`);
  for (const k of IDS) {
    const d = PODERES[k], falta = Math.ceil(((s.espera[k] ?? 0) - t) / 20);
    form.button(f < d.dedos ? `§8${d.nome}\n§7Precisa de ${d.dedos} dedos` : `§${d.cor}§l${d.nome}§r\n§7${d.desc}${falta > 0 ? `\n§6Volta em ${falta} s` : ''}`, `textures/${NS}/roda/${f < d.dedos ? 'trava' : k}`);
  }
  som(p.dimension, 'roda', p.location, 0.7, 1);
  try {
    const r = await form.show(p), k = IDS[r.selection];
    if (!k || !p.isValid()) return;
    if (dedos(p) < PODERES[k].dedos) return avisa(p, `§c${PODERES[k].nome} precisa de ${PODERES[k].dedos} dedos.`, 40);
    empunha(p, k);
    som(p.dimension, 'nivel', p.location, 0.8, 1.3);
    avisa(p, `§${PODERES[k].cor}§l${PODERES[k].nome}`, 40);
  } catch { } finally { aberta.delete(p.id); }
}
system.runInterval(() => {
  const t = system.currentTick;
  for (const p of world.getAllPlayers()) {
    const q = PASSO.get(p.id) ?? { antes: false, t: -99 }, agora = p.isSneaking;
    if (agora && !q.antes) {
      if (t - q.t <= 9 && dedos(p) > 0 && !st(p).carga && !filmando(p) && !(p.getDynamicProperty('poss') > 0)) { q.t = -99; abreRoda(p); } else q.t = t;
    }
    q.antes = agora;
    PASSO.set(p.id, q);
  }
}, 1);
world.afterEvents.playerLeave.subscribe(({ playerId }) => { PASSO.delete(playerId); aberta.delete(playerId); });
