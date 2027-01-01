// Besouro-Serra NJ: mod original por @0neajx. Aqui só os comandos do orbe; cada assunto tem o seu arquivo.
import { world, system, InputButton, ButtonState } from "@minecraft/server";
import { st, agora, tenta, encerra, esquece } from "./base.js";
import "./andar.js";
import { ORBES, naMao, transforma } from "./forma.js";
import { solta } from "./golpes.js";
import "./bichos.js";
import { painel } from "./painel.js";
const pulaCena = (p) => { const f = st(p).filme; if (f && agora() - f.ini > 10) { encerra(p); return true; } return !!f; };
world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => { if (p.typeId !== "minecraft:player" || !ORBES.includes(itemStack.typeId)) return; tenta(() => { const s = st(p); if (pulaCena(p) || s.painel) return; if (s.usou > agora() - 4) return; s.usou = agora(); s.forma ? solta(p) : transforma(p); }); });
world.afterEvents.playerButtonInput.subscribe(({ player: p, button }) => tenta(() => {
  if (pulaCena(p) || button !== InputButton.Sneak || !naMao(p)) return;
  const s = st(p), t = agora(); if (t - (s.agacha ?? -99) <= 14 && !s.painel) { s.agacha = -99; s.painel = true; system.runTimeout(() => painel(p).catch((e) => console.warn("[Besouro-Serra] painel: " + e)).finally(() => { s.painel = false; }), 2); } else s.agacha = t;
}), { state: ButtonState.Pressed });
world.afterEvents.playerLeave.subscribe(({ playerId }) => esquece(playerId));
