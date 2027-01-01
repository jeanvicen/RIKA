// Os outros Hashiras: vestiu o haori, ganhou a bola, a katana e os cem poderes. Tirou, volta a ser gente comum.
import { world, system, InputButton, ButtonState, EntitySwingSource } from "@minecraft/server";
import { N, est, tentar, cada, depois, repetir, jogadores, cfg, setCfg, desperto, fx, som, soma, sub, norm, dist, acima, peito, frente, sorte, escolha, aviso, inv, mao, veste, vestir, item, dar, ef, vida, curar, inimigos, ferir, empurrar, paraLonge, corpoLuz, esfera, muralha, rio, subida, tremer, visual, golpeDoMod, linha } from "./nucleo.js";
import { acao, laco, pararLaco, semBalanco, firme } from "./passos.js";
import { mortal, parede, solido } from "./hashira.js";
import { voando, velocidadeDoVoo, deixaVoar, controle, apertando, voar } from "./voo.js";
import { FECHO, risco, noArco } from "./espada.js";
import { tela, formulario } from "./tela.js";
import { rodar, TOM, ASAS, CURA_MEMBRO, destroi } from "./forja.js";
import { LINHAGENS, GOLPES } from "./dados_classes.js";
import { soltarCamera, cena } from "./camera.js";
const IC = "textures/njkatana/icones/";
/** @type {Record<string, any>} */
export const CL = {
  anjo: { nome: "Hashira Angélico", txt: "§6", lema: "A luz corta o que a noite esconde", an: "an_", roupa: "roupa_angelico", hakama: "hakama_angelico", tabi: "tabi_angelico", katana: "katana_angelico", orbe: "orbe_anjo", alcance: 4, dano: 9, bola: "Orbe do Serafim" },
  veu: { nome: "Hashira do Véu", txt: "§5", lema: "O pano dança, o corte chega antes", an: "ve_", roupa: "roupa_veu", hakama: "hakama_veu", tabi: "tabi_veu", katana: "katana_veu", orbe: "orbe_veu", alcance: 6.4, dano: 8, bola: "Orbe dos Mil Véus" },
};
const RX = /^njkatana:roupa_(angelico|veu)(_asas)?$/, QUAL = { angelico: "anjo", veu: "veu" };
export const classeDe = (p) => est(p).classe;
export const ehKatanaNova = (id) => id === N + "katana_angelico" || id === N + "katana_veu";

