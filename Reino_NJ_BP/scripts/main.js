// REINO DA NOITE, protótipo. Criado por 0neajx.
import { world, system, ItemStack } from "@minecraft/server";
import { NS, OLHO, ZUMBI, RASTRO, carrega } from "./config.js";
import { tentar } from "./util.js";
import { desenhaHud } from "./ruido.js";
import { adota, carregaFrota, salvaFrota, situacao, tique } from "./cerebro.js";
import { medindo, passoTeste } from "./medidor.js";
import "./menu.js";

world.afterEvents.worldLoad.subscribe(() => {
  carrega(); carregaFrota();
  for (const d of ["overworld", "nether", "the_end"]) for (const type of [RASTRO, ZUMBI]) tentar(() => world.getDimension(d).getEntities({ type }).forEach((e) => tentar(() => adota(e))));
  system.runInterval(() => { tique(); passoTeste(); }, 1);
  system.runInterval(() => { if (!medindo()) desenhaHud(situacao); }, 10);
  system.runInterval(() => tentar(salvaFrota), 600);
});

world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
  if (!initialSpawn || p.getDynamicProperty(NS + "recebeu")) return;
  system.runTimeout(() => tentar(() => {
    p.getComponent("minecraft:inventory")?.container?.addItem(new ItemStack(OLHO, 1)); p.setDynamicProperty(NS + "recebeu", true);
    p.sendMessage("§6[Reino da Noite] §fProtótipo por 0neajx. Use o §6Olho do Reino§f e toque em §6Medir travamento§f.");
  }), 40);
});
