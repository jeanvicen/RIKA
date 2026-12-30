// Arsenal Infinito NJ — criado por 0neajx
import { world, system, InputButton, ButtonState, EntitySwingSource } from "@minecraft/server";
import { carregaConfig } from "./config.js";
import { NS, DOMINIO } from "./util.js";
import { ativos, minhas, aperta, seguraGatilho, dispensa, tiqueFormacao, tiraGatilho } from "./formacao.js";
import { tiqueKatana, fiscaliza, barraColeta, decola, guarda, noAr, voando, ESTADO, ITEM as KATANA, esqueceKatana } from "./katana.js";
import { sessoes, sessaoDe, salva, tiqueDominio, participa, devolve, limpaJogador, noDominio, saiuDoJogo } from "./dominio.js";
import { agachou, esquece } from "./entrada.js";
import { menu } from "./menu.js";
import { CRISTAL, usaCristal, fiscalizaDono, esqueceDono, dica } from "./dono.js";

const GATILHO = `${NS}:gatilho`;
system.beforeEvents.startup.subscribe((ev) => { ev.dimensionRegistry.registerCustomDimension(DOMINIO); });
world.afterEvents.worldLoad.subscribe(() => {
  carregaConfig();
  for (const d of ["overworld", "nether", "the_end", DOMINIO]) try { for (const e of world.getDimension(d).getEntities({ families: [NS] })) if (!minhas.has(e.id)) e.remove(); } catch { /* dimensão fechada */ }
});
// entidade do addon que ficou de uma sessão anterior
world.afterEvents.entityLoad.subscribe(({ entity }) => { if (entity.isValid && entity.typeId.startsWith(`${NS}:`)) system.runTimeout(() => { if (entity.isValid && !minhas.has(entity.id)) entity.remove(); }, 2); });

// ---------- agachadas ----------
const acao = (p) => async (n, descendo) => {
  if (n === 2) { if (!descendo && !sessaoDe(p)) { if (p.getDynamicProperty(ESTADO) === "oculto") dica(p); else decola(p); } return; }
  const voava = descendo || noAr(p), mexeu = await menu(p);
  if (voava && !mexeu && p.isValid && !p.isOnGround && !sessaoDe(p)) decola(p);          // escolheu a arma no ar? volta pra katana
};
world.afterEvents.playerButtonInput.subscribe(({ player }) => agachou(player, acao(player)), { buttons: [InputButton.Sneak], state: ButtonState.Pressed });

// ---------- gatilho ----------
const toque = (p) => { if (sessaoDe(p)) salva(p); else aperta(p); };
const segura = (p, sim) => { const s = sessaoDe(p); if (s) { s.segura = sim; if (sim) salva(p); } else { seguraGatilho(p, sim); if (sim) aperta(p); } };
world.afterEvents.playerSwingStart.subscribe(({ player }) => { if (ativos.has(player.id) || sessaoDe(player)) toque(player); }, { swingSource: EntitySwingSource.Attack });
world.afterEvents.itemUse.subscribe(({ source, itemStack }) => { if (itemStack.typeId === GATILHO) toque(source); else if (itemStack.typeId === CRISTAL) usaCristal(source); else if (itemStack.typeId === KATANA) menu(source); });
world.afterEvents.itemStartUse.subscribe(({ source, itemStack }) => { if (itemStack.typeId === GATILHO) segura(source, true); });
const solta = (ev) => { if (!ev.itemStack || ev.itemStack.typeId === GATILHO) segura(ev.source, false); };
world.afterEvents.itemStopUse.subscribe(solta);
world.afterEvents.itemReleaseUse.subscribe(solta);

// ---------- vida do jogador ----------
world.beforeEvents.entityItemPickup.subscribe(barraColeta);
world.afterEvents.playerSpawn.subscribe(({ player }) => {
  if (!sessaoDe(player)) {
    if (!ativos.has(player.id)) tiraGatilho(player);
    if (!participa(player.id) || !noDominio(player)) { limpaJogador(player); devolve(player); }
  }
});
world.afterEvents.entityDie.subscribe(({ deadEntity }) => {
  if (deadEntity.typeId !== "minecraft:player") return;
  const p = /** @type {import("@minecraft/server").Player} */ (deadEntity);
  dispensa(p, true); guarda(p);
});
world.beforeEvents.playerLeave.subscribe(({ player }) => {
  const id = player.id, s = ativos.get(id);
  system.run(() => { ativos.delete(id); if (s?.ent?.isValid) { minhas.delete(s.ent.id); s.ent.remove(); } guarda(player, id); saiuDoJogo(id); esquece(id); esqueceDono(id); esqueceKatana(id); });
});

// ---------- laço principal ----------
let avisos = 0;
const seguro = (f) => { try { return f(); } catch (e) { if (avisos++ < 20) console.warn(`[Arsenal NJ] ${e}\n${e?.stack ?? ""}`); return undefined; } };
system.runInterval(() => {
  const t = system.currentTick;
  for (const p of world.getAllPlayers()) {
    if (!p.isValid) continue;
    if (seguro(() => tiqueKatana(p))) seguro(() => agachou(p, acao(p), true));
    seguro(() => tiqueFormacao(p, voando(p)));
    if (t % 5 === 2) seguro(() => fiscalizaDono(p, t % 20 === 12));
    if (t % 20 === 7) seguro(() => fiscaliza(p));
  }
  for (const s of [...sessoes.values()]) seguro(() => tiqueDominio(s));
}, 1);