// ---------- vestir e tirar ----------
function entregar(p, id, mostra) {
  const c = inv(p); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === N + id) return; if (veste(p, "Offhand")?.typeId === N + id) return;
  const it = item(id); it.keepOnDeath = true; it.lockMode = /** @type {any} */ ("inventory"); let v = -1; for (let i = 0; i < 9 && v < 0; i++) if (!c.getItem(i)) v = i; if (v < 0) for (let i = 9; i < c.size && v < 0; i++) if (!c.getItem(i)) v = i;
  if (v < 0) { const s = est(p); if ((s.cheioAte ?? 0) < system.currentTick) { s.cheioAte = system.currentTick + 200; aviso(p, "§cMochila cheia: abra espaço para a katana e a bola"); } return; } c.setItem(v, it); if (mostra && v < 9) p.selectedSlotIndex = v;
}
function recolher(p, c) { const k = inv(p); for (let i = 0; i < k.size; i++) { const id = k.getItem(i)?.typeId; if (id === N + CL[c].katana || id === N + CL[c].orbe) k.setItem(i); } const o = veste(p, "Offhand")?.typeId; if (o === N + CL[c].orbe) vestir(p, "Offhand"); }
function entrar(p, c) {
  const s = est(p), q = CL[c], d = p.dimension, t = TOM[c]; s.classe = c; if (!veste(p, "Legs")) vestir(p, "Legs", item(q.hakama)); if (!veste(p, "Feet")) vestir(p, "Feet", item(q.tabi)); entregar(p, q.katana, true); entregar(p, q.orbe);
  if (cfg(p, "classe") === c) return; setCfg(p, "classe", c); s.intocavel = system.currentTick + 60; acao(p, q.an + "p_" + (c === "anjo" ? 40 : 90));
  visual(d, t.zona, acima(p.location, 0.06), 80, { escala: 4 }); if (c === "anjo") visual(d, "coluna_luz_anjo", p.location, 50, { escala: 1.6 }); else visual(d, "casulo_veu", p.location, 26, { escala: 1.2 }); som(d, "beacon.activate", p.location, c === "anjo" ? 1.5 : 0.9, 1);
  repetir(p, 8, 7, (i) => { muralha(p.dimension, p.location, 1.4 + i * 0.35, { qtd: 40, tempo: 0.9, giro: i % 2 ? 320 : -320, alto: 3.6, cor: t.cor }); fx(p.dimension, t.solta, acima(p.location, 1.4)); });
  p.onScreenDisplay.setTitle(q.txt + q.nome, { subtitle: "§f" + q.lema, fadeInDuration: 10, stayDuration: 50, fadeOutDuration: 16 });
  p.sendMessage(`${q.txt}${q.nome}§r\n§7Bata com a katana para lutar e use ela para a técnica do estilo.\n§7Com o §f${q.bola}§7 na mão, §fagache 2 vezes§7: são 100 poderes. Usar a bola repete o último.\n§7Os poderes duram enquanto você estiver com o haori.`);
}
function sair(p) { const s = est(p), c = s.classe; s.classe = undefined; setCfg(p, "classe", undefined); recolher(p, c); pararLaco(p); semBalanco(p, false); voar(p, false); s.asasAte = 0; s.escudo = undefined; s.esquivaMais = undefined; s.renasce = undefined; (s.orbitas ?? []).forEach((o) => o.fim()); fx(p.dimension, "clarao_" + TOM[c].tt, acima(p.location, 1)); }
cada(5, () => { for (const p of jogadores()) { const s = est(p), m = RX.exec(veste(p, "Chest")?.typeId ?? ""), c = m && !desperto(p) && !s.fora && !s.forma && vida(p)?.currentValue > 0 ? QUAL[m[1]] : undefined; if (c !== s.classe) { if (s.classe) sair(p); if (c) entrar(p, c); } else if (c && system.currentTick % 100 < 5) { entregar(p, CL[c].katana); entregar(p, CL[c].orbe); } else if (!c && !m && cfg(p, "classe") !== undefined) { const x = String(cfg(p, "classe")); if (CL[x]) recolher(p, x); setCfg(p, "classe", undefined); } } }, "vestir classe");
ASAS.f = (p, sim) => { const s = est(p), c = s.classe; if (c !== "anjo") return; const tem = /_asas$/.test(veste(p, "Chest")?.typeId ?? ""); if (sim && !tem) { vestir(p, "Chest", item("roupa_angelico_asas")); acao(p, "abrir_asas"); som(p.dimension, "mob.enderdragon.flap", p.location, 1.2, 1); fx(p.dimension, "penas", acima(p.location, 1.4)); aviso(p, "§6Asas abertas §7• 2 toques rápidos no pulo para voar"); } else if (!sim && tem) { voar(p, false); vestir(p, "Chest", item("roupa_angelico")); s.semQueda = system.currentTick + 100; fx(p.dimension, "penas", acima(p.location, 1.4)); } };
cada(10, () => { for (const p of jogadores()) { const s = est(p); if (s.classe === "anjo" && (s.asasAte ?? 0) < system.currentTick && /_asas$/.test(veste(p, "Chest")?.typeId ?? "")) ASAS.f(p, false); } }, "asas do anjo");

// ---------- postura: parado, andando, correndo, no ar ----------
cada(2, () => { for (const p of jogadores()) { const s = est(p), c = s.classe; if (!c) continue; const q = CL[c], t = system.currentTick, lam = mao(p)?.typeId === N + q.katana; semBalanco(p, lam); if (s.escala) { s.noAr = 0; continue; }
  if (t < (s.acaoAte ?? 0) || p.isSwimming || p.isSleeping || p.isGliding || p.isClimbing || p.getComponent("minecraft:riding")) { pararLaco(p); continue; } const v = p.getVelocity(), anda = Math.hypot(v.x, v.z), a = q.an + (lam ? "esp_" : "");
  if (voando(p)) { s.noAr = 0; const k = velocidadeDoVoo(p); laco(p, v.y < -0.55 && k > 0.2 ? "mergulho" : k > 0.32 ? "voar_rapido" : "pairar"); continue; }
  if (!p.isOnGround && !p.isInWater) { s.noAr = (s.noAr ?? 0) + 2; if (s.noAr > 9 && v.y < -0.4) { s.caiu = Math.min(s.caiu ?? 0, v.y); laco(p, "queda"); if (c === "veu" && p.isSneaking) { ef(p, "slow_falling", 0.6); if (t % 6 < 2) fx(p.dimension, "retalhos", acima(p.location, 2)); } } continue; }
  if ((s.noAr ?? 0) > 9 && (s.caiu ?? 0) < -0.62) { s.noAr = 0; s.caiu = 0; acao(p, p.isSprinting ? "rolar" : "pouso"); fx(p.dimension, "sopro_" + TOM[c].tt, p.location); continue; } s.noAr = 0; s.caiu = 0;
  if (p.isSneaking) { pararLaco(p); continue; } if (p.isSprinting && anda > 0.1) { laco(p, a + "correr"); if (t % 20 < 2) ef(p, "speed", 1.6, 0); if (t % 6 < 2) fx(p.dimension, "fagulha_" + TOM[c].tt, acima(p.location, 0.3)); } else laco(p, a + (anda > 0.05 ? "andar" : "parado"));
} }, "postura das classes");

