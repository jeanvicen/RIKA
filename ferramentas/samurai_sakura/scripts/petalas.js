// Corpo de pétalas: virar enxame e voar, sumir, aparecer em outro lugar, asas, avatar e o véu de névoa.
import { system } from "@minecraft/server";
import { N, est, tentar, desperto, cfg, setCfg, jogadores, cada, depois, fx, som, soma, sub, norm, acima, peito, frente, visual, remover, sumir, levar, inimigos, ferir, repetir, pontoMira, cabe, corpoLeve, pet, voltarAoCorpo, veste, vestir, item, guardarPeca, devolverPeca, aviso, ef, curar, linha, empurrar, tremer, FORCA, area, perto, giroDe, dist, largar as soltaKagune } from "./nucleo.js";
import { acao, pararLaco } from "./passos.js";
import { empunharOrbe } from "./formas.js";
import { podeVoarSe, voar } from "./voo.js";
import { poder } from "./registro.js";
import { atirar, emVolta } from "./projeteis.js";
import { soltarCamera } from "./camera.js";

const C = "Corpo de Pétalas";
export function virarEnxame(p) {
  const s = est(p), d = p.dimension, o = { ...p.location }; if (s.fora) return; if (s.forma || s.gigante) return aviso(p, "§dVolte ao normal primeiro"); if (s.furia > 0) return aviso(p, "§dAcalme a fúria primeiro"); soltaKagune.kagune(p); s.avatar = false; pararLaco(p); empunharOrbe(p); som(d, "break.cherry_leaves", o, 0.7, 1.5); for (const y of [0.3, 1, 1.7]) fx(d, "estouro", acima(o, y));
  fx(d, "redemoinho", o); corpoLeve(p, "enxame"); s.voo = undefined; voar(p, true); aviso(p, "§dVocê é pétala. §7Ande para voar, pule para subir; agache 2 vezes para voltar");
}
export function desfazerEnxame(p, v) {
  const s = est(p), d = p.dimension; s.voo = undefined; const c = v ?? cabe(d, p.location); fx(d, "junta", acima(c, 1)); som(d, "place.cherry_leaves", c, 0.8, 1.2); voltarAoCorpo(p, dist(c, p.location) > 1.2 ? c : undefined);
  depois(2, () => { if (!p.isValid) return; acao(p, "surgir"); fx(p.dimension, "estouro", acima(p.location, 1)); });
}
// o cardume se move no corpo dele (quadro a quadro); aqui só o rastro e quem ele atravessa
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (s.fora !== "enxame") continue; const c = acima(p.location, 0.9), t = system.currentTick, v = p.getVelocity(), q = Math.hypot(v.x, v.y, v.z); if (veste(p, "Chest")?.typeId !== N + "forma_enxame") vestir(p, "Chest", item("forma_enxame"));
  if (!s.voo) voar(p, true); if (q > 0.12 || t % 6 === 0) fx(p.dimension, "esteira", soma(c, v, -1.5)); if (q > 0.5 && t % 8 === 0) som(p.dimension, "break.cherry_leaves", c, 1.7, 0.25);
  if (t % 8 === 0) for (const e of inimigos(p, c, 2.8)) { ferir(p, e, 9); fx(p.dimension, "estouro", peito(e)); som(p.dimension, "break.cherry_leaves", c, 1.5, 0.7); } } }, "enxame");
