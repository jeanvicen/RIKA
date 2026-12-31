// O corpo dele: postura, andar, correr, pular, cair, voar, segurar a espada e correr de quatro na fúria.
import { world, system, InputButton, ButtonState } from "@minecraft/server";
import { corpoLuz, pet, N, est, tentar, desperto, cfg, mao, veste, jogadores, gesto, fx, som, acima, frente, soma, norm, sub, aviso, defesa, sorte, dist, cada, linha, paraLonge, empurrar, achaChao, bloco } from "./nucleo.js";
import { GESTOS, ARMAS } from "./dados.js";
import { nua, corDe, tinta, segura } from "./bainha.js";
import { voando, velocidadeDoVoo, deixaVoar } from "./voo.js";
import { mortal } from "./hashira.js";

export const ehLamina = (id) => /^njsakura:espada_(sakura|viva)/.test(id ?? "");
export const ehSamurai = (id) => /^njsakura:espada_samurai/.test(id ?? "");
/** qual das outras armas é esta (lâmina inversa, adagas, martelo, foice ou cajado) */
export const armaDe = (id) => { const k = (id ?? "").replace(N, ""); return ARMAS[k] ? k : undefined; };
const J = "animation.njsakura.j.";
const toca = (p, nome, op) => tentar(() => p.playAnimation(J + nome, op), "animação " + nome);
/** quem está perto e ainda não recebeu os laços dele: recebe agora, sem reiniciar para os outros */
function plateia(p, visto) { const novos = []; const aqui = new Set(); for (const q of p.dimension.getPlayers({ location: p.location, maxDistance: 72 })) { aqui.add(q.id); if (!visto.has(q.id)) novos.push(q); } visto.clear(); for (const q of aqui) visto.add(q); return novos; }
/** postura contínua. uma sai aos poucos enquanto a outra entra: nunca há tranco na troca */
export function laco(p, nome) {
  const s = est(p), t = system.currentTick;
  if (s.laco === nome) { if (t >= s.lacoAte) { s.lacoAte = t + 30; const l = plateia(p, s.laco1); if (l.length) toca(p, nome, { controller: "njsakura_passo" + s.lado, stopExpression: "0", players: l }); } return; }
  pararLaco(p); s.lado = s.lado === "a" ? "b" : "a"; s.laco = nome; s.lacoAte = t + 30; plateia(p, (s.laco1 = new Set())); toca(p, nome, { controller: "njsakura_passo" + s.lado, stopExpression: "0" });
}
export function pararLaco(p) { const s = est(p); if (!s.laco) return; toca(p, s.laco + "_sai", { controller: "njsakura_passo" + s.lado }); s.laco = undefined; }
/** com lâmina, o balanço comum de bater some do corpo (os cortes já têm o seu) */
function semBalanco(p, quer) {
  const s = est(p), t = system.currentTick; if (!quer) { if (s.sem) { s.sem = undefined; toca(p, "nada", { controller: "njsakura_sem" }); } return; }
  if (s.sem && t < s.semAte) return; s.semAte = t + 30; const l = plateia(p, (s.sem ??= new Set())); if (l.length) toca(p, "sem_golpe", { controller: "njsakura_sem", stopExpression: "0", players: l });
}
/** como cada fúria nova fica e anda, e a cor que ela larga no chão */
const JEITO = { sangue: "f_flutua", serafim: "f_flutua", mariposa: "f_flutua", ceifador: "f_flutua", eclipse: "f_flutua", abissal: "f_flutua", mutante: "f_bruto", wendigo: "f_curvo", boneco: "f_boneco", hidra: "oni" };
const RASTRO = { sangue: "carmesim", serafim: "trovao", mariposa: "borboleta", ceifador: "noite", eclipse: "fogo", abissal: "mare", mutante: "tao", wendigo: "neve", boneco: "lua", hidra: "vento" };
/** com corpo de serpente as pernas dele somem */
function semPernas(p, quer) {
  const s = est(p), t = system.currentTick; if (!quer) { if (s.pern) { s.pern = undefined; toca(p, "nada", { controller: "njsakura_pernas" }); } return; }
  if (s.pern && t < s.pernAte) return; s.pernAte = t + 30; const l = plateia(p, (s.pern ??= new Set())); if (l.length) toca(p, "semperna", { controller: "njsakura_pernas", stopExpression: "0", players: l });
}
const esquecer = (p) => { const s = est(p); s.laco = undefined; s.sem = undefined; s.pern = undefined; };
world.afterEvents.playerDimensionChange.subscribe(({ player }) => esquecer(player)); world.afterEvents.playerSpawn.subscribe(({ player }) => esquecer(player));
/** toca um gesto do corpo inteiro; a postura dá licença enquanto ele dura e volta no finzinho */
export function acao(p, nome, op) {
  const s = est(p); if (!p.isValid || s.forma || s.fora || s.gigante) return;
  pararLaco(p); s.acaoAte = system.currentTick + Math.ceil((GESTOS[nome] ?? 0.6) * 20) - 3; toca(p, nome, { controller: "njsakura_acao", blendOutTime: 0.05, ...op });
}
/** a pose fixa que manda em tudo (deitado no chapéu, encostado na árvore) */
export const pose = (p, nome) => { est(p).pose = nome; est(p).lacoAte = 0; };