// ---------- pulo duplo e parede: conseguem, mas cansam ----------
const FOLEGO = 90;
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => tentar(() => {
  const s = est(p), t = system.currentTick, c = s.classe; if (!c || button !== InputButton.Jump || newButtonState !== ButtonState.Pressed || p.getComponent("minecraft:riding") || p.isInWater || voando(p)) return;
  if (p.isOnGround) { s.duplo = false; s.puloEm = t; if (t >= (s.acaoAte ?? 0)) acao(p, "pulo"); return; } if (s.duplo || s.escala || t - (s.puloEm ?? -99) < 5 || deixaVoar(p) || ["Creative", "Spectator"].includes(String(p.getGameMode()))) return;
  if ((s.folego ?? 0) > t) return aviso(p, `§7Recuperando o fôlego: §f${((s.folego - t) / 20).toFixed(1)}s`); s.duplo = true; s.folego = t + FOLEGO; mortal(p); fx(p.dimension, "sopro_" + TOM[c].tt, p.location); fx(p.dimension, TOM[c].solta, p.location);
}, "pulo das classes"));
cada(2, () => { for (const p of jogadores()) { const s = est(p), c = s.classe; if (!c) continue; const t = system.currentTick; if (p.isOnGround) s.parede = Math.min(40, (s.parede ?? 40) + 2); if (p.isSneaking || p.isClimbing || p.isInWater || voando(p)) { s.escala = undefined; continue; }
  const k = controle(p), w = Math.hypot(k.x, k.z) > 0.3 ? parede(p, k) : undefined; if (!s.escala) { if (!w?.alto || !w.pe || p.isOnGround || (s.parede ?? 40) < 20) continue; s.escala = { desde: t }; } if (!w || s.parede <= 0) { if (s.parede <= 0) aviso(p, "§7As mãos cansaram"); s.escala = undefined; continue; }
  s.parede -= 2; if (!w.alto) { s.escala = undefined; acao(p, "escala_fim"); p.applyKnockback({ x: w.v.x * 0.55, z: w.v.z * 0.55 }, 0.46); continue; } p.applyKnockback({ x: w.v.x * 0.12, z: w.v.z * 0.12 }, solido(p.dimension, acima(p.location, 2.1)) ? 0 : 0.42); laco(p, "escalar"); if (t % 6 < 2) fx(p.dimension, "fagulha_" + TOM[c].tt, acima(p.location, 0.2)); } }, "parede das classes");

