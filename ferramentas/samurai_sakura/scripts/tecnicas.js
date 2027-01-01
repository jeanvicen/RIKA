// Técnicas de quem não é jogador: Hashira, soldado, morador e Oni usam o mesmo livro. Cada um nasce com um elemento,
// uma personalidade e um punhado de técnicas sorteadas; por isso dois nunca lutam igual.
import { system, world } from "@minecraft/server";
import { N, tentar, cada, depois, repetir, fx, som, soma, sub, norm, dist, acima, achaChao, bloco, vazio, roda, sorte, escolha, perto, visual, apontar, rio, esfera, muralha, subida, corpoLuz, curar, vida, ef, enxerga, peito, empurrar, paraLonge, puxar, DIMENSOES, cabe, anel } from "./nucleo.js";
export const GENTE = N + "aldeao", ONI = N + "oni";
/** em golpe: o dano vem da técnica, não do soco, e ninguém começa outra por cima */
export const tecnicando = new Set();
/** quem está no meio de uma técnica ou de um treino, e por isso não recebe outra ordem */
export const ocupadoLutando = (e) => tecnicando.has(e.id) || e.hasTag("njs_duelo");
// ---------- elemento: a cor, o som e o que sobra em quem apanha ----------
const pega = (x, f) => { if (x.isValid) tentar(() => f(x), "elemento"); };
/** @type {Record<string, { de: string, cor: string, som: string, ao: (x: any, e: any) => void }>} */
export const ELEMENTO = {
  fogo: { de: "das Chamas", cor: "_fogo", som: "mob.blaze.shoot", ao: (x) => pega(x, (q) => q.setOnFire(3, true)) },
  mare: { de: "da Maré", cor: "_mare", som: "random.splash", ao: (x, e) => { ef(x, "slowness", 2, 1); paraLonge(x, e.location, 0.5, 0.2); } },
  trovao: { de: "do Trovão", cor: "_trovao", som: "item.trident.thunder", ao: (x) => { ef(x, "slowness", 0.9, 4); fx(x.dimension, "clarao_rosa", peito(x)); } },
  noite: { de: "da Noite", cor: "_noite", som: "mob.endermen.portal", ao: (x) => ef(x, "blindness", 1.6) },
  borboleta: { de: "da Borboleta", cor: "_borboleta", som: "mob.bee.aggressive", ao: (x) => ef(x, "poison", 4, 1) },
  neve: { de: "da Neve", cor: "_neve", som: "random.glass", ao: (x) => { ef(x, "slowness", 3, 2); ef(x, "weakness", 3); } },
  vento: { de: "do Vento", cor: "_vento", som: "mob.bat.takeoff", ao: (x, e) => paraLonge(x, e.location, 0.7, 0.55) },
  sakura: { de: "da Sakura", cor: "", som: "break.cherry_leaves", ao: (x, e) => curar(e, 3) },
  sangue: { de: "de Sangue", cor: "_carmesim", som: "mob.slime.small", ao: (x, e) => { curar(e, 5); ef(x, "wither", 2); } },
  ossos: { de: "de Ossos", cor: "_neve", som: "mob.skeleton.death", ao: (x) => ef(x, "weakness", 4, 1) },
  sombra: { de: "das Sombras", cor: "_noite", som: "mob.warden.heartbeat", ao: (x) => { ef(x, "blindness", 2); ef(x, "slowness", 1.5, 1); } },
};
const DO_ONI = ["sangue", "ossos", "sombra", "fogo", "trovao", "neve"], DE_GENTE = ["fogo", "mare", "trovao", "noite", "borboleta", "neve", "vento", "sakura"];
// ---------- personalidade: muda o ritmo, a coragem e o que ela fala ----------
/** @type {Record<string, { nome: string, ritmo: number, foge: number, rende: number, fala: string[], luta: string[] }>} */
export const JEITOS = {
  valente: { nome: "valente", ritmo: 0.75, foge: 0, rende: 0.1, fala: ["Medo? Não sei o que é isso.", "Hoje eu treino até cair."], luta: ["Pode vir!", "Mais forte!"] },
  calmo: { nome: "calmo", ritmo: 1.1, foge: 0.15, rende: 0.35, fala: ["Respire. O resto vem sozinho.", "O silêncio também ensina."], luta: ["Devagar e certo.", "Eu já vi esse golpe."] },
  orgulhoso: { nome: "orgulhoso", ritmo: 0.85, foge: 0, rende: 0.05, fala: ["Ninguém corta mais bonito que eu.", "Anote: fui eu."], luta: ["Só isso?", "Ajoelhe-se."] },
  brincalhao: { nome: "brincalhão", ritmo: 0.9, foge: 0.1, rende: 0.4, fala: ["Escondi o martelo do ferreiro de novo.", "Aposto um doce que eu ganho."], luta: ["Opa, quase!", "Essa fez cócegas!"] },
  timido: { nome: "tímido", ritmo: 1.3, foge: 0.35, rende: 0.6, fala: ["Ah... oi.", "Eu treino de noite, quando ninguém vê."], luta: ["D-desculpe!", "Eu consigo, eu consigo!"] },
  sabio: { nome: "sábio", ritmo: 1, foge: 0.1, rende: 0.3, fala: ["A lâmina é a última resposta.", "Toda árvore já foi vento."], luta: ["Aprenda com este.", "Você se abriu."] },
  feroz: { nome: "feroz", ritmo: 0.6, foge: 0, rende: 0.02, fala: ["Falta inimigo nesta terra.", "Afiei de novo."], luta: ["RAAAH!", "Não corra!"] },
  leal: { nome: "leal", ritmo: 0.95, foge: 0, rende: 0.15, fala: ["Por esta casa eu dou tudo.", "Palavra dada não volta."], luta: ["Por todos nós!", "Atrás de mim!"] },
  curioso: { nome: "curioso", ritmo: 1, foge: 0.2, rende: 0.5, fala: ["O que tem depois do mar?", "Desenhei um mapa novo."], luta: ["Como você fez isso?", "Que golpe é esse?"] },
  sonhador: { nome: "sonhador", ritmo: 1.15, foge: 0.2, rende: 0.5, fala: ["Sonhei que a lua era rosa.", "Um dia vou ver o castelo por dentro."], luta: ["Como no meu sonho!", "Pelas estrelas!"] },
};
const texto = (e, k) => { const v = e.getDynamicProperty(N + k); return v === undefined ? "" : String(v); };
export const jeitoDe = (e) => { let k = texto(e, "jeito"); if (!JEITOS[k]) { k = escolha(Object.keys(JEITOS)); e.setDynamicProperty(N + "jeito", k); } return JEITOS[k]; };
export const elementoDe = (e) => { let k = texto(e, "estilo"); if (!ELEMENTO[k]) { k = escolha(e.typeId === ONI ? DO_ONI : DE_GENTE); e.setDynamicProperty(N + "estilo", k); } return ELEMENTO[k]; };