cada(2, () => {
  for (const p of jogadores()) {
    const s = est(p); const id = mao(p)?.typeId, lam = ehLamina(id) || ehSamurai(id), fora = lam && nua(id), cint = lam && !fora; const arma = armaDe(id), jeitoArma = arma ? ARMAS[arma].jeito + "_" : ""; semBalanco(p, (lam || !!arma) && !s.forma && !s.fora && !s.gigante); const cobra = s.linha === "serpente" && s.furia > 3 && s.furia < 10; semPernas(p, cobra && !s.forma && !s.fora && !s.gigante); if ((!desperto(p) && !lam && !arma) || s.forma || s.fora || s.gigante || cfg(p, "poses", true) === false) { if (s.laco) pararLaco(p); continue; }
    if (s.escala || (s.rasteja && p.isSneaking)) { s.noAr = 0; continue; }
    if (s.pose) { if (system.currentTick >= (s.acaoAte ?? 0)) laco(p, s.pose); continue; }
    if (system.currentTick < (s.acaoAte ?? 0) || s.guardando || p.isSwimming || p.isSleeping || p.isGliding || p.isClimbing || p.getComponent("minecraft:riding")) { if (s.laco) pararLaco(p); continue; }
    const v = p.getVelocity(), anda = Math.hypot(v.x, v.z), fera = s.furia > 0 && s.furia < 10 ? s.linha ?? "raposa" : "", quatro = fera === "raposa", chao = p.isOnGround;
    if (voando(p) || (p.isFlying && !chao)) { s.noAr = 0; const q = velocidadeDoVoo(p); laco(p, v.y < -0.55 && q > 0.2 ? "mergulho" : q > 0.32 ? "voar_rapido" : "pairar"); if (system.currentTick % 4 === 0 && q > 0.3) pet(p, "rastro", p.location); continue; }
    if (!chao && !p.isInWater) {
      s.noAr = (s.noAr ?? 0) + 2; if (s.noAr > 9 && v.y < -0.4) { s.caiu = Math.min(s.caiu ?? 0, v.y); laco(p, "queda"); } continue;
    }
    if (s.noAr > 9 && (s.caiu ?? 0) < -0.62) { s.noAr = 0; const c = s.caiu; s.caiu = 0; acao(p, p.isSprinting || c < -1.3 ? "rolar" : "pouso"); pet(p, c < -1.1 ? "onda" : "petalas", acima(p.location, 0.15)); som(p.dimension, "land.cherry_leaves", p.location, 0.8, 1); continue; }
    s.noAr = 0; s.caiu = 0;
    if (cobra) { laco(p, "serpe" + s.furia + (anda > 0.06 && !p.isSneaking ? "_anda" : "")); if (anda > 0.1 && system.currentTick % 4 === 0) fx(p.dimension, "fagulha_borboleta", acima(p.location, 0.15)); continue; }
    if (p.isSneaking) { if (s.laco) pararLaco(p); continue; }
    if (s.kagune?.pronto && system.currentTick < (s.kagAtaca ?? 0) && !fora) { laco(p, "kag_ataca"); continue; }
    const jeito = JEITO[fera]; if (jeito && s.furia > 2 && !fora) { laco(p, jeito + (anda > 0.06 ? "_anda" : "_parado")); if (anda > 0.1 && system.currentTick % 6 === 0) fx(p.dimension, "fagulha_" + RASTRO[fera], acima(p.location, 0.2)); continue; }
    if (fera === "oni" && s.furia > 2 && !fora) { laco(p, anda > 0.06 ? "oni_anda" : "oni_parado"); if (anda > 0.1 && system.currentTick % 8 === 0) { fx(p.dimension, "corrida", acima(p.location, 0.1)); if (s.furia > 6) fx(p.dimension, "fagulha_fogo", acima(p.location, 0.8)); } continue; }
    if (jeitoArma && !(quatro && anda > 0.06)) { laco(p, jeitoArma + (p.isSprinting && anda > 0.1 ? "correr" : anda > 0.05 ? "andar" : "parado")); if (p.isSprinting && anda > 0.1 && system.currentTick % 4 === 0) pet(p, "corrida", acima(p.location, 0.1)); continue; }
    if (quatro) { laco(p, anda > 0.06 ? "quatro" : s.furia > 2 ? "quatro_parado" : fora ? "esp_parado" : cint ? "cint_parado" : "parado"); if (anda > 0.1) { fx(p.dimension, "corrida", acima(p.location, 0.1)); if (system.currentTick % 6 === 0) fx(p.dimension, "furia", acima(p.location, 0.6)); } continue; }
    if (p.isSprinting && anda > 0.1) { laco(p, fora ? "esp_correr" : cint ? "cint_correr" : "correr"); if (cfg(p, "rastro", true) && system.currentTick % 4 === 0) pet(p, "corrida", acima(p.location, 0.1)); }
    else if (anda > 0.05) laco(p, fora ? "esp_andar" : cint ? "cint_andar" : "andar"); else laco(p, fora ? "esp_parado" : cint ? "cint_parado" : "parado");
  }
}, "passos");