poder(C, "enxame", "Virar Enxame", "Seu corpo vira folhas: voa por aí e nada acerta você", "petala", (p) => (est(p).fora === "enxame" ? desfazerEnxame(p) : virarEnxame(p)), 10, { solto: true });
export function aparecerEm(p, v) { const d = p.dimension, de = { ...p.location }; for (const y of [0.4, 1.2]) fx(d, "estouro", acima(de, y)); som(d, "break.cherry_leaves", de, 1, 1); linha(d, acima(de, 1), acima(v, 1), "rastro", 1.2); est(p).intocavel = system.currentTick + 10; p.teleport(v); fx(d, "junta", acima(v, 1)); depois(2, () => { if (p.isValid) { acao(p, "surgir"); fx(p.dimension, "estouro", acima(p.location, 1)); som(p.dimension, "place.cherry_leaves", p.location, 1.2, 1); } }); }
poder(C, "passo", "Passo das Pétalas", "Some e aparece onde você olha", "petala", (p) => aparecerEm(p, cabe(p.dimension, pontoMira(p, 60))), 8);
poder(C, "sumir", "Desaparecer", "Some de vez: ninguém vê, nem bicho nem jogador", "petala", (p) => {
  const s = est(p); if (s.fora === "sumir") return reaparecer(p); if (s.fora) return; if (s.forma || s.gigante) return aviso(p, "§dVolte ao normal primeiro"); if (s.furia > 0) return aviso(p, "§dAcalme a fúria primeiro"); soltaKagune.kagune(p); s.avatar = false; pararLaco(p); empunharOrbe(p); for (const y of [0.4, 1, 1.6]) fx(p.dimension, "estouro", acima(p.location, y)); som(p.dimension, "break.cherry_leaves", p.location, 0.9, 1); corpoLeve(p, "sumir"); aviso(p, "§dVocê desapareceu. §7Agache 2 vezes para voltar");
}, 10, { solto: true });
export function reaparecer(p) { const c = cabe(p.dimension, p.location); voltarAoCorpo(p, dist(c, p.location) > 1.2 ? c : undefined); fx(p.dimension, "junta", acima(c, 1)); depois(3, () => p.isValid && acao(p, "surgir")); som(p.dimension, "place.cherry_leaves", c, 1, 1); }
poder(C, "sombras", "Flor em Sete", "Sete vultos de pétala correm para todo lado e explodem", "m_avatar", (p) => { const c = { ...p.location }, d = p.dimension; ef(p, "invisibility", 1); for (let i = 0; i < 7; i++) { const v = emVolta(c, i, 7, 1, 0.8); atirar(p, { de: v, dir: sub(v, acima(c, 0.8)), modelo: "petala_lamina", escala: 2.2, vel: 0.7, vida: 26, dano: 14, trilha: "petalas", fim: (q) => { fx(d, "explosao", q); area(p, q, 3.4, 12, { joga: 1 }); som(d, "random.explode", q, 1.6, 0.4); } }); } aparecerEm(p, cabe(d, soma(c, frente(p), -7))); }, 60);

// ---------- asas ----------
export const comAsas = (p) => /_asas$|:asas$/.test(veste(p, "Chest")?.typeId ?? "");
export function asas(p, quer = !comAsas(p)) {
  const s = est(p), it = veste(p, "Chest"); if (s.forma || s.gigante || s.avatar || quer === comAsas(p)) return;
  if (!quer) { if (it.typeId === N + "asas") devolverPeca(p, "Chest"); else vestir(p, "Chest", item(it.typeId.replace(/_asas$/, ""))); fx(p.dimension, "estouro", acima(p.location, 1.4)); voar(p, false); return aviso(p, "§dAsas recolhidas"); }
  if (/^njsakura:roupa_/.test(it?.typeId ?? "")) vestir(p, "Chest", item(it.typeId + "_asas")); else { guardarPeca(p, "Chest"); vestir(p, "Chest", item("asas")); }
  acao(p, "abrir_asas"); fx(p.dimension, "explosao", acima(p.location, 1.5)); fx(p.dimension, "redemoinho_grande", p.location); som(p.dimension, "mob.enderdragon.flap", p.location, 1, 1.2); aviso(p, "§dAsas de Sakura §7• pule 2 vezes para voar");
}
poder(C, "asas", "Asas Gigantes de Sakura", "Abre ou recolhe as asas. Pule 2 vezes para voar e pairar", "asas", (p) => asas(p), 12);
poder(C, "rajada_asa", "Vendaval das Asas", "Uma batida das asas joga todo mundo longe", "asas", (p) => { if (!comAsas(p)) asas(p, true); const v = frente(p), d = p.dimension; som(d, "mob.enderdragon.flap", p.location, 0.8, 1.5); repetir(p, 8, 1, (i) => { const c = soma(p.location, v, 2 + i * 1.8); fx(d, "onda", c); fx(d, "petalas", acima(c, 1)); for (const e of inimigos(p, c, 3.4)) { ferir(p, e, 4); empurrar(e, v, 2.6, 0.6); } }); }, 30);

