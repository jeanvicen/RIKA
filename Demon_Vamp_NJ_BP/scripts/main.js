// Demon Vamp: começa fraca, mata, rouba a alma e o poder do mob, e vai ficando monstruosa. Por @0neajx
import { world, system, ItemStack, EquipmentSlot } from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";
import { PODERES, poderesDe, almasDoMob, almasPara, NIVEL_MAX } from "./dados.js";
import { N, tentar, ehEspada, naMao, acha, ler, grava, bolsa, titulo } from "./espada.js";
import { USAR, part } from "./poderes.js";

const JOG = "minecraft:player", T = () => system.currentTick;
const estado = new Map(), est = (p) => { let s = estado.get(p.id); if (!s) estado.set(p.id, (s = { recarga: {}, curou: 0, tick: -1, demon: 0 })); return s; };
const barra = (p, t) => tentar(() => p.onScreenDisplay.setActionBar(t));
const som = (p, n, pitch = 1, volume = 1) => tentar(() => p.dimension.playSound(n, p.location, { pitch, volume }));
const PECAS = [["Head", "elmo"], ["Chest", "peito"], ["Legs", "calca"], ["Feet", "bota"]];
const armadura = (p) => { const e = p.getComponent("minecraft:equippable"); return PECAS.every(([s, n]) => e?.getEquipment(EquipmentSlot[s])?.typeId === N + n); };

// ---------------------------------------------------------------- sugar vida e efeitos do golpe
/* quem a espada feriu nos últimos 30 s: assim a morte por veneno, fogo ou queda também conta como alma (o Wither demora 10 s só morrendo) */
const marcas = new Map();
const fichaDe = (e) => tentar(() => ({ tipo: e.typeId, nome: e.typeId === JOG ? { text: e.name } : { translate: e.localizationKey }, vida: e.getComponent("minecraft:health")?.effectiveMax ?? 20, familias: e.getComponent("minecraft:type_family")?.getTypeFamilies() ?? [] }), { tipo: "?", nome: { text: "?" }, vida: 20, familias: [] });

function suga(p, alvo, dano, d) {
  const h = p.getComponent("minecraft:health"), s = est(p); if (!h || h.currentValue <= 0) return;
  if (s.tick !== T()) { s.tick = T(); s.curou = 0; }
  const quer = Math.max(1, dano * d.roubo * (s.demon > T() ? 2 : 1) * (armadura(p) ? 1.5 : 1)), cura = Math.min(quer, 10 - s.curou, h.effectiveMax - h.currentValue);   // no máximo 5 corações de uma vez
  if (cura > 0) { s.curou += cura; h.setCurrentValue(h.currentValue + cura); }
  tentar(() => { const a = alvo.location, b = p.location; for (let k = 0; k <= 4; k++) part(p.dimension, "alma", { x: a.x + ((b.x - a.x) * k) / 4, y: a.y + 1 + ((b.y - a.y) * k) / 4, z: a.z + ((b.z - a.z) * k) / 4 }); });
}

world.afterEvents.entityHurt.subscribe(({ hurtEntity: alvo, damage, damageSource: f }) => tentar(() => {
  const p = f.damagingEntity; if (p?.typeId !== JOG || p.id === alvo.id || damage <= 0) return;
  const item = naMao(p); if (!item) return;
  const d = ler(item); marcas.set(alvo.id, { dono: p.id, ate: T() + 600, ficha: fichaDe(alvo) });
  suga(p, alvo, damage, d);
  for (const x of d.poderes) { const q = PODERES[x]; if (q.quando !== "golpe") continue; tentar(() => { if (q.fogo) alvo.setOnFire(q.fogo); else alvo.addEffect(q.efeito[0], q.efeito[1] * 20, { amplifier: q.efeito[2] }); }); }
}));

// ---------------------------------------------------------------- matar: alma, nível e poder novo
world.afterEvents.entityDie.subscribe(({ deadEntity: morto, damageSource: f }) => tentar(() => {
  const m = marcas.get(morto.id); marcas.delete(morto.id);
  let p = f.damagingEntity; if (p?.typeId !== JOG || !naMao(p)) p = m && m.ate > T() ? world.getAllPlayers().find((x) => x.id === m.dono) : undefined;
  if (!p || p.id === morto.id) return;
  const ficha = m?.ficha ?? fichaDe(morto); if (!ficha.vida || ["minecraft:armor_stand"].includes(ficha.tipo)) return;
  colhe(p, ficha);
}));