cada(20, () => { for (const p of jogadores()) { const s = est(p); if (!desperto(p) || s.pose || s.forma || s.fora) continue; const v = p.getVelocity(); s.quieto = Math.hypot(v.x, v.z) < 0.02 && p.isOnGround && system.currentTick > (s.acaoAte ?? 0) + 40 ? (s.quieto ?? 0) + 1 : 0; if (s.quieto >= 9) { s.quieto = 0; if (veste(p, "Head")?.typeId === N + "chapeu") acao(p, "ajeitar_chapeu"); } } }, "parado");

// pulo com pose; pulando de novo no ar ele dá um mortal (com asas, o segundo pulo é o voo)
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => tentar(() => {
  if (button !== InputButton.Jump || newButtonState !== ButtonState.Pressed || !desperto(p)) return;
  const s = est(p); if (s.forma || s.fora || s.gigante || s.pose || p.getComponent("minecraft:riding") || p.isInWater || voando(p)) return;
  if (p.isOnGround) { s.duplo = false; s.puloEm = system.currentTick; if (!(s.furia > 0)) acao(p, "pulo"); return; }
  if (s.escala || system.currentTick < (s.chutou ?? 0)) return;
  if (s.duplo || system.currentTick - (s.puloEm ?? -99) < 5 || deixaVoar(p) || ["Creative", "Spectator"].includes(String(p.getGameMode()))) return;
  s.duplo = true; mortal(p);
  fx(p.dimension, "sopro_rosa", p.location); pet(p, "petalas", p.location); som(p.dimension, "jump.cherry_leaves", p.location, 1.2, 1);
}, "pulo"));