// ---------- quem é inimigo de quem ----------
export const oniMau = (e) => e.typeId === ONI && e.matches({ families: ["monster"] });
const temCorpo = (x) => !["Creative", "Spectator"].includes(String(x.getGameMode())) && x.matches({ families: ["player"] });
/** brigas pessoais, que não seguem a regra dos lados
 * @type {((e: any, x: any) => boolean)[]} */
export const hostilExtra = [];
/** e ataca x? jogador disfarçado de bicho não é reconhecido por ninguém */
export function hostil(e, x) {
  if (!x?.isValid || x.id === e.id || !x.getComponent("minecraft:health") || x.hasTag("njsakura_amigo")) return false;
  if (hostilExtra.some((f) => f(e, x))) return true;
  if (oniMau(e)) return x.typeId === "minecraft:player" ? temCorpo(x) && !poupado(e, x) : x.typeId === ONI ? !oniMau(x) : x.matches({ families: ["njsakura_povo"] }) || x.matches({ families: ["njsakura_servo"] }) || /villager|iron_golem/.test(x.typeId);
  return x.matches({ families: ["monster"] });
}
/** trégua: o clã promete não tocar em alguém. quem decide é onis.js
 * @type {{ f: (e: any, p: any) => boolean }} */
export const TREGUA = { f: () => false };
const poupado = (e, p) => TREGUA.f(e, p);
export function alvoDe(e, r = 22) { let m, k = 1e9; for (const x of perto(e.dimension, e.location, r)) { const h = dist(x.location, e.location); if (h < k && hostil(e, x) && enxerga(e, x)) { k = h; m = x; } } return m; }