function colhe(p, ficha) {
  const onde = acha(p); if (!onde) return;
  const d = ler(onde.item), antes = d.nivel, ganho = almasDoMob(ficha.vida), novos = poderesDe(ficha.tipo, ficha.familias).filter((x) => !d.poderes.includes(x));
  d.almas += ganho; d.mortes++; d.poderes.push(...novos); d.ativo ??= novos.find((x) => PODERES[x].quando === "usar");
  grava(onde, d);
  const prox = d.nivel < NIVEL_MAX ? ` §8| §7${d.almas} de ${almasPara(d.nivel + 1)}` : "";
  barra(p, { rawtext: [{ text: `§c+${ganho} ${ganho > 1 ? "almas" : "alma"} §7(` }, ficha.nome, { text: `§r§7) §8| §fNível ${d.nivel} §8| §cDano ${d.dano}${prox}` }] });
  som(p, "random.orb", 0.6, 0.6);
  for (const x of novos) { const q = PODERES[x]; p.sendMessage({ rawtext: [{ text: "§4[Demon Vamp] §cPoder roubado de §f" }, ficha.nome, { text: `§r§c: §e${q.nome}§7. ` + { sempre: "Vale com a espada na mão.", golpe: "Sai em cada golpe.", usar: "Use a espada pra soltar. Agache e use pra escolher." }[q.quando] }] }); }
  if (novos.length) som(p, "mob.wither.spawn", 1.8, 0.25);
  if (d.nivel > antes) { som(p, "random.levelup", 0.7); for (let i = 0; i < 10; i++) part(p.dimension, "sangue", { x: p.location.x + Math.cos(i) * 0.9, y: p.location.y + 0.2 + i * 0.18, z: p.location.z + Math.sin(i) * 0.9 }); }
  if (d.nivel >= NIVEL_MAX && !d.premio) premia(p, onde, d);
}

/* nível 100: uma vez por espada */
function premia(p, { c, i }, d) {
  d.premio = true; grava({ c, i, item: c.getItem(i) }, d);
  for (const n of ["cristal", ...PECAS.map((x) => x[1])]) { const sobra = bolsa(p).addItem(new ItemStack(N + n, 1)); if (sobra) p.dimension.spawnItem(sobra, p.location); }
  tentar(() => p.onScreenDisplay.setTitle("§4DEMON VAMP", { subtitle: "§cA espada despertou", fadeInDuration: 8, stayDuration: 60, fadeOutDuration: 14 }));
  p.sendMessage("§4[Demon Vamp] §cNível 100! §7Você ganhou o §cCristal Demon§7 e a §cArmadura Demoníaca§7 completa."); som(p, "mob.enderdragon.growl", 0.8);
}

// ---------------------------------------------------------------- botão de usar
function solta(p, item) {
  const d = ler(item), q = PODERES[d.ativo]; if (!q) return barra(p, "§7Ela ainda não tem poder de soltar. Mate um esqueleto, creeper, blaze...");
  const s = est(p), falta = (s.recarga[d.ativo] ?? 0) - T(); if (falta > 0) return barra(p, `§c${q.nome}§7 volta em ${Math.ceil(falta / 20)} s`);
  if (USAR[d.ativo](p, d.dano) === false) return barra(p, `§c${q.nome}§7: mire em alguém ou num lugar livre`);
  s.recarga[d.ativo] = T() + q.recarga * 20; barra(p, `§c${q.nome}`);
}

