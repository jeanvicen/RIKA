import { world, system } from '@minecraft/server';
import { ABISMO, esquecerCfg } from './config.js';
import { depois, tente } from './util.js';
import { iniciarLimpeza, limparNeblina, neblina, semNeblina } from './efeitos.js';
import { iniciarAlvos } from './alvos.js';
import { registrarAbismo, iniciarAbismo } from './abismo.js';
import { iniciarControles } from './controles.js';
import { iniciarPassivas } from './passivas.js';
import { iniciarDisfarce, desfazerDisfarce } from './disfarce.js';
import { iniciarMuralha } from './muralha.js';
import { fecharDe } from './dominio.js';
import { est, esquecer } from './estado.js';

registrarAbismo();
world.afterEvents.worldLoad.subscribe(() => {
  iniciarLimpeza(); iniciarAlvos(); iniciarAbismo(); iniciarControles(); iniciarPassivas(); iniciarDisfarce(); iniciarMuralha();

  world.afterEvents.playerSpawn.subscribe(ev => {
    const p = ev.player;
    if (!ev.initialSpawn) return;
    esquecer(p.id); esquecerCfg(p.id);
    depois(20, () => { if (!p.isValid) return; limparNeblina(p); if (p.dimension.id === ABISMO) neblina(p, 'abismo'); });
  });
  world.beforeEvents.playerLeave.subscribe(ev => {
    const id = ev.player.id, s = est(ev.player), d = s.disfarce;
    system.run(() => { fecharDe(id); s.pararApoc?.(); if (d) tente(() => desfazerDisfarce({ isValid: false, id }, d)); esquecer(id); esquecerCfg(id); });
  });
  world.afterEvents.entityDie.subscribe(ev => tente(() => {
    const p = /** @type {any} */ (ev.deadEntity), s = est(p);
    if (s.dominio) fecharDe(p.id);
    if (s.apoc) { s.pararApoc?.(); semNeblina(p, 'apocalipse'); }
    if (s.disfarce) desfazerDisfarce(p); s.escudo = undefined; s.carga = undefined;
  }), { entityTypes: ['minecraft:player'] });
});