// ---------- peças da coreografia ----------
export const gestoDe = (e, n) => tentar(() => e.isValid && e.playAnimation("animation.njsakura.povo." + n, { blendOutTime: 0.15 }), "gesto");
const encarar = (e, v) => tentar(() => { const l = e.location; e.setRotation({ x: 0, y: (Math.atan2(l.x - v.x, v.z - l.z) * 180) / Math.PI }); }, "encarar");
const plano = (a, b) => { const v = sub(b, a), h = Math.hypot(v.x, v.z) || 1; return { x: v.x / h, y: 0, z: v.z / h }; };
/** empurra de verdade a cada tique: o corpo desliza, não pula de um ponto ao outro */
function deslizar(e, dir, vel, ticks, passo, fim) { repetir(e, ticks, 1, (i) => { const v = e.getVelocity(), f = bloco(e.dimension, acima(soma(e.location, dir, 0.9), 1)); if (f && !vazio(f)) return false; e.applyImpulse({ x: dir.x * vel - v.x, y: 0, z: dir.z * vel - v.z }); passo?.(i); }, () => { if (e.isValid) { e.clearVelocity(); fim?.(); } }); }
function risco(c, v, dir, escala = 1.3, inclina = 0) { visual(c.d, "risco" + c.cor, v, 11, { dir, escala, tam: 32 + inclina }); }
const limpo = (e) => { const l = e.location; return { x: l.x, y: l.y, z: l.z }; };
/** fere quem for inimigo ali; no treino só toca, sem tirar vida */
function bate(c, v, r, dano, op = {}) {
  const l = c.treino ? (c.x?.isValid && dist(c.x.location, v) <= r + 0.5 ? [c.x] : []) : perto(c.d, v, r).filter((x) => hostil(c.e, x));
  for (const x of l) { if (!c.e.isValid || !x.isValid) continue; fx(c.d, c.cor ? "clarao_rosa" : "petalas", peito(x));
    if (c.treino) { c.toque?.(x); if (x.typeId !== "minecraft:player") gestoDe(x, escolha(["aparar", "esquiva", "aparar"])); paraLonge(x, c.e.location, 0.25, 0.12); som(c.d, "random.anvil_land", x.location, 1.9, 0.3); continue; }
    tentar(() => x.applyDamage(Math.max(1, dano * c.dano), { cause: /** @type {any} */ ("entityAttack"), damagingEntity: c.e }), "técnica"); if (!x.isValid) continue; if (op.joga) paraLonge(x, op.de ?? v, op.joga, op.cima ?? 0.35); if (!op.seco) c.el.ao(x, c.e); }
  return l.length;
}
const chaoDe = (d, v) => ({ ...v, y: achaChao(d, v, 4, 8) ?? v.y });
// ---------- o livro: [nome, alcance mínimo, alcance máximo, descanso, o que acontece] ----------
/** @typedef {{ e: any, x: any, d: any, el: any, cor: string, dano: number, treino: boolean, toque?: (x: any) => void }} Cena */
/** @type {Record<string, { nome: string, min: number, max: number, cd: number, oni?: boolean, dura: number, f: (c: Cena) => void }>} */
export const TECNICAS = {
  relampago: { nome: "Passo Relâmpago", min: 3, max: 14, cd: 70, dura: 16, f: (c) => { const { e, x, d } = c, a = limpo(e), dir = plano(a, x.location), n = Math.min(9, Math.ceil(dist(a, x.location) / 1.5) + 2); gestoDe(e, "investida"); corpoLuz(e, { qtd: 40, tempo: 0.6 }); som(d, "item.trident.riptide_1", a, 1.6, 0.7);
    deslizar(e, dir, 1.5, n, (i) => { if (i % 2 === 0) { corpoLuz(e, { qtd: 16, tempo: 0.45 }); bate(c, acima(e.location, 1), 2.2, 0.7); } }, () => { const b = limpo(e); rio(d, acima(a, 1), acima(b, 1), { qtd: 40, tempo: 0.35, abre: 0.4, cor: c.cor }); risco(c, acima(soma(a, sub(b, a), 0.5), 1.1), dir, 2.2); som(d, "item.trident.throw", b, 1.5, 1); }); } },
  meialua: { nome: "Meia-Lua Voadora", min: 4, max: 20, cd: 80, dura: 30, f: (c) => { const { e, x, d } = c; gestoDe(e, "corte1"); som(d, "item.trident.throw", e.location, 1.1, 1); depois(5, () => { if (!e.isValid) return; const o = acima(e.location, 1.1), dir = norm(sub(x.isValid ? peito(x) : soma(o, e.getViewDirection(), 5), o)), v = visual(d, "corte" + c.cor, o, 26, { dir, escala: 1.7 }); repetir(e, 22, 1, (i) => { const q = soma(o, dir, i * 1.05); if (!vazio(bloco(d, q))) { fx(d, "estouro", q); return false; } apontar(v, q, dir); if (i % 3 === 0 && bate(c, q, 1.9, 0.8)) { fx(d, "petalas", q); if (i % 6 === 0) som(d, c.el.som, q, 1.4, 0.5); } }); }); } },
  ciclone: { nome: "Ciclone", min: 0, max: 5, cd: 90, dura: 24, f: (c) => { const { e, d } = c; gestoDe(e, "giro"); repetir(e, 4, 5, (i) => { const v = e.location; gestoDe(e, "giro"); muralha(d, v, 1.6 + i * 0.7, { qtd: 40, tempo: 0.6, giro: 620, alto: 2.4, cor: c.cor }); for (let k = 0; k < 2; k++) { const a = i * 1.7 + k * 3.14; risco(c, acima(soma(v, { x: Math.cos(a), y: 0, z: Math.sin(a) }, 1.4), 0.9 + k * 0.5), { x: -Math.sin(a), y: 0.1, z: Math.cos(a) }, 1.8); } bate(c, acima(v, 1), 3.6, 0.45, { joga: i === 3 ? 0.9 : 0, de: v }); som(d, "item.trident.riptide_3", v, 1.2 + i * 0.15, 0.6); }); } },
  queda: { nome: "Queda do Céu", min: 2.5, max: 13, cd: 110, dura: 26, f: (c) => { const { e, x, d } = c, a = limpo(e); gestoDe(e, "salto"); som(d, "mob.bat.takeoff", a, 0.8, 1); subida(d, a, 1, { qtd: 26, tempo: 0.6, alto: 3, cor: c.cor }); depois(3, () => { if (!e.isValid || !x.isValid) return; const v = sub(x.location, e.location); e.clearVelocity(); e.applyImpulse({ x: Math.max(-1, Math.min(1, v.x / 11)), y: 0.78, z: Math.max(-1, Math.min(1, v.z / 11)) }); });
    depois(17, () => { if (!e.isValid) return; const v = e.getVelocity(); e.applyImpulse({ x: 0, y: -0.9 - v.y, z: 0 }); }); depois(21, () => { if (!e.isValid) return; const v = chaoDe(d, limpo(e)); esfera(d, acima(v, 0.4), 0.4, 4.4, { qtd: 70, tempo: 0.5, giro: 60, cor: c.cor }); visual(d, "selo", acima(v, 0.06), 20, { escala: 2.4 }); bate(c, acima(v, 0.6), 4.2, 1.5, { joga: 0.8, cima: 0.5 }); som(d, "mace.smash_air", v, 0.9, 1); som(d, c.el.som, v, 0.8, 0.8); }); } },
  rajada: { nome: "Cinco Ventos", min: 0, max: 4.5, cd: 85, dura: 22, f: (c) => { const { e, x, d } = c; gestoDe(e, "rajada"); repetir(e, 5, 4, (i) => { const t = x.isValid ? x.location : e.location, dir = plano(e.location, t), q = soma(acima(e.location, 0.7 + (i % 3) * 0.45), dir, 1.5); e.applyImpulse({ x: dir.x * 0.16, y: 0, z: dir.z * 0.16 }); risco(c, q, { x: dir.x + (i % 2 ? 0.4 : -0.4) * dir.z, y: (i % 2 ? 0.3 : -0.3), z: dir.z - (i % 2 ? 0.4 : -0.4) * dir.x }, i === 4 ? 2.1 : 1.3, i % 2 ? -10 : 10); bate(c, q, 2.4, i === 4 ? 0.9 : 0.35, { joga: i === 4 ? 0.9 : 0, de: e.location }); som(d, "item.trident.throw", q, 1.4 + i * 0.12, 0.7); }); } },
  sumico: { nome: "Passo Fantasma", min: 2, max: 18, cd: 100, dura: 18, f: (c) => { const { e, x, d } = c; corpoLuz(e, { qtd: 60, tempo: 0.9 }); esfera(d, peito(e), 1.4, 0.1, { qtd: 40, tempo: 0.35, giro: 500, cor: c.cor }); som(d, "mob.endermen.portal", e.location, 1.3, 0.6); ef(e, "invisibility", 0.35);
    depois(6, () => { if (!e.isValid || !x.isValid) return; const f = x.getViewDirection(), v = cabe(d, soma(x.location, { x: -f.x, y: 0, z: -f.z }, 1.8)); if (dist(v, x.location) < 5) e.teleport(v, { facingLocation: x.location }); gestoDe(e, "corte2"); corpoLuz(e, { qtd: 40, tempo: 0.4 }); depois(3, () => { if (!e.isValid || !x.isValid) return; risco(c, peito(x), plano(e.location, x.location), 1.9); bate(c, peito(x), 1.9, 1.3); som(d, "item.trident.throw", e.location, 1.7, 1); }); }); } },
  chuva: { nome: "Chuva de Lâminas", min: 4, max: 20, cd: 130, dura: 34, f: (c) => { const { e, x, d } = c; gestoDe(e, "conjura"); subida(d, e.location, 1.2, { qtd: 30, tempo: 1, alto: 4, cor: c.cor }); repetir(e, 9, 3, (i) => { if (!x.isValid) return false; const b = soma(x.location, { x: sorte(-2.6, 2.6), y: 0, z: sorte(-2.6, 2.6) }), t = soma(b, { x: sorte(-1, 1), y: 9, z: sorte(-1, 1) }); rio(d, t, b, { qtd: 14, tempo: 0.3, abre: 0.15, cor: c.cor }); depois(5, () => { bate(c, acima(b, 0.6), 1.7, 0.45, { seco: i % 3 !== 0 }); fx(d, "estouro", acima(b, 0.3)); i % 2 || som(d, "item.trident.hit_ground", b, 1.5, 0.5); }); }); } },
  dragao: { nome: "Dragão Serpenteante", min: 3, max: 18, cd: 120, dura: 30, f: (c) => { const { e, x, d } = c; gestoDe(e, "conjura"); som(d, "mob.enderdragon.growl", e.location, 1.7, 0.5); let o = acima(e.location, 1.2); repetir(e, 9, 3, (i) => { if (!x.isValid) return false; const alvo = peito(x), k = (i + 1) / 9, l = norm(sub(alvo, e.location)), lado = { x: -l.z, y: 0, z: l.x }, q = soma(soma(acima(e.location, 1.2), sub(alvo, acima(e.location, 1.2)), k), { x: lado.x * Math.sin(i * 1.3) * 2.2 * (1 - k), y: Math.cos(i * 1.1) * 0.9 * (1 - k), z: lado.z * Math.sin(i * 1.3) * 2.2 * (1 - k) }); rio(d, o, q, { qtd: 34, tempo: 0.45, abre: 0.5, giro: 700, cor: c.cor }); bate(c, q, 2, 0.35, { seco: i < 7 }); o = q; }, () => { esfera(d, o, 0.3, 2.8, { qtd: 60, tempo: 0.4, giro: 300, cor: c.cor }); bate(c, o, 3, 0.9, { joga: 0.7 }); som(d, c.el.som, o, 0.9, 1); }); } },
  prisao: { nome: "Jaula de Mil Pétalas", min: 3, max: 16, cd: 150, dura: 30, f: (c) => { const { e, x, d } = c, v = limpo(x); gestoDe(e, "conjura"); som(d, "beacon.activate", v, 1.6, 0.6); if (!c.treino) ef(x, "slowness", 1.6, 5); repetir(e, 5, 5, (i) => muralha(d, v, 3.4 - i * 0.6, { qtd: 44, tempo: 0.4, giro: 300 + i * 90, alto: 3, cor: c.cor })); depois(26, () => { if (!e.isValid) return; esfera(d, acima(v, 1), 2.6, 0.1, { qtd: 70, tempo: 0.3, giro: 600, cor: c.cor }); bate(c, acima(v, 1), 2.6, 1.5); som(d, "random.glass", v, 0.8, 1); }); } },
  selo: { nome: "Flor do Chão", min: 2, max: 16, cd: 110, dura: 24, f: (c) => { const { e, x, d } = c, v = chaoDe(d, limpo(x)); gestoDe(e, "pisao"); depois(8, () => { visual(d, "selo", acima(v, 0.06), 30, { escala: 2.2 }); anel(d, acima(v, 0.3), 2.4, "petala", 16); som(d, "beacon.power", v, 1.8, 0.6); }); depois(20, () => { if (!e.isValid) return; subida(d, v, 2, { qtd: 70, tempo: 0.8, alto: 6, giro: 200, cor: c.cor }); esfera(d, acima(v, 1), 0.3, 3, { qtd: 50, tempo: 0.4, cor: c.cor }); bate(c, acima(v, 1), 3, 1.2, { joga: 0.3, cima: 0.85 }); som(d, "mace.smash_air", v, 1.2, 0.9); }); } },
  cruz: { nome: "Cruz Gêmea", min: 0, max: 7, cd: 90, dura: 18, f: (c) => { const { e, x, d } = c, dir = plano(e.location, x.location), l = { x: -dir.z, y: 0, z: dir.x }; gestoDe(e, "corte3"); for (const s of [-1, 1]) corpoLuz(e, { qtd: 50, tempo: 0.7, em: soma(e.location, l, s * 2) }); depois(6, () => { if (!e.isValid || !x.isValid) return; const q = peito(x); for (const s of [-1, 1]) { const o = acima(soma(e.location, l, s * 2), 1); rio(d, o, soma(q, sub(q, o), 0.5), { qtd: 24, tempo: 0.25, abre: 0.1, cor: c.cor }); risco(c, q, { x: dir.x + l.x * s, y: 0, z: dir.z + l.z * s }, 2); } bate(c, q, 2.2, 1.3, { joga: 0.6, de: e.location }); som(d, "item.trident.hit", q, 1.1, 1); }); } },
  recuo: { nome: "Mortal e Contra-Golpe", min: 0, max: 4, cd: 75, dura: 24, f: (c) => { const { e, x, d } = c, dir = plano(x.location, e.location); gestoDe(e, "mortal"); e.clearVelocity(); e.applyImpulse({ x: dir.x * 0.62, y: 0.42, z: dir.z * 0.62 }); rio(d, acima(e.location, 0.4), acima(soma(e.location, dir, 3), 1.6), { qtd: 20, tempo: 0.5, cor: c.cor }); som(d, "mob.bat.takeoff", e.location, 1.5, 0.6); depois(15, () => { if (!e.isValid || !x.isValid) return; encarar(e, x.location); gestoDe(e, "investida"); const f = plano(e.location, x.location); deslizar(e, f, 1.3, 5, undefined, () => { risco(c, acima(e.location, 1.1), f, 1.9); bate(c, acima(soma(e.location, f, 0.6), 1), 2.8, 1.2, { joga: 0.5, de: e.location }); som(d, "item.trident.throw", e.location, 1.3, 1); }); }); } },
  // ---- só de Oni ----
  garras: { nome: "Garras Famintas", min: 0, max: 6, cd: 65, dura: 18, oni: true, f: (c) => { const { e, x, d } = c; gestoDe(e, "garra"); const dir = plano(e.location, x.location); deslizar(e, dir, 0.9, 5); repetir(e, 3, 5, (i) => { gestoDe(e, "garra"); const q = soma(acima(e.location, 1.2), dir, 1.5); for (const k of [-0.35, 0, 0.35]) risco(c, acima(q, k), { x: dir.x + dir.z * (i % 2 ? 0.5 : -0.5), y: 0, z: dir.z - dir.x * (i % 2 ? 0.5 : -0.5) }, 1.1, i % 2 ? 12 : -12); bate(c, q, 2.3, 0.5); som(d, "mob.ravager.bite", q, 1.3, 0.6); }); } },
  terremoto: { nome: "Passo do Terremoto", min: 0, max: 12, cd: 130, dura: 24, oni: true, f: (c) => { const { e, x, d } = c, v = limpo(e), dir = plano(v, x.location); gestoDe(e, "pisao"); depois(9, () => { som(d, "mace.smash_air", v, 0.6, 1.4); repetir(e, 8, 2, (i) => { const q = chaoDe(d, soma(v, dir, 1.5 + i * 1.4)); visual(d, "raizes", q, 18, { escala: 0.5 + i * 0.07, giro: i * 50 }); subida(d, q, 0.9, { qtd: 14, tempo: 0.5, alto: 2, cor: c.cor }); bate(c, acima(q, 0.6), 1.9, 0.8, { joga: 0.3, cima: 0.6 }); som(d, "dig.stone", q, 0.6, 1); }); }); } },
  lancas: { nome: "Lanças de Sangue", min: 3, max: 16, cd: 120, dura: 28, oni: true, f: (c) => { const { e, x, d } = c; gestoDe(e, "conjura"); som(d, "mob.evocation_illager.prepare_attack", e.location, 0.8, 0.8); repetir(e, 5, 5, () => { if (!x.isValid) return false; const q = chaoDe(d, limpo(x)); fx(d, "clarao_rosa", acima(q, 0.2)); depois(7, () => { visual(d, "lanca_sangue", q, 18, { escala: 0.9, giro: sorte(0, 360) }); bate(c, acima(q, 0.8), 1.5, 0.7, { joga: 0.2, cima: 0.6 }); som(d, "mob.evocation_fangs.attack", q, 0.9, 0.8); }); }); } },
  halito: { nome: "Hálito do Abismo", min: 0, max: 9, cd: 130, dura: 30, oni: true, f: (c) => { const { e, x, d } = c; gestoDe(e, "sopro"); som(d, "mob.ravager.roar", e.location, 1.1, 0.9); depois(9, () => repetir(e, 8, 2, (i) => { const o = acima(e.getHeadLocation(), 0), dir = norm(sub(x.isValid ? peito(x) : soma(o, e.getViewDirection()), o)), a = Math.sin(i) * 0.3, f = { x: dir.x + dir.z * a, y: dir.y, z: dir.z - dir.x * a }; rio(d, soma(o, f, 0.8), soma(o, f, 8), { qtd: 30, tempo: 0.4, abre: 1.6, giro: 500, cor: c.cor }); for (const k of [2.5, 5, 7.5]) bate(c, soma(o, f, k), 1.5, 0.22, { seco: i % 3 !== 0 }); })); } },
  mergulho: { nome: "Mergulho na Sombra", min: 3, max: 20, cd: 110, dura: 26, oni: true, f: (c) => { const { e, x, d } = c; visual(d, "poca_acido", acima(limpo(e), 0.05), 16, { escala: 0.8 }); som(d, "mob.warden.dig", e.location, 1.6, 0.6); ef(e, "invisibility", 0.8); depois(14, () => { if (!e.isValid || !x.isValid) return; const v = cabe(d, soma(x.location, { x: sorte(-1, 1), y: 0, z: sorte(-1, 1) }, 1.6)); e.teleport(v, { facingLocation: x.location }); gestoDe(e, "salto"); esfera(d, acima(v, 0.5), 0.3, 3, { qtd: 60, tempo: 0.5, cor: c.cor }); depois(4, () => { if (e.isValid) bate(c, acima(e.location, 1), 3.2, 1.2, { joga: 0.6, cima: 0.5 }); }); som(d, "mob.warden.emerge", v, 1.8, 0.6); }); } },
};
const LIVRO = Object.keys(TECNICAS).filter((k) => !TECNICAS[k].oni), SO_ONI = Object.keys(TECNICAS).filter((k) => TECNICAS[k].oni);
/** as técnicas dele, sorteadas uma vez e guardadas para sempre */
export function tecnicasDe(e, n = 3) { const g = texto(e, "tecs").split(",").filter((k) => TECNICAS[k]); if (g.length) return g; const fonte = (e.typeId === ONI ? [...SO_ONI, ...SO_ONI, ...LIVRO] : LIVRO).slice(), l = []; while (l.length < n && fonte.length) { const k = fonte.splice(Math.floor(Math.random() * fonte.length), 1)[0]; if (!l.includes(k)) l.push(k); } guardarTecnicas(e, l); return l; }
export const guardarTecnicas = (e, l) => e.setDynamicProperty(N + "tecs", l.join(","));
export const nomeTecnica = (e, k) => `${TECNICAS[k].nome} ${elementoDe(e).de}`;
/** faz uma técnica agora. op: treino (sem dano), dano (multiplica), toque(x), calado */
export function executar(e, x, k, op = {}) {
  const t = TECNICAS[k]; if (!t || !e.isValid || !x?.isValid || tecnicando.has(e.id)) return false; const el = elementoDe(e); tecnicando.add(e.id); encarar(e, x.location);
  // o nome do golpe aparece em cima da cabeça, como num anime
  if (!op.calado) grito(e, nomeTecnica(e, k)); tentar(() => t.f({ e, x, d: e.dimension, el, cor: el.cor, dano: op.dano ?? 8, treino: !!op.treino, toque: op.toque }), "técnica " + k);
  const id = e.id; depois(t.dura, () => { tecnicando.delete(id); if (e.isValid) encarar(e, x.isValid ? x.location : soma(e.location, e.getViewDirection())); }); return true;
}
/** quem cuida do nome em cima da cabeça é vila.js; aqui só se pede
 * @type {{ f: (e: any, t: string) => void }} */