async function painel(p, tentativas = 20) {
  const item = naMao(p); if (!item) return; const d = ler(item), lista = (q) => d.poderes.filter((x) => PODERES[x].quando === q), nomes = (q) => lista(q).map((x) => PODERES[x].nome).join(", ") || "nenhum ainda", ativos = lista("usar");
  const f = new ActionFormData().title(titulo(d.nivel)).body([`§cNível ${d.nivel}§r de ${NIVEL_MAX}   Dano §c${d.dano}§r   Mortes ${d.mortes}`, d.nivel < NIVEL_MAX ? `Almas: ${d.almas} de ${almasPara(d.nivel + 1)} pro próximo nível` : `Almas: ${d.almas}`, `Suga ${Math.round(d.roubo * 100)}% do dano como vida`, "", `§cNa mão:§r ${nomes("sempre")}`, `§cNo golpe:§r ${nomes("golpe")}`, "", ativos.length ? "§cEscolha o poder do botão:" : "Ainda sem poder de soltar. Mate um esqueleto, creeper, blaze..."].join("\n"));
  for (const x of ativos) f.button((x === d.ativo ? "§4> " : "") + PODERES[x].nome + `\n§8recarga ${PODERES[x].recarga} s`);
  f.button("Fechar");
  const r = await f.show(p); if (r.canceled) { if (r.cancelationReason === FormCancelationReason.UserBusy && tentativas > 0 && p.isValid) system.runTimeout(() => painel(p, tentativas - 1).catch(() => {}), 5); return; }
  const x = ativos[r.selection], onde = acha(p); if (!x || !onde) return;
  const e = ler(onde.item); e.ativo = x; grava(onde, e); barra(p, `§7No botão: §c${PODERES[x].nome}`);
}

const DEMON = 30, DESCANSO = 60;
function cristal(p) {
  const s = est(p), falta = (s.demonVolta ?? 0) - T(); if (falta > 0) return barra(p, s.demon > T() ? `§cForma Demon§7: ${Math.ceil((s.demon - T()) / 20)} s` : `§cCristal Demon§7 volta em ${Math.ceil(falta / 20)} s`);
  s.demon = T() + DEMON * 20; s.demonVolta = T() + (DEMON + DESCANSO) * 20;
  for (const [e, a] of [["strength", 2], ["speed", 1], ["resistance", 1]]) p.addEffect(e, DEMON * 20, { amplifier: a, showParticles: false });
  som(p, "mob.warden.roar", 1.2); tentar(() => p.onScreenDisplay.setTitle("§4FORMA DEMON", { subtitle: "§c30 segundos, sugando o dobro de vida", fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 10 }));
}

world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => tentar(() => {
  if (itemStack?.typeId === N + "cristal") return cristal(p);
  if (!ehEspada(itemStack?.typeId)) return;
  const item = naMao(p); if (!item) return;
  if (p.isSneaking) painel(p).catch((e) => console.warn("[Demon Vamp] painel: " + e)); else solta(p, item);
}));

// ---------------------------------------------------------------- poderes que valem com a espada na mão
/* só renova perto do fim: renovar sempre zera o relógio da regeneração e ela nunca cura */
function efeito(p, id, amplifier, dur = 130, renova = 30) { const e = p.getEffect(id); if (e && (e.amplifier > amplifier || (e.amplifier === amplifier && e.duration > renova))) return; p.addEffect(id, dur, { amplifier, showParticles: false }); }
system.runInterval(() => {
  for (const p of world.getAllPlayers()) tentar(() => {
    if (est(p).demon > T()) for (let i = 0; i < 4; i++) part(p.dimension, "sangue", { x: p.location.x + Math.random() * 1.4 - 0.7, y: p.location.y + Math.random() * 1.8, z: p.location.z + Math.random() * 1.4 - 0.7 });
    if (armadura(p)) efeito(p, "fire_resistance", 0);
    const item = naMao(p); if (!item) return; const d = ler(item);
    if (!item.getLore().length) { const onde = acha(p); grava(onde, d); }   // recém-feita: escreve a ficha dela
    for (const x of d.poderes) { const e = PODERES[x].quando === "sempre" && PODERES[x].efeito; if (e) efeito(p, e[0], e[1] + (e[2] && d.nivel >= 60 ? 1 : 0), ...(e[0] === "night_vision" ? [400, 240] : [])); }
    if (d.poderes.includes("fartura") && T() % 100 < 10) p.addEffect("saturation", 1, { amplifier: 0, showParticles: false });
    if (d.poderes.includes("pluma") && !p.isOnGround && !p.isGliding && !p.isSneaking && p.getVelocity().y < -0.7) p.addEffect("slow_falling", 20, { showParticles: false });
  });
}, 10);
system.runInterval(() => { for (const [id, m] of marcas) if (m.ate < T()) marcas.delete(id); }, 400);
world.afterEvents.playerLeave.subscribe(({ playerId }) => estado.delete(playerId));