// ---------- defesa: 20% de desvio, escudos e a segunda chance ----------
const DIRETO = new Set(["void", "override", "none", "selfDestruct", "starve"]), SEM = new Set(["suffocation", "drowning", "fall", "fireTick", "fire", "lava", "wither", "magic", "freezing", "temperature", "contact", "magma", "flyIntoWall"]);
function esquivar(p, onde, quem) {
  if (!p.isValid) return; const s = est(p), c = s.classe ?? "oni", t = TOM[c], d = p.dimension, v = norm({ ...sub(p.location, onde), y: 0 }), lado = Math.random() < 0.5 ? 1 : -1, per = { x: -v.z * lado, y: 0, z: v.x * lado }, l = [1, 2, 3].filter((x) => x !== s.ultimaEsq), i = escolha(l); s.ultimaEsq = i; corpoLuz(p, { qtd: 50, tempo: 0.65, tam: 0.1, cor: t.rgb }); acao(p, CL[c] ? CL[c].an + "d" + i : "desvio" + escolha([3, 5, 8, 10]));
  const r = [per, v, { x: -per.x, y: 0, z: -per.z }][i - 1], q = firme(p, r, 4) ? r : undefined; if (q && p.isOnGround) p.applyKnockback({ x: q.x * (i === 2 ? 1.6 : 1.2), z: q.z * (i === 2 ? 1.6 : 1.2) }, i === 2 ? 0.42 : 0.14); fx(d, t.solta, acima(p.location, 1.1)); som(d, "item.trident.riptide_1", p.location, 1.9, 0.45); rio(d, acima(onde, 1), acima(p.location, 1), { qtd: 16, tempo: 0.35, abre: 0.3, cor: t.cor }); aviso(p, "§f✧ Desviou");
}
world.beforeEvents.entityHurt.subscribe((ev) => tentar(() => {
  const p = ev.hurtEntity; if (p?.typeId !== "minecraft:player" || ev.cancel) return; const s = est(p); if (!s.classe && !s.raca) return; const q = ev.damageSource, t = system.currentTick, causa = String(q.cause); if (DIRETO.has(causa)) return;
  if ((s.intocavel ?? 0) > t) { ev.cancel = true; return; } if (causa === "fall" || causa === "flyIntoWall") { if ((s.semQueda ?? 0) > t || voando(p) || ev.damage < 5) ev.cancel = true; else ev.damage *= 0.45; return; }
  const a = q.damagingEntity, onde = a?.isValid ? { ...a.location } : soma(p.location, frente(p), 2), e = s.escudo;
  if (e && e.ate > t && Math.random() * 100 < e.q) { ev.cancel = true; const dano = ev.damage; system.run(() => tentar(() => { if (!p.isValid) return; const c = TOM[s.classe ?? "oni"]; fx(p.dimension, "clarao_" + c.tt, soma(acima(p.location, 1.1), norm(sub(onde, p.location)), 1.2)); som(p.dimension, "random.anvil_land", p.location, 1.9, 0.4); if (e.devolve && a?.isValid) { rio(p.dimension, peito(p), peito(a), { qtd: 20, tempo: 0.3, abre: 0.2, cor: c.cor }); ferir(p, a, dano * e.devolve); } }, "escudo")); return; }
  if (!SEM.has(causa) && (a || q.damagingProjectile || /xplosion/.test(causa))) { if (t < (s.desviaAte ?? 0)) { ev.cancel = true; return; } const m = s.esquivaMais?.ate > t ? s.esquivaMais.q : 0; if (Math.random() < (s.classe ? 0.2 : 0.1) + m) { ev.cancel = true; s.desviaAte = t + 9; system.run(() => tentar(() => esquivar(p, onde, a), "esquiva")); return; } }
  if ((s.renasce ?? 0) > t && ev.damage >= (vida(p)?.currentValue ?? 99)) { ev.cancel = true; s.renasce = 0; s.intocavel = t + 60; system.run(() => tentar(() => levantar(p), "levantar")); }
}, "defesa das classes"));
export function levantar(p) { if (!p.isValid) return; const c = TOM[est(p).classe ?? "oni"], d = p.dimension; curar(p, 60); ef(p, "regeneration", 6, 2); ef(p, "resistance", 5, 2); visual(d, c.zona, acima(p.location, 0.06), 60, { escala: 5 }); esfera(d, acima(p.location, 1), 0.3, 7, { qtd: 120, tempo: 1, cor: c.cor }); subida(d, p.location, 2, { qtd: 80, tempo: 1.4, alto: 8, cor: c.cor }); som(d, "random.totem", p.location, 1, 1); tremer(p, 0.5, 0.5); for (const e of inimigos(p, p.location, 7)) paraLonge(e, p.location, 2.2, 0.7); p.onScreenDisplay.setTitle(" ", { subtitle: "§fDe pé outra vez", fadeInDuration: 4, stayDuration: 24, fadeOutDuration: 10 }); }