export const FALA = { f: () => {} };
const grito = (e, t) => FALA.f(e, t);

// ---------- a luta: cada um no seu ritmo, com as suas técnicas ----------
/** quem luta e com que força; vila.js e onis.js se inscrevem. devolve undefined para quem não luta agora
 * @type {((e: any) => { dano: number, n: number, ritmo?: number } | undefined)[]} */
export const LUTADORES = [];
const prontos = new Map(); let gente = [];
cada(30, () => { gente = []; for (const d of DIMENSOES) try { const w = world.getDimension(d); for (const type of [GENTE, ONI]) gente.push(...w.getEntities({ type })); } catch (e) { /* dimensão fechada */ } for (const k of prontos.keys()) if (!gente.some((e) => e.id === k)) prontos.delete(k); }, "lutadores");
cada(5, () => { const t = system.currentTick; let n = 0; for (const e of gente) { if (!e.isValid || ocupadoLutando(e) || (prontos.get(e.id) ?? 0) > t) continue; if (n++ > 10) break; prontos.set(e.id, t + 15 + Math.floor(Math.random() * 10)); if (tecnicando.size > 7) return;
  const q = LUTADORES.map((f) => f(e)).find(Boolean); if (!q) continue; const x = alvoDe(e, 18); if (!x) continue; const h = dist(e.location, x.location), j = jeitoDe(e), l = tecnicasDe(e, q.n).filter((k) => h >= TECNICAS[k].min && h <= TECNICAS[k].max); if (!l.length) continue; const k = escolha(l); if (Math.random() < 0.25) depois(TECNICAS[k].dura + 4, () => e.isValid && grito(e, escolha(j.luta)));
  if (executar(e, x, k, { dano: q.dano })) prontos.set(e.id, t + Math.round(TECNICAS[k].cd * j.ritmo * (q.ritmo ?? 1) * sorte(0.8, 1.3))); } }, "técnicas");
export { limpo, encarar, puxar, empurrar, vida };
