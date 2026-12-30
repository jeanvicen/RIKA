import { world, system, CommandPermissionLevel, CustomCommandStatus, Player } from '@minecraft/server';
import { NS, esquecerCfg } from './config.js';
import { depois, tente } from './util.js';
import { iniciarLimpeza, limparNeblina } from './efeitos.js';
import { iniciarAlvos } from './alvos.js';
import { iniciarEmprestimos } from './emprestimo.js';
import { iniciarSoma } from './base.js';
import { iniciarControles, cancelar } from './controles.js';
import { iniciarPassivas } from './passivas.js';
import { iniciarArsenal, soltarTudo } from './arsenal.js';
import { fecharDe } from './dominios.js';
import { abrirMenu } from './menu.js';
import { registrarLegado, iniciarLegado, voltarDoAbismo } from './legado.js';
import { est, esquecer } from './estado.js';

registrarLegado();
system.beforeEvents.startup.subscribe(ev => {
  ev.customCommandRegistry.registerCommand({ name: NS + ':menu', description: 'Abre o menu dos poderes da Kurokami', permissionLevel: CommandPermissionLevel.Any, cheatsRequired: false }, o => {
    const p = o.sourceEntity;
    if (!(p instanceof Player)) return { status: CustomCommandStatus.Failure };
    system.run(() => { abrirMenu(p); });
    return { status: CustomCommandStatus.Success };
  });
});
world.afterEvents.worldLoad.subscribe(() => {
  iniciarLimpeza(); iniciarAlvos(); iniciarSoma(); iniciarEmprestimos(); iniciarControles(); iniciarPassivas(); iniciarArsenal(); iniciarLegado();

  world.afterEvents.playerSpawn.subscribe(ev => {
    const p = ev.player;
    if (!ev.initialSpawn) return;
    esquecer(p.id); esquecerCfg(p.id);
    depois(20, () => { if (!p.isValid) return; limparNeblina(p); voltarDoAbismo(p); });
  });
  world.beforeEvents.playerLeave.subscribe(ev => {
    const p = ev.player, id = p.id, s = est(p);
    system.run(() => { fecharDe(id); tente(() => cancelar({ isValid: false, id }, s)); tente(() => soltarTudo(p, s)); esquecer(id); esquecerCfg(id); });
  });
  world.afterEvents.entityDie.subscribe(ev => tente(() => {
    const p = /** @type {any} */ (ev.deadEntity), s = est(p);
    fecharDe(p.id); cancelar(p, s); soltarTudo(p, s); limparNeblina(p);
  }), { entityTypes: ['minecraft:player'] });
});