// ---------- avatar: a transformação Sakura ----------
FORCA.push((p) => (est(p).avatar ? 1.6 : 1)); podeVoarSe((p) => !!est(p).avatar);
export function avatar(p, quer = !(est(p).avatar || est(p).florindo)) {
  const s = est(p), d = p.dimension; if (!!(s.avatar || s.florindo) === quer) return; if (quer && (s.forma || s.gigante || s.fora)) return aviso(p, "§dVolte ao normal primeiro");
  if (!quer) { if (s.florindo) { remover(s.florindo.e); s.florindo = undefined; s.intocavel = system.currentTick + 6; fx(d, "estouro", acima(p.location, 1)); return aviso(p, "§dVocê voltou ao normal"); } s.avatar = false; devolverPeca(p, "Chest"); fx(d, "explosao", acima(p.location, 1)); voar(p, false); return aviso(p, "§dVocê voltou ao normal"); }
  soltaKagune.kagune(p); acao(p, "selo"); s.intocavel = system.currentTick + 44; const e = visual(d, "casulo", p.location, 34, { escala: 1.1 }); visual(d, "selo", acima(p.location, 0.05), 50, { escala: 5 }); som(d, "beacon.activate", p.location, 1.4, 1);
  const vez = (s.florindo = { e }); repetir(p, 15, 2, () => { if (s.florindo !== vez) return false; levar(e, p.location, 0); fx(p.dimension, "junta", acima(p.location, 1)); });
  depois(32, () => { if (s.florindo !== vez) return; s.florindo = undefined; if (!p.isValid || s.forma || s.gigante || s.fora) return; const d = p.dimension; guardarPeca(p, "Chest"); vestir(p, "Chest", item("avatar")); s.avatar = true; curar(p, 20); fx(d, "explosao", acima(p.location, 1.2)); fx(d, "onda", p.location); visual(d, "flor_gigante", p.location, 40, { escala: 2.4 }); som(d, "random.explode", p.location, 1.4, 0.7); tremer(p, 0.4, 0.4); area(p, p.location, 6, 14, { joga: 1.6 }); aviso(p, "§d✿ Avatar da Cerejeira ✿ §7mais força, cura e voo"); });
}
cada(20, () => { for (const p of jogadores()) if (est(p).avatar) { if (veste(p, "Chest")?.typeId !== N + "avatar") { est(p).avatar = false; continue; } curar(p, 1); ef(p, "speed", 2, 1); ef(p, "jump_boost", 2, 1); pet(p, "petalas", acima(p.location, 1)); } }, "avatar");
poder(C, "avatar", "Transformação Sakura", "Você vira a própria cerejeira: mais força, cura e voo", "m_avatar", (p) => avatar(p), 12);

// ---------- véu de névoa ----------
const nevoa = (p, liga) => tentar(() => p.runCommand(liga ? "fog @s push njsakura:veu njs_veu" : "fog @s remove njs_veu"), "névoa");
export function veu(p, quer = !est(p).veu) {
  const s = est(p); if (!!s.veu === quer) return; if (!quer) { for (const o of s.veu.quem) if (o.isValid) nevoa(o, false); s.veu = undefined; return aviso(p, "§dA névoa se desfaz"); }
  s.veu = { quem: new Set() }; acao(p, "conjurar"); som(p.dimension, "music.overworld.cherry_grove", p.location, 1, 0.5); aviso(p, "§dVéu de Névoa §7• use de novo para desfazer");
}
cada(10, () => { for (const p of jogadores()) { const s = est(p); if (!s.veu) continue; const c = p.location, d = p.dimension, agora = new Set(d.getPlayers({ location: c, maxDistance: 34 }));
  for (const o of agora) if (![...s.veu.quem].some((x) => x.id === o.id)) { s.veu.quem.add(o); nevoa(o, true); } for (const o of [...s.veu.quem]) if (!o.isValid || ![...agora].some((x) => x.id === o.id)) { s.veu.quem.delete(o); if (o.isValid) nevoa(o, false); }
  const a = Math.random() * 6.28, r = Math.random() * 14; fx(d, "nevoa_densa", { x: c.x + Math.cos(a) * r, y: c.y + 0.4, z: c.z + Math.sin(a) * r }); fx(d, "nevoa", c); if (system.currentTick % 20 === 0) fx(d, "chuva_farta", acima(c, 8));
  for (const e of inimigos(p, c, 18)) { ef(e, "slowness", 2, 1); ef(e, "weakness", 2, 0); if (e.typeId === "minecraft:player") ef(e, "blindness", 3); } } }, "véu");
poder(C, "veu", "Véu de Névoa", "Tudo vira névoa com sakura caindo; os inimigos se perdem nela", "m_avatar", (p) => veu(p), 12);

/** desfaz qualquer corpo diferente (usado ao morrer, sair e entrar) */
export function limparCorpo(p) { const s = est(p); if (s.veu) veu(p, false); s.avatar = false; soltarCamera(p); }
export { desperto, cfg, setCfg, norm, perto, giroDe, dist };