// ---------- a katana: seis estilos, cada um com três combos que se revezam ----------
/** [nome, descrição, id da técnica, combos [nome, fecho, golpes]] */
const ESTILOS = {
  anjo: [
    ["Estilo da Pena", "Leve e rápido, não deixa respirar", 1, [["Pluma ao Vento", "leque", ["volta", "vai", "sobe", "gira", "fura"]], ["Ninho Desfeito", "chuva", ["desce", "sobe", "rasteira", "volta", "mortal"]], ["Última Pena", "cruz", ["vai", "volta", "vai", "cruz"]]]],
    ["Estilo da Lança", "Estocadas que furam fila", 10, [["Aurora Reta", "raio", ["fura", "fura", "gira", "fura"]], ["Três Pontas", "raio", ["fura", "sobe", "fura", "crava"]], ["Sol a Pino", "pilar", ["vai", "fura", "volta", "mortal"]]]],
    ["Estilo do Juízo", "Poucos golpes, todos pesados", 20, [["Sentença", "pilar", ["desce", "cruz", "crava"]], ["Martelo do Céu", "onda", ["sobe", "mortal", "crava"]], ["Veredito", "trovao", ["desce", "desce", "cruz"]]]],
    ["Estilo do Leão", "Avança rasgando", 30, [["Rugido", "onda", ["vai", "volta", "cruz", "mortal"]], ["Presas", "cruz", ["desce", "sobe", "cruz", "fura"]], ["Juba Solta", "vortice", ["gira", "gira", "sobe", "crava"]]]],
    ["Estilo Serafim", "Luta saltando, quase sem tocar o chão", 40, [["Seis Asas", "chuva", ["sobe", "gira", "mortal", "fura"]], ["Queda Branca", "onda", ["sobe", "mortal", "mortal"]], ["Ascensão", "pilar", ["rasteira", "sobe", "gira", "mortal"]]]],
    ["Estilo do Coro", "Cada corte puxa o próximo", 70, [["Primeira Voz", "leque", ["vai", "volta", "vai", "volta", "gira"]], ["Contracanto", "vortice", ["volta", "rasteira", "sobe", "gira"]], ["Final", "corte", ["desce", "volta", "sobe", "vai", "cruz"]]]],
  ],
  veu: [
    ["Pano Cortante", "Alcance de 5 blocos, varrendo tudo", 30, [["Meia-Lua de Seda", "corte", ["chicote", "volta", "chicote"]], ["Vai e Volta", "leque", ["vai", "chicote", "volta", "estalo"]], ["Cortina Baixa", "onda", ["rasteira", "chicote", "gira"]]]],
    ["Dança das Fitas", "Gira sem parar", 52, [["Pirueta Tripla", "vortice", ["gira", "gira", "laco", "gira"]], ["Valsa", "leque", ["volta", "gira", "vai", "gira"]], ["Passo do Cisne", "chuva", ["sobe", "gira", "mortal"]]]],
    ["Estilo da Agulha", "Pontual: fura de longe", 10, [["Ponto Reto", "raio", ["fura", "estalo", "fura"]], ["Ponto Cruz", "cruz", ["fura", "cruz", "fura"]], ["Arremate", "raio", ["estalo", "estalo", "fura", "laco"]]]],
    ["Estilo do Laço", "Enrola, puxa e castiga", 2, [["Nó Corrido", "vortice", ["laco", "volta", "crava"]], ["Forca de Seda", "pilar", ["laco", "sobe", "mortal"]], ["Desata", "onda", ["chicote", "laco", "desce"]]]],
    ["Estilo da Máscara", "Golpe torto, difícil de ler", 70, [["Rosto Falso", "cruz", ["rasteira", "volta", "fura", "sobe"]], ["Riso", "leque", ["estalo", "vai", "estalo", "cruz"]], ["Troca", "trovao", ["gira", "rasteira", "mortal"]]]],
    ["Estilo do Dragão", "Arcos enormes e pesados", 80, [["Cauda", "onda", ["chicote", "gira", "crava"]], ["Voo Baixo", "corte", ["sobe", "chicote", "mortal"]], ["Mergulho", "pilar", ["laco", "mortal", "crava"]]]],
  ],
};
const INC = { desce: -62, sobe: 74, volta: 4, vai: -6, fura: 0, gira: 8, crava: 84, cruz: 45, mortal: -80, rasteira: 2, chicote: 0, laco: 22, estalo: 58 }, RODA = new Set(["gira", "laco"]), SOBE = new Set(["mortal", "sobe"]), PESO = { crava: 1.5, mortal: 1.4, cruz: 1.3, desce: 1.15, estalo: 1.15, rasteira: 0.85, fura: 1.05 };
const estiloDe = (p, c) => ESTILOS[c][Math.min(5, Math.max(0, Number(cfg(p, "estilo_" + c, 0))))];
function golpear(p) {
  const s = est(p), c = s.classe, q = CL[c], T = TOM[c], t = system.currentTick, d = p.dimension; if ((s.presoAte ?? 0) > t || s.decapitando > t) return; if (t < (s.golpeAte ?? 0)) { if (!s.fila && s.golpeAte - t < 9) { s.fila = true; depois(s.golpeAte - t, () => { s.fila = false; if (p.isValid && s.classe === c && mao(p)?.typeId === N + q.katana) golpear(p); }); } return; }
  const e = estiloDe(p, c); if (!s.seq || s.seq.e !== e || t > (s.comboAte ?? 0) || s.seq.i >= s.seq.l.length) { const k = escolha(e[3].filter((x) => x[0] !== s.seq?.n || e[3].length < 2)); s.seq = { e, n: k[0], fecho: k[1], l: k[2], i: 0 }; aviso(p, `${q.txt}${e[0]} §7• §f${k[0]}`); }
  const i = s.seq.i++, g = s.seq.l[i], fim = s.seq.i >= s.seq.l.length, [dura, hit] = GOLPES[q.an + g], nome = q.an + g + (s.ultimoG === g || Math.random() < 0.5 ? "1" : ""), fecho = s.seq.fecho; s.ultimoG = g; acao(p, GOLPES[nome] ? nome : q.an + g); s.golpeAte = t + hit + 5 + (fim ? 5 : 0); s.comboAte = t + Math.ceil(dura * 20) + 16; s.corteEm = t + hit; som(d, c === "anjo" ? "item.trident.throw" : "mob.enderdragon.flap", p.location, 1.25 + i * 0.1, 0.8);
  const f = frente(p), alvo = noArco(p, q.alcance + 3, 0.5)[0], longe = alvo && dist(alvo.location, p.location) > (c === "veu" ? 4.4 : 2); if (p.isOnGround && (longe || SOBE.has(g)) && firme(p, f, 3)) p.applyKnockback({ x: f.x * (longe ? (g === "fura" ? 1.3 : 0.75) : 0.2), z: f.z * (longe ? (g === "fura" ? 1.3 : 0.75) : 0.2) }, SOBE.has(g) ? 0.36 : 0.03);
  depois(hit, () => { if (!p.isValid) return; const w = p.getViewDirection(), o = acima(p.location, 1.1), k = q.alcance / 3.2, inc = INC[g] + sorte(-9, 9); risco(p, soma(o, w, 1 + (k - 1) * 1.2), w, k, { cor: T.cor, inc, vira: i % 2 === 1 }); if (g === "cruz") risco(p, soma(o, w, 1 + (k - 1)), w, k, { cor: T.cor, inc: -inc }); if (RODA.has(g)) risco(p, o, { x: -w.x, y: 0, z: -w.z }, k, { cor: T.cor, inc: -inc }); if (g === "fura" || c === "veu") rio(d, soma(o, w, 0.8), soma(o, w, q.alcance), { qtd: c === "veu" ? 26 : 18, tempo: 0.3, abre: 0.25, giro: 500, cor: T.cor }); if (g === "crava") { muralha(d, soma(p.location, f, 1.4), 2, { qtd: 30, tempo: 0.4, giro: 200, alto: 1.6, cor: T.cor }); som(d, "mace.smash_air", p.location, 1.3, 0.6); }
    const l = RODA.has(g) ? inimigos(p, acima(p.location, 1), q.alcance) : noArco(p, q.alcance, g === "fura" ? 0.72 : 0.15), dano = q.dano * (PESO[g] ?? 1) * 1.3; for (const e2 of l) { const v = peito(e2); fx(d, "clarao_" + T.tt, v); fx(d, "fagulha_" + T.tt, v); ferir(p, e2, dano, { quieto: true }); if (!e2.isValid) continue; empurrar(e2, f, g === "laco" ? -0.5 : 0.28, SOBE.has(g) ? 0.5 : 0.14); if (c === "veu") ef(e2, "slowness", 0.8, 1); }
    if (l.length) { s.acertos = (s.acertos ?? 0) + 1; if (s.acertos % 8 === 0) bonus(p, c, l[0]); if (PESO[g] > 1.2) tremer(p, 0.1, 0.12); }
    if (fim) { const z = soma(p.location, f, c === "veu" ? 3.4 : 2); fx(d, T.solta, acima(z, 1)); FECHO[fecho](p, d, z, f, T.cor, 12); } });
}
/** a marca de cada um: a cada oito acertos, a luz cura e solta uma pena; o véu amarra e puxa */
function bonus(p, c, e) { const d = p.dimension; if (c === "anjo") { curar(p, 3); fx(d, "penas", acima(p.location, 1.4)); if (e?.isValid) rodar(p, c, { ...LINHAGENS.anjo.poderes[0], hit: 0 }); } else if (e?.isValid) { ef(e, "slowness", 2, 5); visual(d, "casulo_veu", e.location, 24, { escala: 0.8 }); rodar(p, c, { ...LINHAGENS.veu.poderes[2], hit: 0 }); } }
world.afterEvents.playerSwingStart.subscribe(({ player: p, swingSource: q }) => tentar(() => { const c = est(p).classe; if (!c || mao(p)?.typeId !== N + CL[c].katana) return; if (q === EntitySwingSource.Attack || (q === EntitySwingSource.Mine && noArco(p, CL[c].alcance, 0.4).length)) golpear(p); }, "golpe da classe"));
// quem fere é o golpe do combo, no tique certo, e não o toque seco do jogo
world.beforeEvents.entityHurt.subscribe((ev) => { const p = ev.damageSource.damagingEntity; if (golpeDoMod.on || ev.damageSource.cause !== "entityAttack" || p?.typeId !== "minecraft:player") return; const c = est(p).classe; if (c && mao(p)?.typeId === N + CL[c].katana) ev.cancel = true; });

