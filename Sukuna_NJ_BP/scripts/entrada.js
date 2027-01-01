// Boas-vindas: quem entra no mundo vê quem fez esta versão e o Instagram
import { world, system } from '@minecraft/server';
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
  if (!initialSpawn) return;
  system.runTimeout(() => {
    try {
      if (!p.isValid()) return;
      p.onScreenDisplay.setTitle('§4§lSUKUNA', { subtitle: '§fInstagram: §d@0neajx', fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 20 });
      p.sendMessage('§4§lSukuna: 20 Dedos§r §7criado por §d@0neajx\n§7Me segue no Instagram: §d§l@0neajx§r\n§7Dedos: §f/function sukuna/kit§7   Menu: §f/function sukuna/menu');
      p.playSound('njsukuna.selo', { volume: 0.7, pitch: 0.8 });
    } catch { }
  }, 80);
});
