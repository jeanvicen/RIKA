// Combo de quatro cortes e os golpes do orbe. Cada dano cai no tick em que a serra passa, medido na animação.
import { world, EntitySwingSource, EntityDamageCause } from "@minecraft/server";
import { st, agora, ocupa, ocupado, quando, seiva, criativo, vivo, P, respinga, som, treme, tremeTodos, anima, visual, lua, fere, lanca, alvos, arco, mirado, racha, olhar, acima, soma, dist, filme, camera, tenta, podeFerir, FORCA } from "./base.js";
import { furia, avisa, NOMES } from "./forma.js";
const corte = (p, t = 1) => som(p.dimension, "corte", p.location, .8, t), faisca = (p, l, n = 8) => P(p.dimension, "fagulha", l, "brasa", n, .25);
const diante = (p, d, y = 1) => acima(soma(p.location, olhar(p), d), y);
// ---------------------------------------------------------------- combo
const COMBO = [[4, 5, -18, 10], [4, 5, 22, 10], [5, 6, 80, 11], [5, 9, -84, 15]];   // tick do acerto, dano, inclinação da lua, duração
/** tira o empurrão do soco padrão, para a serra segurar o inimigo até o último corte */
const segura = (e) => { if (e.typeId !== "minecraft:player" && vivo(e)) tenta(() => e.clearVelocity()); };
export function combo(p) {
  const s = st(p), t = agora(); if (!s.forma || ocupado(p) || t < s.comboT) return;
  s.combo = t - s.comboT > 12 ? 0 : (s.combo + 1) % 4; const i = s.combo, [q, d, inc, dur] = COMBO[i]; s.comboT = t + dur - 2; ocupa(p, dur); furia(p, dur + 8); anima(p, `combo${i + 1}`, .08);
  const e = arco(p, 6.5, .4, 1)[0]; if (e) { quando(p, 1, () => segura(e)); const x = e.location.x - p.location.x, z = e.location.z - p.location.z, h = Math.hypot(x, z); if (h > 2.1 && p.isOnGround) quando(p, 1, () => lanca(p, x, z, Math.min(2.4, (h - 1.7) * .95), .02)); }   // acompanha o inimigo para o combo inteiro pegar
  quando(p, q - 1, () => { corte(p, .92 + i * .07); lua(p, inc, s.forma === 4 ? 1.9 : 1, s.forma === 4 ? 1.8 : 1.1); });
  quando(p, q, () => {
    const l = arco(p, s.forma === 4 ? 5.5 : 3.6, .25, 6); let ok = 0; for (const e of l) if (fere(p, e, d, { empurra: i === 3 ? .9 : 0, sobe: .15 })) { ok++; if (i < 3) quando(p, 1, () => segura(e)); }
    if (ok) { faisca(p, diante(p, 1.4)); treme(p, i === 3 ? .35 : .14, .12); } if (i === 3) { const c = diante(p, 1.8, .1); P(p.dimension, "onda", c, "brasa", 1, 2.4); racha(p, c, 1, 6); }
  });
}
world.afterEvents.playerSwingStart.subscribe(({ player }) => tenta(() => combo(player)), { swingSource: EntitySwingSource.Attack });
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p }) => { if (p.typeId === "minecraft:player") tenta(() => combo(p)); });   // no toque de celular, se o aceno não vier, o acerto chama
// ---------------------------------------------------------------- golpes do orbe
export const GOLPES = {
  investida: { nome: "Investida", dica: "Dispara para a frente cortando tudo no caminho", custo: 8, dura: 19, recarga: 24, faz(p) {
    const d = olhar(p), ja = new Set(); som(p.dimension, "acelera", p.location);
    quando(p, 5, () => { lanca(p, d.x, d.z, st(p).forma === 2 ? 3.6 : 2.8, .12); som(p.dimension, "rasga", p.location); });
    for (let t = 6; t <= 14; t++) quando(p, t, () => { for (const e of alvos(p, acima(diante(p, .8), 0), 2.6, 5)) if (!ja.has(e.id)) { ja.add(e.id); fere(p, e, 9, { empurra: .8, sobe: .35 }); } if (t % 2) { faisca(p, acima(p.location, .2), 5); P(p.dimension, "brilho", acima(p.location, 1), "brasa", 3, .4); } });
  } },
  giro: { nome: "Giro", dica: "Roda com os braços abertos e acerta em volta", custo: 12, dura: 22, recarga: 30, faz(p) {
    som(p.dimension, "cheia", p.location, .8); const g = st(p).forma === 4 ? 6 : 4;
    for (const [i, t] of [7, 12, 17].entries()) quando(p, t, () => { corte(p, .85 + i * .15); const v = visual(p.dimension, "corte", acima(p.location, 1.1), p.getRotation().y + i * 120, 7, { inclina: i % 2 ? 6 : -6, tam: g / 3.2 }); P(p.dimension, "onda", acima(p.location, .9), "brasa", 1, g); faisca(p, acima(p.location, 1), 10); for (const e of alvos(p, p.location, g)) fere(p, e, 6, { empurra: i === 2 ? 1.2 : 0, sobe: i === 2 ? .35 : 0, causa: i === 1 ? EntityDamageCause.override : EntityDamageCause.entityAttack }); treme(p, .2, .15); });
  } },
  aereo: { nome: "Corte Aéreo", dica: "Sobe, mergulha e racha o chão", custo: 14, dura: 28, recarga: 40, faz(p) {
    const d = olhar(p); st(p).intoca = 0; som(p.dimension, "acelera", p.location, 1, 1.15); quando(p, 3, () => { lanca(p, d.x, d.z, .7, .95); P(p.dimension, "onda", p.location, "vento", 1, 2.2); }); quando(p, 12, () => { som(p.dimension, "rasga", p.location); lua(p, -84, 1.6, 1.4); lanca(p, d.x, d.z, .9, -1.3); });
    let caiu = false; for (let t = 14; t <= 26; t++) quando(p, t, () => { if (caiu || (!p.isOnGround && t < 26)) return; caiu = true; const l = diante(p, 1, .1), g = st(p).forma === 4 ? 6.5 : 4.5; som(p.dimension, "impacto", l); som(p.dimension, "pesado", l, .8); P(p.dimension, "onda", l, "brasa", 1, g); P(p.dimension, "lasca", l, "poeira", 16, .8); faisca(p, l, 16); tremeTodos(p.dimension, l, 12, .6, .35); for (const e of alvos(p, l, g)) fere(p, e, 13, { empurra: .9, sobe: .55, de: l }); racha(p, l, 2, 24); });
    st(p).semQueda = agora() + 40;
  } },
  pesado: { nome: "Corte Pesado", dica: "Carrega e desce as duas serras: muito dano num alvo", custo: 16, dura: 26, recarga: 44, faz(p) {
    som(p.dimension, "acelera", p.location, 1, .8); for (const t of [5, 9]) quando(p, t, () => { faisca(p, acima(p.location, 2.2), 5); treme(p, .12, .2); });
    quando(p, 12, () => { som(p.dimension, "pesado", p.location); lua(p, -84, 1.7, 1.3); });
    let a; quando(p, 13, () => { a = arco(p, st(p).forma === 4 ? 6 : 4, .3, 3); const l = diante(p, 1.6, .2); P(p.dimension, "onda", l, "brasa", 1, 3); faisca(p, l, 14); tremeTodos(p.dimension, l, 8, .5, .3); a.forEach((e, i) => fere(p, e, i ? 9 : 18, { empurra: 0, sobe: 0 })); racha(p, l, 1, 9); });
    for (const t of [15, 17, 19]) quando(p, t, () => { som(p.dimension, "corte", p.location, .5, 1.2); for (const e of a ?? []) if (vivo(e)) { fere(p, e, 2, { empurra: t === 19 ? .9 : 0, causa: EntityDamageCause.override, seiva: 1 }); faisca(p, acima(e.location, 1), 5); } });
  } },
  corrente: { nome: "Corrente", dica: "Em inimigo: puxa ele. Em bloco: puxa você, feito gancho", custo: 5, dura: 17, recarga: 20, faz(p) {
    const alvo = mirado(p, 20), b = alvo ? undefined : p.getBlockFromViewDirection({ maxDistance: 30, includePassableBlocks: false }), fim = alvo ? undefined : b ? soma(b.block.location, b.faceLocation) : diante(p, 12, 1.4); som(p.dimension, "corrente", p.location);
    const elos = (ate, dura) => { const o = acima(soma(p.location, olhar(p), .5), 1.25), d = dist(o, ate), n = Math.min(9, Math.max(2, Math.round(d / 1.3))), v = { x: (ate.x - o.x) / d, y: (ate.y - o.y) / d, z: (ate.z - o.z) / d }, yaw = Math.atan2(-v.x, v.z) * 180 / Math.PI, inc = Math.asin(v.y) * 180 / Math.PI; for (let i = 0; i < n; i++) visual(p.dimension, "elo", soma(o, v, d * (i + .5) / n), yaw, dura, { inclina: inc }); visual(p.dimension, "ponta", soma(ate, v, -.3), yaw, dura, { inclina: inc }); };
    if (b) { anima(p, "gancho"); st(p).semQueda = agora() + 80; quando(p, 4, () => { elos(fim, 9); som(p.dimension, "crava", fim); faisca(p, fim, 9); }); quando(p, 7, () => { const o = p.location, x = fim.x - o.x, y = fim.y - o.y, z = fim.z - o.z, h = Math.hypot(x, z), d = Math.hypot(h, y), f = Math.min(3.4, .7 + d * .13); p.applyKnockback({ x: x / (h || 1) * f * Math.min(1, h / 3), z: z / (h || 1) * f * Math.min(1, h / 3) }, Math.max(.35, Math.min(1.55, .38 + y * .085))); som(p.dimension, "acelera", o, .8, 1.3); }); return; }
    quando(p, 5, () => { const l = alvo && vivo(alvo) ? acima(alvo.location, 1) : fim ?? diante(p, 8, 1.4); elos(l, 9); if (alvo) { som(p.dimension, "crava", l); faisca(p, l, 9); } });
    if (alvo) quando(p, 12, () => { if (!vivo(alvo)) return; const a = p.location, e = alvo.location, d = dist(a, e), chefe = alvo.matches({ families: ["njserra_chefe"] }); fere(p, alvo, 5, { empurra: 0 }); if (!chefe) lanca(alvo, a.x - e.x, a.z - e.z, Math.min(3.4, .35 + d * .2), .28 + Math.max(0, a.y - e.y) * .06); som(p.dimension, "corrente", e, .8, 1.2); });
  }, pose: (p) => mirado(p, 20) || !p.getBlockFromViewDirection({ maxDistance: 30, includePassableBlocks: false }) ? "corrente" : "gancho" },
  bebe: { nome: "Beber Seiva", dica: "Morde o inimigo perto e troca a vida dele por vida e seiva", custo: 0, dura: 31, recarga: 60, pode: (p) => arco(p, 3.6, .1, 1)[0], falta: "Chegue perto de um inimigo para beber", faz(p, e) {
    quando(p, 5, () => som(p.dimension, "bebe", p.location));
    for (const t of [7, 12, 17, 22]) quando(p, t, () => { if (!vivo(e) || dist(e.location, p.location) > 5) return; if (fere(p, e, 3, { empurra: 0, seiva: 7, causa: EntityDamageCause.override })) { e.addEffect("slowness", 15, { amplifier: 4, showParticles: false }); const h = p.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 2)); P(p.dimension, "brilho", acima(p.location, 1.5), "seiva", 6, .3); } });
  } },
  finaliza: { nome: "Finalização", dica: "Só em alvo com 35% da vida ou menos: corte de cinema", custo: 10, dura: 44, recarga: 50, falta: "Precisa de um inimigo perto com 35% da vida ou menos",
    pode: (p) => arco(p, 4.5, .1, 8).find((e) => { const h = e.getComponent("minecraft:health"); return h.currentValue <= h.effectiveMax * .35; }), faz(p, e) {
      const D = p.dimension, l = p.location, x = e.location.x - l.x, z = e.location.z - l.z, yaw = Math.atan2(-x, z) * 180 / Math.PI; p.teleport(l, { rotation: { x: 0, y: yaw } }); e.addEffect("slowness", 45, { amplifier: 9, showParticles: false }); st(p).intoca = agora() + 44;
      if (!st(p).d.pula) filme(p, 42, [[1, () => camera(p, 62, 4, 1.3, .25, 1.2)], [20, () => camera(p, 24, 3.2, .7, .3, 1.5)], [28, () => camera(p, -30, 4.6, 1.7, .5, 1.2)]], undefined, { some: true });
      quando(p, 8, () => { som(D, "pesado", l); faisca(p, acima(e.location, 1), 12); if (!e.matches({ families: ["njserra_chefe"] })) e.tryTeleport(soma(p.location, olhar(p), 1.7)); });
      for (const t of [11, 14, 17, 20]) quando(p, t, () => { if (!vivo(e)) return; som(D, "corte", l, .7, .8 + t * .02); respinga(D, acima(e.location, 1.1), 9); faisca(p, acima(e.location, 1.1), 6); treme(p, .3, .15); });
      quando(p, 26, () => { som(D, "rasga", l); som(D, "impacto", l); lua(p, 45, 1.8, 1.2); lua(p, -45, 1.8, 1.2); P(D, "clarao", diante(p, 1.6, 1.1), "rubi", 1, 2.2); treme(p, .9, .4); if (!vivo(e)) return; respinga(D, acima(e.location, 1), 20); const h = e.getComponent("minecraft:health"); fere(p, e, e.matches({ families: ["njserra_chefe"] }) ? 40 : (h.currentValue + 20) / FORCA[st(p).forma], { empurra: 1, sobe: .4, seiva: 12, causa: EntityDamageCause.override }); });
    } },
};
for (const k in GOLPES) NOMES[k] = GOLPES[k].nome;
export function solta(p, nome = st(p).d.golpe) {
  const s = st(p), g = GOLPES[nome] ?? GOLPES.giro, t = agora(); if (!s.forma || ocupado(p)) return false;
  const falta = (s.espera[nome] ?? 0) - t; if (falta > 0) { avisa(p, `§7${g.nome} volta em ${(falta / 20).toFixed(1)}s`, 15); return false; }
  const e = g.pode?.(p); if (g.pode && !e) { avisa(p, `§e${g.falta}`); return false; }
  if (!criativo(p)) { if (s.d.seiva < g.custo) { avisa(p, "§cSeiva no fim. Derrote inimigos ou use §fBeber Seiva"); som(p.dimension, "nega", p.location); return false; } seiva(p, -g.custo); }
  s.espera[nome] = t + g.dura + (criativo(p) ? 4 : g.recarga); ocupa(p, g.dura); furia(p, g.dura + 8); anima(p, g.pose?.(p) ?? nome, .1); g.faz(p, e); return true;
}
// cair depois do mergulho ou do gancho não machuca
world.beforeEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity?.typeId === "minecraft:player" && ev.damageSource.cause === EntityDamageCause.fall && st(ev.hurtEntity).semQueda > agora()) ev.cancel = true; });