// ---------- desvio: metade dos golpes nem encosta ----------
const SEM_DESVIO = new Set(["void", "suffocation", "starve", "drowning", "fall", "selfDestruct", "override", "none", "fireTick", "fire", "lava", "wither", "magic", "freezing", "temperature", "contact", "magma"]);
defesa(30, (p, ev) => {
  const s = est(p), de = ev.damageSource; if (s.forma || s.fora || s.gigante || s.pose || cfg(p, "desvio", true) === false || SEM_DESVIO.has(String(de.cause)) || (!de.damagingEntity && !de.damagingProjectile && !/xplosion/.test(String(de.cause)))) return;
  const agora = system.currentTick; if (agora < (s.desviaAte ?? 0)) { ev.cancel = true; return true; }   // no meio da esquiva nada acerta
  if (Math.random() >= 0.5) return;
  ev.cancel = true; s.desviaAte = agora + 9; const quem = de.damagingEntity ?? de.damagingProjectile, onde = quem?.isValid ? { ...quem.location } : soma(p.location, frente(p), 2);
  system.run(() => tentar(() => desviar(p, onde, quem), "desviar")); return true;
});
/** dá para escorregar para esse lado? chão firme até 5 blocos, sem abismo nem lava (no ar tanto faz) */
export function firme(p, v, ate = 5) {
  const d = p.dimension; if (voando(p)) return true; const n = norm({ x: v.x, y: 0, z: v.z });
  for (let k = 1; k <= ate; k++) { const q = soma(p.location, n, k), y = achaChao(d, q, 2, 4); if (y === undefined) return false; if (/lava|magma|cactus|fire/.test((bloco(d, { x: q.x, y: y - 1, z: q.z })?.typeId ?? "") + (bloco(d, { x: q.x, y, z: q.z })?.typeId ?? ""))) return false; }
  return true;
}
/** instinto: sempre desvia, com os passos mais calmos e o rastro de luz do corpo */
export function desviar(p, onde, quem, instinto = false) {
  if (!p.isValid) return; const s = est(p), d = p.dimension, v = norm({ ...sub(p.location, onde), y: 0 }), lado = Math.random() < 0.5 ? 1 : -1, per = { x: -v.z * lado, y: 0, z: v.x * lado };
  const lam = nua(mao(p)?.typeId) && (p.isOnGround || voando(p)), vira = (q) => ({ x: -q.x, y: 0, z: -q.z }); const LISTA = instinto ? [10, 11, 5, 9, 8, 6, 10, 11, 3, 7] : [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 10, 11]; let tipo = lam && Math.random() < (instinto ? 0.12 : 0.25) ? 0 : LISTA.filter((x) => x !== s.ultimoDesvio && x !== s.penultimo)[Math.floor(Math.random() * (LISTA.length - 3))] ?? 10; s.penultimo = s.ultimoDesvio; s.ultimoDesvio = tipo;
  pet(p, "petalas", acima(p.location, 1)); som(d, "item.trident.riptide_1", p.location, 1.9, 0.35);
  if (tipo === 0) { acao(p, Math.random() < 0.5 ? "aparar1" : "aparar2"); segura(p); { const q = soma(acima(p.location, 1.3), v, -0.8), c = tinta(corDe(p)); fx(d, "clarao_" + c, q); fx(d, "fagulha_" + c, q); } som(d, "random.anvil_land", p.location, 1.8, 0.35); if (quem?.isValid && quem.typeId !== "minecraft:player") paraLonge(quem, p.location, 0.9, 0.2); if (p.isOnGround) s.chaoFirme = { ...p.location, dim: d.id }; return; }
  // de costas para o abismo ele vai para o outro lado; sem lado seguro, escapa sem sair do lugar
  // no ar o impulso se somaria ao do desvio anterior: esquiva no lugar, e sobre o abismo volta para o último chão firme
  const solto = !voando(p) && !p.isOnGround; if (p.isOnGround) s.chaoFirme = { ...p.location, dim: d.id };
  if (solto) { tipo = 3; const c = s.chaoFirme; if (c?.dim === d.id && dist(c, p.location) < 12 && achaChao(d, p.location, 1, 4) === undefined) { const de = acima(p.location, 1); p.clearVelocity(); if (p.tryTeleport(c, { checkForBlocks: true })) { linha(d, de, acima(c, 1), "rastro", 0.3); pet(p, "petalas", acima(c, 1)); } } }
  const rumo = (t) => (t === 1 || t === 6 ? [v] : t === 2 || t === 7 || t === 9 ? [per, vira(per)] : t === 4 ? [soma(per, v, -0.5), soma(vira(per), v, -0.5)] : t === 5 ? [per, vira(per)] : []); let vai = rumo(tipo).find((q) => firme(p, q, tipo === 5 ? 3 : 5));
  if (![3, 8, 10, 11, 12].includes(tipo) && !vai) tipo = [3, 8, 10, 11][Math.floor(Math.random() * 4)]; const de = { ...p.location }; corpoLuz(p, { qtd: instinto ? 40 : 26, tempo: 0.5, tam: 0.09, cor: instinto ? [1, 1, 1] : [1, 0.6, 0.82] }); acao(p, "desvio" + tipo);
  if (tipo === 6) p.applyKnockback({ x: v.x * 1.7, z: v.z * 1.7 }, 0.5);
  else if (tipo === 7) p.applyKnockback({ x: vai.x * 1.6, z: vai.z * 1.6 }, 0.3);
  else if (tipo === 9) p.applyKnockback({ x: vai.x * 1.2, z: vai.z * 1.2 }, 0.4);
  else if (tipo === 1) p.applyKnockback({ x: v.x * 1.5, z: v.z * 1.5 }, 0.42);
  else if (tipo === 2) p.applyKnockback({ x: vai.x * 1.3, z: vai.z * 1.3 }, 0.12);
  else if (tipo === 4) p.applyKnockback({ x: vai.x * 1.5, z: vai.z * 1.5 }, 0.05);
  else if (tipo === 5) { const q = soma(p.location, vai, 2.2); if (p.tryTeleport(q, { checkForBlocks: true })) linha(d, acima(de, 1), acima(q, 1), "rastro", 0.3); }
  // às vezes ele some do lugar e o golpe acerta só o reflexo
  if (instinto && tipo === 5) corpoLuz(p, { qtd: 40, tempo: 0.7, tam: 0.1, em: de });
  aviso(p, instinto ? "§f✧ Instinto" : "§d✿ §fDesviou!");
}
