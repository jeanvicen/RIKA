// Motor no peito, orbe, transformação em etapas, desligar, voltar da morte e a barra na tela.
import { world, system, ItemStack, ItemLockMode, EquipmentSlot, EntityDamageCause } from "@minecraft/server";
import { id, N, st, salva, vivo, agora, tenta, criativo, corta, ocupa, ocupado, quando, seiva, P, respinga, som, treme, tremeTodos, anima, visual, camera, filme, encerra, prende, acima, soma, olhar, frente, alvos, lanca } from "./base.js";
export const FORMAS = { 1: { nome: "Mandíbula", dica: "Serras na cabeça e nos braços" }, 2: { nome: "Patins", dica: "Serras nas pernas: corre patinando", pede: 15 }, 3: { nome: "Carapaça Completa", dica: "Asas: pulo duplo e planar", pede: 40 }, 4: { nome: "Colosso da Seiva", dica: "Gigante de seis serras. Bebe seiva sem parar", chefe: true } };
export const liberada = (p, f) => { const d = st(p).d, x = FORMAS[f]; return d.livre || criativo(p) || (x.chefe ? d.chefe : d.mortes >= (x.pede ?? 0)); };
const eq = (p) => p.getComponent("minecraft:equippable"), bolsa = (p) => p.getComponent("minecraft:inventory").container;
const peito = (p) => eq(p)?.getEquipment(EquipmentSlot.Chest)?.typeId ?? "";
const cria = (n, trava) => { const i = new ItemStack(id(n), 1); i.keepOnDeath = true; i.lockMode = trava; return i; };
const veste = (p, n) => tenta(() => eq(p).setEquipment(EquipmentSlot.Chest, cria(n, n === "motor" ? ItemLockMode.none : ItemLockMode.slot)));
const lerForma = (t) => +(/^njserra:f(\d)f?$/.exec(t)?.[1] ?? 0);
export const ORBES = [id("orbe"), id("orbe_serra")];
export const naMao = (p) => tenta(() => ORBES.includes(bolsa(p).getItem(p.selectedSlotIndex)?.typeId)) ?? false;
// ---------------------------------------------------------------- arruma os itens: um orbe só, do tipo certo, e nada perdido
export function arruma(p) {
  if (!vivo(p)) return; const s = st(p), t = peito(p); s.forma = lerForma(t); const tem = s.temMotor = s.forma > 0 || t === id("motor"), quer = id(s.forma && !s.filme ? "orbe_serra" : "orbe"), c = bolsa(p); let achou = false;
  if (t === id("motor")) { const i = eq(p).getEquipment(EquipmentSlot.Chest); if (!i.keepOnDeath) veste(p, "motor"); }
  for (let i = 0; i < c.size; i++) {
    const x = c.getItem(i); if (!x?.typeId.startsWith(N + ":")) continue;
    if (ORBES.includes(x.typeId)) { if (!tem || achou) c.setItem(i, undefined); else { achou = true; if (x.typeId !== quer) c.setItem(i, cria(quer.slice(N.length + 1), ItemLockMode.inventory)); } }
    else if (lerForma(x.typeId)) c.setItem(i, tem ? undefined : cria("motor", ItemLockMode.none));
    else if (x.typeId === id("motor") && !x.keepOnDeath) c.setItem(i, cria("motor", ItemLockMode.none));
  }
  if (tem && !achou) {
    if (!c.emptySlotsCount) { if (agora() % 100 < 20) p.onScreenDisplay.setActionBar("§eAbra um espaço na mochila: o Orbe Motosserra precisa dele"); return; }
    c.addItem(cria(quer.slice(N.length + 1), ItemLockMode.inventory)); som(p.dimension, "menu", p.location);
    if (!p.getDynamicProperty(id("oi"))) { p.setDynamicProperty(id("oi"), true); p.sendMessage("§6[Besouro-Serra] §fO motor pegou amizade com você. Segure o §6Orbe§f: §eusar§f liga o motor, §eagachar 2x§f abre o painel."); }
  }
}
// ---------------------------------------------------------------- corpo transformado: some com a skin e dá os atributos
const EF = ["invisibility", "speed", "jump_boost", "strength"];
function corpo(p, f) {
  const o = { showParticles: false }; p.addEffect("invisibility", 260, { ...o, amplifier: 0 });
  p.addEffect("speed", 260, { ...o, amplifier: [0, 1, 3, 1, 0][f] }); p.addEffect("jump_boost", 260, { ...o, amplifier: [0, 1, 1, 2, 2][f] });
}
const limpa = (p) => { for (const e of EF) try { p.removeEffect(e); } catch { } };
export function furia(p, t) { const s = st(p); s.furia = Math.max(s.furia, agora() + t); if (s.forma && !peito(p).endsWith("f")) veste(p, `f${s.forma}f`); }
function poe(p, f) { const s = st(p); veste(p, `f${f}`); s.forma = f; s.d.ultima = f; corpo(p, f); arruma(p); salva(p); }
// ---------------------------------------------------------------- TRANSFORMAR
export function transforma(p, f = st(p).d.ultima) {
  const s = st(p), D = p.dimension; if (s.filme || s.ocupa > agora()) return; if (!liberada(p, f)) f = 1;
  if (s.forma === f) return;
  if (s.forma) return troca(p, f);
  if (peito(p) !== id("motor")) return p.onScreenDisplay.setActionBar("§eVista o Motor do Ronco primeiro");
  if (!p.isOnGround || p.isInWater) return p.onScreenDisplay.setActionBar("§eFique com os pés no chão para puxar a corda");
  for (const q of [EquipmentSlot.Head, EquipmentSlot.Legs, EquipmentSlot.Feet]) if (eq(p).getEquipment(q)) { p.sendMessage("§7[Besouro-Serra] Dica: tire capacete, calça e bota, senão eles aparecem por cima da carapaça."); break; }
  corta(p); const yaw = p.getRotation().y, l = p.location; let peca;
  const fim = () => { const j = st(p); poe(p, f); system.runTimeout(() => tenta(() => peca?.isValid && peca.remove()), 3); anima(p, "nada", .15); furia(p, 24); seiva(p, 10); j.ocupa = agora() + 4; };
  if (s.d.pula) { som(D, "pega", l); P(D, "onda", l, "brasa", 1, 4); P(D, "fagulha", acima(l, 1), "brasa", 16, .5); treme(p, .5, .4); return fim(); }
  p.teleport(l, { rotation: { x: 0, y: yaw } }); const peitoL = () => soma(acima(p.location, 1.25), olhar(p), .35), faisca = (n = 6) => P(D, "fagulha", peitoL(), "brasa", n, .15), fumaca = (n = 4) => P(D, "fumo", peitoL(), "fumo", n, .2);
  const placa = (t, y, n = 5) => [t, () => { som(D, "placa", p.location, .7, .9 + Math.random() * .4); P(D, "fagulha", acima(p.location, y), "brasa", n, .35); respinga(D, acima(p.location, y), 4); treme(p, .22, .15); }];
  filme(p, 130, [
    [1, () => { anima(p, "partida", 0); camera(p, 24, 2.3, 1.35, .01, 1.25); som(D, "coracao", l, .8); p.onScreenDisplay.setActionBar("§7Pule ou agache para pular a cena"); }],
    [12, () => camera(p, 10, 1.9, 1.3, .5, 1.2)],
    [13, () => { som(D, "engasga", l); faisca(4); fumaca(3); treme(p, .15, .2); }], [26, () => { som(D, "engasga", l, 1, 1.12); faisca(7); fumaca(4); treme(p, .22, .25); }], [28, () => camera(p, -28, 2.1, 1.15, .6, 1.25)],
    [40, () => { som(D, "pega", l); faisca(14); fumaca(7); treme(p, .6, .5); P(D, "clarao", peitoL(), "brasa", 1, 1.1); }], [42, () => camera(p, -12, 3.4, 1.5, .4, 1.1)],
    [50, () => { anima(p, "surge", 0); peca = visual(D, "cena", p.location, yaw, 95, { forma: f }); som(D, "rasga", l); camera(p, 30, 3.1, .7, .7, .9); }],
    placa(57, 1.1, 8), placa(62, 1.3), placa(65, 1.3), placa(67, .9), placa(69, .9), placa(70, .4), placa(72, .4), [74, () => camera(p, 8, 1.9, 1.9, .5, 1.5)], placa(76, 1.7, 9),
    [84, () => { som(D, "impacto", l); som(D, "pega", l, 1, .85); P(D, "onda", l, "brasa", 1, 6); P(D, "onda", acima(l, .1), "rubi", 1, 4); P(D, "fagulha", acima(l, 1.6), "brasa", 22, .6); respinga(D, acima(l, 1.4), 16); P(D, "clarao", acima(l, 1.4), "brasa", 1, 2.4); tremeTodos(D, l, 16, .9, .6); camera(p, 0, f === 4 ? 6.5 : 4.2, .5, .18, f === 4 ? 2 : 1.4); for (const e of alvos(p, l, 5)) lanca(e, e.location.x - l.x, e.location.z - l.z, 1.4, .4); }],
    ...[88, 92, 96, 100].map((t) => [t, () => { P(D, "fagulha", acima(l, 2.1), "brasa", 6, .5); treme(p, .3, .2); }]), [90, () => camera(p, 45, f === 4 ? 6.5 : 4, .8, 1.1, f === 4 ? 2 : 1.3)],
    [109, () => { som(D, "acelera", l); P(D, "fumo", l, "poeira", 8, .8); camera(p, 18, f === 4 ? 6 : 3.2, 1.1, .5, f === 4 ? 1.9 : 1.2); }], [122, () => camera(p, 180, 3.6, 2, .4, 1.5)],
  ], fim, { some: true });
}
function troca(p, f) {   // já ligado: muda de forma sem repetir o filme inteiro
  const D = p.dimension, l = p.location; corta(p); ocupa(p, 24); anima(p, "pousa"); som(D, "rasga", l); som(D, "pega", l, .9, 1.1); treme(p, .5, .4);
  quando(p, 5, () => { poe(p, f); furia(p, 26); P(D, "onda", l, "brasa", 1, 4.5); P(D, "fagulha", acima(l, 1.2), "brasa", 18, .6); respinga(D, acima(l, 1.2), 10); });
}
export function desliga(p, rapido = false) {
  const s = st(p), D = p.dimension; if (!s.forma) return; if (s.filme) encerra(p); corta(p); const fim = () => { veste(p, "motor"); s.forma = 0; s.furia = 0; limpa(p); arruma(p); };
  if (rapido) return fim();
  ocupa(p, 40); anima(p, "desliga"); som(D, "desliga", p.location); salva(p); P(D, "fumo", acima(p.location, 1.2), "fumo", 6, .4);
  quando(p, 20, () => P(D, "fumo", acima(p.location, 1), "fumo", 12, .6)); quando(p, 24, () => { P(D, "lasca", acima(p.location, 1), "fumo", 12, .5); som(D, "placa", p.location, .8, .7); fim(); });
  s.garante = agora() + 30;
}
// ---------------------------------------------------------------- dano recebido: cena protege, queda pesa menos, golpe fatal vira volta
world.beforeEvents.entityHurt.subscribe((ev) => {
  const p = ev.hurtEntity; if (p?.typeId !== "minecraft:player") return; const s = st(p);
  if (s.filme?.seguro || s.intoca > agora()) { ev.cancel = true; return; }
  if (!s.forma) return; const c = ev.damageSource.cause;
  if (c === EntityDamageCause.fall) { if (s.forma > 2) { ev.cancel = true; return; } ev.damage *= .5; }
  const v = p.getComponent("minecraft:health").currentValue; if (ev.damage < v || c === EntityDamageCause.void || c === EntityDamageCause.selfDestruct || c === EntityDamageCause.override) return;
  if (s.d.seiva < 40 || agora() - s.reviveT < 1200) return;
  ev.cancel = true; s.reviveT = agora(); s.intoca = agora() + 50; system.run(() => tenta(() => revive(p)));
});
function revive(p) {
  const s = st(p), D = p.dimension; corta(p); if (s.filme) encerra(p); seiva(p, -40); ocupa(p, 44); anima(p, "revive", 0); som(D, "engasga", p.location); som(D, "coracao", p.location); respinga(D, acima(p.location, 1), 14); treme(p, .6, .4); p.getComponent("minecraft:health").setCurrentValue(4); p.extinguishFire?.();
  p.onScreenDisplay.setTitle("§cO MOTOR PEGOU DE NOVO", { fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 10, subtitle: "§7-40 de seiva" });
  quando(p, 24, () => { som(D, "pega", p.location); furia(p, 40); const l = p.location; P(D, "onda", l, "rubi", 1, 6); P(D, "fagulha", acima(l, 1.4), "brasa", 20, .6); respinga(D, acima(l, 1.2), 14); tremeTodos(D, l, 14, .8, .5); const h = p.getComponent("minecraft:health"); h.setCurrentValue(Math.max(h.currentValue, h.effectiveMax * .6)); for (const e of alvos(p, l, 6)) lanca(e, e.location.x - l.x, e.location.z - l.z, 1.6, .45); });
}
// ---------------------------------------------------------------- relógio
const barra = (v, cor) => { const n = Math.round(v / 10); return cor + "█".repeat(n) + "§8" + "█".repeat(10 - n); };
export const NOMES = {};
system.runInterval(() => {
  const t = agora();
  for (const p of world.getAllPlayers()) tenta(() => {
    const s = st(p);
    if (t % 20 === 0) { arruma(p); if (s.forma) { corpo(p, s.forma); if (s.forma === 4 && !criativo(p) && seiva(p, -1.5) <= 0) { p.onScreenDisplay.setActionBar("§cAcabou a seiva: o Colosso encolheu"); troca(p, 3); } } if (t % 200 === 0) salva(p); }
    if (s.garante && s.garante < t) { s.garante = 0; if (s.forma) desliga(p, true); }
    if (!s.forma) return;
    if (s.furia && s.furia <= t) { s.furia = 0; if (peito(p).endsWith("f")) veste(p, `f${s.forma}`); }
    if (s.d.motor && !s.filme && t % 40 === 0 && !p.isSneaking) som(p.dimension, s.furia ? "cheia" : "lenta", p.location, s.furia ? .5 : .3);
    if (t % 5 === 0 && !s.filme && !(s.aviso > t)) p.onScreenDisplay.setActionBar(`§cSeiva ${barra(s.d.seiva, "§c")} §f${Math.floor(s.d.seiva)}  §6${NOMES[s.d.golpe] ?? ""}${t - s.reviveT < 1200 ? "  §8volta em " + Math.ceil((1200 - t + s.reviveT) / 20) + "s" : ""}`);
  });
}, 1);
export const avisa = (p, m, t = 30) => { st(p).aviso = agora() + t; p.onScreenDisplay.setActionBar(m); };
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => tenta(() => { const s = st(p); s.filme = undefined; s.ocupa = 0; prende(p, false); p.camera.clear(); corta(p); if (!initialSpawn && lerForma(peito(p))) { s.forma = lerForma(peito(p)); desliga(p, true); } arruma(p); }));
world.beforeEvents.playerLeave.subscribe(({ player }) => salva(player));
system.run(() => { for (const p of world.getAllPlayers()) tenta(() => { prende(p, false); p.camera.clear(); arruma(p); }); });
