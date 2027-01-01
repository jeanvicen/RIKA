// Criador da Existência: quinze poderes num Núcleo só. Poder de Deus, vida de gente: dá pra morrer. Por @0neajx
import { world, system, EquipmentSlot, EntitySwingSource } from "@minecraft/server";
import { N, JOG, GENESIS, T, tentar, barra, som, part, vivas, ehObra, sobe } from "./base.js";
import { PODERES, ativo, escolhe, solta } from "./poderes.js";
import { menu } from "./menu.js";
import { protege, quebra, silenciados } from "./forca.js";
import { preve, anotaMorte, esqueceVida } from "./vida.js";
import { congelado, destrava, devolveRegras, solteTempo, anotaTempo, esqueceTempo } from "./tempo.js";
import { esqueceGenesis } from "./cosmos.js";

const NUCLEO = N + "nucleo";
const naMao = (p) => tentar(() => p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId === NUCLEO, false);
system.beforeEvents.startup.subscribe((ev) => ev.dimensionRegistry.registerCustomDimension(GENESIS));

// ---- usar solta o poder; agachar e usar abre o menu; agachar e bater no ar troca o modo
world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => { if (itemStack?.typeId !== NUCLEO || p.typeId !== JOG) return; if (p.isSneaking) menu(p).catch((e) => console.warn("[Criador] menu: " + e)); else solta(p); });
world.afterEvents.playerSwingStart.subscribe(({ player: p }) => { if (!p.isSneaking || !naMao(p)) return; const [q, m] = ativo(p), i = (q.modos.indexOf(m) + 1) % q.modos.length; escolhe(p, q.id, q.modos[i].id); som(p.dimension, "tique", p.location, .6, 1.4); }, { swingSource: EntitySwingSource.Attack });
/* pra mapas com comando: /scriptevent criador:usar energia planeta */
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceEntity: p }) => { if (id !== N + "usar" || p?.typeId !== JOG) return; const [a, b] = message.trim().split(/\s+/); if (escolhe(p, a, b)) solta(p); else p.sendMessage("§c[Criador] §7Poderes: " + PODERES.map((q) => `${q.id} (${q.modos.map((m) => m.id).join(", ")})`).join("; ")); });

// ---- dano: barreira e previsão seguram golpe; fora isso, o Criador apanha como qualquer um
world.beforeEvents.entityHurt.subscribe((ev) => tentar(() => { const f = ev.damageSource.damagingEntity; if (f && congelado(f.id)) { ev.cancel = true; return; } if (protege(ev)) return; preve(ev); }));
world.afterEvents.entityDie.subscribe(({ deadEntity: e }) => { anotaMorte(e); if (e.typeId === JOG) { solteTempo(e.id); quebra(e.id, false); } esqueceTempo(e.id); });

// ---- limpeza: efeito que sobrou de um mundo fechado some
const MORA = new Set([N + "guardiao"]);
const limpa = (e) => tentar(() => { if (e.isValid && ehObra(e) && !MORA.has(e.typeId) && !vivas.has(e.id)) e.remove(); });
world.afterEvents.worldLoad.subscribe(() => { devolveRegras(true); tentar(() => { if (world.tickingAreaManager.hasTickingArea(N + "nasce")) world.tickingAreaManager.removeTickingArea(N + "nasce"); }); for (const d of ["overworld", "nether", "the_end", GENESIS]) tentar(() => { for (const e of world.getDimension(d).getEntities()) limpa(e); }); });
world.afterEvents.entityLoad.subscribe(({ entity }) => { if (tentar(() => ehObra(entity), false)) system.runTimeout(() => limpa(entity), 2); });
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => tentar(() => { destrava(p); if (initialSpawn) for (const n of ["divina", "ruptura", "genesis"]) tentar(() => p.runCommand(`fog @s remove criador_${n}`)); if (initialSpawn) p.camera.clear(); }));
world.beforeEvents.playerLeave.subscribe(({ player }) => { const id = player.id; system.run(() => { solteTempo(id, false); quebra(id, false); esqueceVida(id); esqueceTempo(id); esqueceGenesis(id); silenciados.delete(id); }); });

// ---- mostra o poder escolhido ao pegar o Núcleo
const segurando = new Set();
system.runInterval(() => {
  const donos = []; for (const p of world.getAllPlayers()) { if (!naMao(p)) { segurando.delete(p.id); continue; } donos.push(p); if (!segurando.has(p.id)) { segurando.add(p.id); const [q, m] = ativo(p); barra(p, `§6${q.nome} §8| §f${m.nome}\n§7Agache e use pra abrir o menu`); } if (T() % 20 === 0) part(p.dimension, "brilho", sobe(p.location, 1)); }
  anotaTempo(donos);
}, 10);