// ---------- poderes e menus ----------
export function usar(p, cl, i) {
  const s = est(p), x = LINHAGENS[cl].poderes[i], t = system.currentTick; if (!x) return false; if ((s.selado ?? 0) > t) return void aviso(p, `§5Poderes trancados por §f${((s.selado - t) / 20).toFixed(1)}s`); if ((s.cd[x.id] ?? 0) > t) return void aviso(p, `§7${x.nome} volta em §f${((s.cd[x.id] - t) / 20).toFixed(1)}s`); if (t < (s.soltando ?? 0)) return;
  s.cd[x.id] = t + x.cd; s.soltando = t + 6; setCfg(p, "armado_" + cl, i); acao(p, x.gesto); aviso(p, `${LINHAGENS[cl].txt}${x.nome}`); if (x.final) cinema(p); rodar(p, cl, x); return true;
}
/** os poderes finais ganham uma volta de câmera curta; dá para desligar nos ajustes */
export function cinema(p) { if (cfg(p, "cinema", true) === false) return; const f = frente(p), c = { ...p.location }, l = { x: -f.z, y: 0, z: f.x }, livre = (v) => !tentar(() => p.dimension.getBlockFromRay(acima(c, 1.5), norm(sub(v, acima(c, 1.5))), { maxDistance: dist(v, acima(c, 1.5)), includePassableBlocks: false, includeLiquidBlocks: false }), "câmera"), a = acima(soma(soma(c, f, 3.6), l, 2), 1), b = acima(soma(soma(c, f, 2.4), l, -3), 2.4); if (!livre(a) || !livre(b)) return; est(p).intocavel = Math.max(est(p).intocavel ?? 0, system.currentTick + 30); cena(p, a, acima(c, 1.3), 0, 40); depois(1, () => p.isValid && cena(p, b, acima(c, 1.4), 1, 12)); depois(24, () => p.isValid && soltarCamera(p)); }
export function painel(p, cl) {
  const L = LINHAGENS[cl], u = Number(cfg(p, "armado_" + cl, 0)), x = L.poderes[u] ?? L.poderes[0], o = [[`Repetir: ${x.nome}\n${x.desc}`, () => usar(p, cl, x.i), IC + x.icone]]; for (const k of L.cats) o.push([`${k.nome}\n${k.n} poderes`, () => pagina(p, cl, k), IC + k.icone]);
  if (CL[cl]) o.push([`Estilos de luta\nAgora: ${estiloDe(p, cl)[0]}`, () => estilos(p, () => painel(p, cl)), IC + CL[cl].katana]); o.push(["Ajustes\nDestruição, cinema e jogadores", () => ajustes(p, () => painel(p, cl))]); if (cl === "oni") o.push(["Voltar a ser humano\nPerde os poderes de Oni", () => HUMANO.f(p)]); tela(p, L.nome, L.frase, o);
}
export const HUMANO = { f: (p) => {} };
function pagina(p, cl, k) { const t = system.currentTick, s = est(p); tela(p, k.nome, "Toque para soltar. Depois, é só usar a bola para repetir.", LINHAGENS[cl].poderes.filter((x) => x.cat === k.nome).map((x) => { const f = (s.cd[x.id] ?? 0) - t; return [`${x.nome}${f > 0 ? ` (${Math.ceil(f / 20)}s)` : ""}\n${x.desc}`, () => usar(p, cl, x.i), IC + x.icone]; }), () => painel(p, cl)); }
export function estilos(p, volta) { const c = est(p).classe; if (!c) return; const a = Number(cfg(p, "estilo_" + c, 0)); tela(p, "Estilos de luta", "Cada estilo tem três combos que se revezam. Usar a katana solta a técnica dele.", ESTILOS[c].map((e, i) => [`${i === a ? "» " : ""}${e[0]}\n${e[1]}`, () => { setCfg(p, "estilo_" + c, i); est(p).seq = undefined; acao(p, CL[c].an + e[3][0][2][0]); aviso(p, `${CL[c].txt}${e[0]} §7• técnica: §f${LINHAGENS[c].poderes[e[2]].nome}`); }, IC + LINHAGENS[c].poderes[e[2]].icone]), volta); }
export function ajustes(p, volta) { formulario(p, "Ajustes", [["liga", "Poderes quebram o terreno (vale para o mundo todo)", world.getDynamicProperty(N + "destruir") !== false], ["liga", "Câmera de cinema nos poderes finais", cfg(p, "cinema", true)], ["liga", "Meus golpes ferem outros jogadores", cfg(p, "ferir_jogadores", true)], ["liga", "Meus golpes ferem animais", cfg(p, "ferir_animais", true)], ["liga", "Sangue e cortes (vale para o mundo todo)", world.getDynamicProperty(N + "sangue") !== false]], (v) => { world.setDynamicProperty(N + "destruir", v[0]); setCfg(p, "cinema", v[1]); setCfg(p, "ferir_jogadores", v[2]); setCfg(p, "ferir_animais", v[3]); world.setDynamicProperty(N + "sangue", v[4]); aviso(p, "§aAjustes salvos"); }); }
const comBola = (p, id) => mao(p)?.typeId === N + id || veste(p, "Offhand")?.typeId === N + id;
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: it }) => tentar(() => {
  const id = (it?.typeId ?? "").replace(N, ""), cl = { orbe_anjo: "anjo", orbe_veu: "veu", orbe_oni: "oni", katana_angelico: "anjo", katana_veu: "veu" }[id]; if (!cl) return; const s = est(p); if ((s.usouC ?? 0) > system.currentTick) return; s.usouC = system.currentTick + 6;
  if (cl === "oni" ? !s.raca : s.classe !== cl) return aviso(p, desperto(p) ? "§dO seu poder vem do chapéu" : cl === "oni" ? "§4Só quem bebeu o sangue usa isto" : `§7Vista o haori do ${CL[cl].nome}`); if (/^katana/.test(id)) return void usar(p, cl, estiloDe(p, cl)[2]); if (p.isSneaking) return; usar(p, cl, Number(cfg(p, "armado_" + cl, 0)));
}, "usar a bola"));
// agachar 2 vezes: com a bola abre os poderes, com a katana abre os estilos
system.runInterval(() => { for (const p of jogadores()) { const s = est(p); if (!s.classe && !s.raca) continue; tentar(() => { const a = p.isSneaking, antes = s.agC; s.agC = a; if (!a || antes) return; const t = system.currentTick, dois = t - (s.agE ?? -99) <= 14; s.agE = t; if (!dois || (s.abriuC ?? 0) > t) return; const cl = s.classe && comBola(p, CL[s.classe].orbe) ? s.classe : s.raca && comBola(p, "orbe_oni") ? "oni" : undefined, kat = s.classe && mao(p)?.typeId === N + CL[s.classe].katana; if (!cl && !kat) return; s.agE = -99; s.abriuC = t + 16; if (cl) painel(p, cl); else estilos(p); }, "agachar da classe"); } }, 1);
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => { const s = est(p); s.laco = undefined; s.golpeAte = 0; s.seq = undefined; s.intocavel = system.currentTick + 40; });
export { esquivar, CURA_MEMBRO, destroi, linha };
