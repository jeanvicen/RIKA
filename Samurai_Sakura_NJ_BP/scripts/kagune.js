// As kagunes: cinco tipos, do Rank C ao Dragão. Nascem das costas, caçam sozinhas, longe conforme o nível, e se fecham em volta dele quando ele agacha.
import { system } from "@minecraft/server";
import { N, est, tentar, cfg, setCfg, jogadores, cada, depois, repetir, fx, som, soma, sub, norm, dist, tam, acima, peito, frente, visual, remover, levar, apontar, inimigos, ameacas, ehAlvo, enxerga, naMira, pontoMira, achaChao, ferir, area, puxar, empurrar, paraLonge, curar, ef, defesa, FORCA, tremer, veste, vestir, item, guardarPeca, devolverPeca, aviso, roda, esfera, muralha, subida, rio, largar } from "./nucleo.js";
import { acao } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder, PODERES } from "./registro.js";
import { rodear, soltarCamera } from "./camera.js";
import { virarDeus, voltarDoDeus } from "./deuses.js";
import { furia } from "./furia.js";
import { naCama } from "./chapeu.js";
import { invocar } from "./servos.js";
/** [nome, jeito, cor das partículas, ícone, golpe, espera, dano] */
export const TIPOS = {
  rinkaku: ["Rinkaku", "Tentáculos da cintura: furam muitos de uma vez e curam você", "carmesim", "k_rinkaku", "r", 17, 1],
  ukaku: ["Ukaku", "Asas de cristal: o mais rápido, atira lascas que perseguem", "carmesim", "k_ukaku", "u", 13, 0.55],
  koukaku: ["Koukaku", "Lâminas blindadas: lento, mas parte tudo e aguenta mais", "noite", "k_koukaku", "k", 25, 1.9],
  bikaku: ["Bikaku", "Cauda da lombar: equilibrado, varre quem estiver em volta", "mare", "k_bikaku", "b", 19, 1.25],
  quimera: ["Quimera", "Dois ou mais tipos no mesmo corpo, cada golpe vem de um", "carmesim", "k_quimera", "r", 15, 1.1],
};
export const NIVEL = ["", "Rank C: Broto", "Rank B: Caçador", "Rank A: Predador", "Rank S: Devorador", "Rank SS: Meia Kakuja", "Rank SSS: Kakuja", "O Dragão"];
/** até onde elas pegam, em blocos, e quantas batem juntas */
export const ALCANCE = [0, 8, 12, 17, 23, 30, 40, 46]; const JUNTAS = [0, 1, 2, 2, 3, 4, 5, 7];
export const agora = (p) => { const s = est(p); return s.gigante?.k === "kagune" ? (s.gigante.pronto ? { t: "rinkaku", n: 7, pronto: true } : undefined) : s.kagune; };
const peca = (k) => `kagune_${k.t}_${k.n}`, ultimo = (p) => ({ t: TIPOS[String(cfg(p, "kagune_t", "rinkaku"))] ? String(cfg(p, "kagune_t", "rinkaku")) : "rinkaku", n: Math.max(1, Math.min(7, Number(cfg(p, "kagune_n", 1)))) });
const dano = (k) => (8 + k.n * 4) * TIPOS[k.t][6];
FORCA.push((p) => 1 + (est(p).kagune?.n ?? 0) * 0.08);

// ---------- nascer e recolher ----------
export function kagune(p, t, n) {
  const s = est(p), d = p.dimension, a = s.kagune; n = Math.max(0, Math.min(7, Math.round(n))); if (n === 0) return recolher(p); if (!TIPOS[t]) return; if (a && !a.pronto) return;
  if (n < 7 && a?.t === t && a.n === n) return; if (s.fora || s.forma || s.avatar || s.florindo || s.virando || (s.gigante && s.gigante.k !== "kagune")) return aviso(p, "§cVolte ao normal primeiro"); if (naCama(p)) return aviso(p, "§cLevante do chapéu primeiro");
  if (s.gigante) { if (n === 7) return; voltarDoDeus(p, false); } if (s.furia > 0) furia(p, 0); setCfg(p, "kagune_t", t); setCfg(p, "kagune_n", n);
  if (n === 7) { recolher(p, true); return virarDeus(p, "kagune"); }
  const k = { t, n, pronto: false }, cor = "_" + TIPOS[t][2], filma = n > 2 && cfg(p, "cinema", true) !== false, troca = !!a && n < 5, T = troca ? 14 : [0, 14, 14, 28, 28, 50, 51][n], t0 = system.currentTick, vivo = () => p.isValid && s.kagune === k; s.kagune = k; s.intocavel = Math.max(s.intocavel ?? 0, t0 + T + 14); if (filma) s.cenaAte = t0 + T + 34;
  // ele se curva, os dedos estalam e a força sobe pelas costas
  acao(p, n > 4 ? "kag_apoteose" : n > 2 && !troca ? "kag_brota" : "kag_estalo"); ef(p, "slowness", T / 20, 6); som(d, "mob.warden.heartbeat", p.location, 0.8, 2); if (n > 3) som(d, "mob.wolf.growl", p.location, 0.5, 2);
  if (filma) { const g = Math.atan2(-frente(p).z, -frente(p).x) + 0.55; repetir(p, T + 32, 1, (i) => { if (!vivo()) return false; const u = Math.min(1, Math.max(0, (i - T + 5) / 14)), z = u * u * (3 - 2 * u); rodear(p, acima(p.location, 1.25 + z * 0.5), g + i * 0.012 + z * 2.5, 2.7 + z * (2.6 + n * 0.75), 0.5 + z * (0.5 + n * 0.14)); }, () => soltarCamera(p)); }
  repetir(p, Math.floor(T / 3), 3, (i) => { if (!vivo()) return false; const c = costas(p), u = (i * 3) / T; esfera(d, c, 2.6 + n * 0.45 - u * 1.4, 0.1, { qtd: 12 + n * 6, tempo: 0.5, giro: 420, cor }); if (n > 2) subida(d, p.location, 1.2 + n * 0.3, { qtd: 6 + n * 3, tempo: 0.8, giro: 220, alto: 1.5 + n * 0.5, cor }); if (n > 3 && i % 2 === 0) rio(d, acima(roda(p.location, 4 + n * 0.6, i * 1.3), 0.2), c, { qtd: 16, tempo: 0.5, abre: 0.4, giro: 500, cor }); if (i % 3 === 0) { som(d, "mob.warden.heartbeat", p.location, 0.9 + u * 0.6, 2); tremer(p, 0.06 + n * 0.03, 0.25); } if (n > 4 && i % 4 === 1) muralha(d, p.location, 3.4 - u, { qtd: 30, tempo: 0.7, giro: 300, alto: 3, cor }); });
  depois(T, () => { if (!vivo()) return; guardarPeca(p, "Head"); vestir(p, "Head", item(peca(k))); k.pronto = true; const c = costas(p), f = frente(p);
    // uma rajada para cada fio que rasga o ar
    for (let i = 0; i < n + 2; i++) { const g = Math.atan2(-f.z, -f.x) + (i / (n + 1) - 0.5) * 2.6, v = { x: Math.cos(g), y: 0.5 + (i % 2) * 0.5, z: Math.sin(g) }; rio(d, c, soma(c, norm(v), 2.5 + n * 0.8), { qtd: 16 + n * 2, tempo: 0.5, abre: 0.5, giro: 260, cor }); depois(i * 2, () => som(d, "mob.enderdragon.flap", p.location, 1.5 - n * 0.1, 0.7)); }
    fx(d, "clarao" + cor, c); fx(d, "sopro" + cor, c); esfera(d, c, 0.3, 2 + n, { qtd: 24 + n * 14, tempo: 0.7, giro: 80, cor }); som(d, "random.glass", p.location, 0.6, t === "ukaku" ? 1.4 : 0.6); som(d, "mob.evocation_illager.prepare_attack", p.location, 0.7, 0.8); tremer(p, 0.15 + n * 0.12, 0.4); for (const e of area(p, p.location, 3 + n * 0.8, n * 3, { joga: 0.6 + n * 0.18, cima: 0.35, quieto: true })) ef(e, "slowness", 2, 1); aviso(p, `§c${TIPOS[t][0]} §7• §f${NIVEL[n]}`);
    if (n > 4) depois(14, () => { if (!vivo()) return; const o = { ...p.location }; som(d, "mob.enderdragon.growl", o, n > 5 ? 0.7 : 1, 2.4); som(d, "mob.warden.roar", o, 1.2, 1); tremer(p, 0.8, 0.8); for (let i = 0; i < n - 2; i++) depois(i * 3, () => { muralha(d, o, 3 + i * 3, { qtd: 70, tempo: 0.8, giro: 60, alto: 5 - i * 0.6, cor }); if (vivo()) for (const e of inimigos(p, o, 4 + i * 3)) { ef(e, "slowness", 3, 2); paraLonge(e, o, 0.9, 0.3); } }); });
    if (n > 3) p.onScreenDisplay.setTitle("§4" + TIPOS[t][0].toUpperCase(), { subtitle: "§f" + NIVEL[n], fadeInDuration: 5, stayDuration: 30, fadeOutDuration: 12 });
  });
}
export function recolher(p, quieto = false) {
  const s = est(p), k = s.kagune; if (!k) { if (s.gigante?.k === "kagune") voltarDoDeus(p, false); return; } s.kagune = undefined; s.cenaAte = 0; soltarCamera(p); if (/^njsakura:kagune_/.test(veste(p, "Head")?.typeId ?? "") || k.pronto) devolverPeca(p, "Head"); soltarFios(p); for (const e of ["speed", "jump_boost", "resistance"]) p.removeEffect(e);
  const c = costas(p), cor = "_" + TIPOS[k.t][2]; esfera(p.dimension, c, 2 + k.n * 0.5, 0.1, { qtd: 20 + k.n * 10, tempo: 0.6, giro: 300, cor }); som(p.dimension, "mob.enderdragon.flap", p.location, 1.3, 0.8); if (!quieto) aviso(p, "§cA kagune voltou para dentro de você");
}
largar.kagune = (p) => { if (est(p).kagune) recolher(p, true); };
const costas = (p, k) => { const f = frente(p), g = k?.n === 7; return { x: p.location.x - f.x * (g ? 1 : 0.3), y: p.location.y + (g ? 7 : p.isSneaking ? 0.9 : 1.1), z: p.location.z - f.z * (g ? 1 : 0.3) }; };

// ---------- os golpes ----------
// Os fios que ele veste é que vão até o alvo: a ficha do jogador guarda três alvos por vez, e o desenho estica o fio das costas até lá.
let semFicha = false; const VAZIO = [0, 1, 2].map((j) => `${N}kg_d${j}`);
/** aponta os fios do grupo j para v. Devolve falso quando outro mod trocou a ficha do jogador e ela não tem esses campos */
function mirar(p, j, v) {
  if (semFicha) return false; const o = costas(p), w = sub(v, o), c = tam(w) || 0.01;
  try { p.setProperty(`${N}kg_y${j}`, Math.max(-180, Math.min(180, (Math.atan2(-w.x, w.z) * 180) / Math.PI))); p.setProperty(`${N}kg_p${j}`, Math.max(-90, Math.min(90, (Math.asin(w.y / c) * 180) / Math.PI))); p.setProperty(VAZIO[j], Math.max(0.2, Math.min(63, c))); return true; } catch { semFicha = true; return false; }
}
const soltarFio = (p, j) => { if (!semFicha && p.isValid) tentar(() => p.setProperty(VAZIO[j], 0), "soltar fio"); };
const soltarFios = (p) => { for (const j of [0, 1, 2]) soltarFio(p, j); est(p).kagFios = undefined; };
/** o fio das costas dá a volta no corpo, estica e crava; onde() diz o ponto a cada tique. ao() roda na hora em que encosta */
export function estica(p, onde, i, cor, ao, dura = 13) {
  const d = p.dimension, k0 = agora(p); if (k0 && k0.n < 7 && !semFicha) return esticaVestido(p, onde, i, cor, ao, dura); let e, ult;
  repetir(p, dura, 1, (q) => { const v0 = onde() ?? ult; if (!v0 || p.dimension.id !== d.id) return false; ult = v0; const o = costas(p, agora(p)), v = sub(v0, o), c = tam(v), u = q > dura - 5 ? (dura - q) / 5 : 1; e ??= visual(d, "kagune_golpe_" + cor, o, 0, { modo: i % 5, dir: v, tam: c }); if (!e) return false; apontar(e, o, v, Math.max(0.5, c * u)); if (q === 3) ao?.(v0); }, () => remover(e));
}
function esticaVestido(p, onde, i, cor, ao, dura) {
  const d = p.dimension, s = est(p), j = ((i % 3) + 3) % 3; s.kagAtaca = system.currentTick + dura + 6; const fios = (s.kagFios ??= [0, 0, 0]), vez = ++fios[j], seu = () => s.kagFios === fios && fios[j] === vez; let ult, e;
  dura = Math.max(dura, 12); som(d, "mob.enderdragon.flap", p.location, 1.6, 0.35);
  repetir(p, dura, 1, (q) => {
    const v0 = onde() ?? ult; if (!v0 || p.dimension.id !== d.id || !est(p).kagune) return false; ult = v0; const o = costas(p), v = sub(v0, o), c = tam(v), volta = q > dura - 5;
    if (seu()) { if (volta) soltarFio(p, j); else if (!mirar(p, j, v0)) { soltarFios(p); estica(p, onde, i, cor, ao, dura); return false; } }
    // em primeira pessoa o corpo não aparece: só ali entra um fio solto, saindo do mesmo lugar
    e ??= visual(d, "kagune_golpe_" + cor, o, 0, { modo: 5 + (((i % 5) + 5) % 5), dir: v, tam: c }); if (e) apontar(e, o, v, Math.max(0.5, c * (volta ? (dura - q) / 5 : 1)));
    if (q === 4) ao?.(v0);
  }, () => { remover(e); if (seu()) soltarFio(p, j); });
}
const estala = (d, v, cor) => { fx(d, "fagulha_" + cor, v); fx(d, "sopro_" + cor, v); };
/** uma batida da kagune no alvo, do jeito do tipo. forte: conta em dobro e joga longe */
export function golpear(p, x, i, forte = false) {
  const k = agora(p); if (!k?.pronto || !x?.isValid) return; const d = p.dimension; let t = k.t; if (t === "quimera") t = ["rinkaku", "ukaku", "koukaku", "bikaku"][i % (k.n > 3 ? 4 : 2)]; const [, , cor, , letra] = TIPOS[t], q = dano({ t, n: k.n }) * (forte ? 1.7 : 1);
  if (t === "ukaku") { const f = frente(p), l = i % 2 ? 1 : -1, n = forte ? 4 : 2; for (let j = 0; j < n; j++) depois(j * 2, () => { if (!p.isValid) return; const o = { x: p.location.x - f.x * 0.6 - f.z * l * (0.9 + j * 0.3), y: p.location.y + 1.9 + j * 0.35, z: p.location.z - f.z * 0.6 + f.x * l * (0.9 + j * 0.3) }; const v = x.isValid ? norm(sub(peito(x), o)) : p.getViewDirection(); atirar(p, { de: o, dir: norm({ x: v.x - f.z * l * 0.35, y: v.y + 0.18, z: v.z + f.x * l * 0.35 }), alvo: x, modelo: "kagune_lasca", escala: 0.7 + k.n * 0.12, vel: 1.7 + k.n * 0.08, curva: 0.42, vida: 44, dano: q, raio: 1.3, trilha: "fagulha_carmesim", ao: (e) => { if (e.isValid) paraLonge(e, p.location, 0.35, 0.15); }, fim: (z) => estala(d, z, "carmesim") }); som(d, "random.glass", o, 1.5 + j * 0.1, 0.5); }); return; }
  estica(p, () => (x.isValid ? peito(x) : undefined), i, letra, () => {
    if (!p.isValid || !x.isValid) return; const v = peito(x); estala(d, v, cor); som(d, letra === "k" ? "random.anvil_land" : "item.trident.hit", v, letra === "k" ? 1.5 : 0.8 + (i % 3) * 0.15, letra === "k" ? 0.5 : 0.9);
    if (letra === "k") { fx(d, "clarao_noite", v); tremer(p, 0.12, 0.15); for (const e of inimigos(p, x.location, 2.4)) { ferir(p, e, q, { quieto: true }); ef(e, "slowness", 2, 2); paraLonge(e, p.location, forte ? 2 : 0.9, 0.3); } }
    else if (letra === "b") for (const e of inimigos(p, x.location, 2 + k.n * 0.25)) { ferir(p, e, q, { quieto: true }); paraLonge(e, p.location, forte ? 1.9 : 0.8, 0.35); }
    else { ferir(p, x, q, { quieto: true }); if (k.pronto) curar(p, 0.5 + k.n * 0.25); if (forte && x.isValid) paraLonge(x, p.location, 1.5, 0.4); }
  });
}
/** levanta, aperta e arremessa */
function erguer(p, x) { const k = agora(p); if (!k?.pronto) return; const cor = TIPOS[k.t][2]; for (const i of [0, 2, 4].slice(0, 1 + Math.floor(k.n / 3))) estica(p, () => (x.isValid ? peito(x) : undefined), i, TIPOS[k.t][4] === "u" ? "r" : TIPOS[k.t][4], undefined, 24);
  repetir(p, 18, 1, (i) => { if (!x.isValid) return false; ef(x, "slowness", 1, 9); puxar(x, soma(acima(p.location, 3.6), frente(p), 4), 0.75, 0.8); if (i % 5 === 4) { ferir(p, x, dano(k) * 0.35, { quieto: true }); estala(p.dimension, peito(x), cor); } }, () => { if (!x.isValid || !p.isValid) return; ferir(p, x, dano(k) * 1.6, { quieto: true }); if (!x.isValid) return; empurrar(x, frente(p), 3.6, 0.5); fx(p.dimension, "clarao_" + cor, peito(x)); som(p.dimension, "random.explode", x.location, 1.5, 0.7); }); }

// ---------- elas agem sozinhas ----------
cada(5, () => { for (const p of jogadores()) { const s = est(p), k = agora(p); if (!k?.pronto) continue; const t = system.currentTick, n = k.n;
  if (n < 7) { if (veste(p, "Head")?.typeId !== N + peca(k)) { s.kagune = undefined; devolverPeca(p, "Head"); aviso(p, "§7A kagune se desfez"); continue; }
    if (t % 10 === 0) { const [, , cor] = TIPOS[k.t]; ef(p, "speed", 1.5, Math.min(4, k.t === "ukaku" ? 1 + Math.floor(n / 2) : k.t === "koukaku" ? 0 : Math.floor(n / 2))); ef(p, "jump_boost", 1.5, k.t === "ukaku" ? 3 : Math.min(2, Math.floor(n / 2))); if (k.t === "koukaku" || n > 4) ef(p, "resistance", 1.5, n > 3 ? 1 : 0); curar(p, k.t === "rinkaku" || k.t === "quimera" ? n * 0.22 : n * 0.1); if (n > 3 && t % 40 === 0) fx(p.dimension, "fagulha_" + cor, costas(p)); } }
  if (s.pose || cfg(p, "contra", true) === false || t < (s.kagEm ?? 0) || t < (s.cenaAte ?? 0)) continue;
  const louca = t < (s.kagLouca ?? 0), R = ALCANCE[n] * (louca ? 1.3 : 1), l = ameacas(p, p.location, R), foco = s.foco; if (foco?.isValid && t - (s.focoEm ?? -999) < 100 && ehAlvo(p, foco) && foco.dimension.id === p.dimension.id && dist(foco.location, p.location) < R && !l.some((e) => e.id === foco.id)) l.unshift(foco); const v = []; for (const e of l) { if (v.length >= JUNTAS[n] || s.kagVistos > 24) break; if (enxerga(p, e)) v.push(e); } if (!v.length) continue;
  s.kagEm = t + Math.max(6, (TIPOS[k.t][5] - n * 1.6) * (louca ? 0.55 : 1)); const vez = (s.kagVez = (s.kagVez ?? 0) + 1); mexer(p); if (vez % 6 === 0 && n > 2 && dist(v[0].location, p.location) < 14) { erguer(p, v[0]); continue; }
  for (let i = 0; i < JUNTAS[n]; i++) depois(i * 2, () => { const x = v[i % v.length]; if (p.isValid && x.isValid) golpear(p, x, vez + i); }); } }, "kagunes");
/** faz a kagune vestida chicotear junto com o golpe */
const mexer = (p, t = 10) => tentar(() => p.startItemCooldown("njsakura_gesto", t), "gesto da kagune");

// ---------- elas protegem: agachado, fecham em volta e nada passa; de pé, seguram parte ----------
const corta = (ev) => !!ev.damageSource.damagingEntity || !!ev.damageSource.damagingProjectile || /xplosion|projectile|contact|fallingBlock|lightning|thorns/i.test(String(ev.damageSource.cause));
defesa(14, (p, ev) => { const s = est(p), k = s.kagune; if (!k?.pronto || s.forma || s.fora) return; if (String(ev.damageSource.cause) === "fall") { ev.cancel = true; return true; } if (!p.isSneaking || !corta(ev)) return; ev.cancel = true; const q = ev.damageSource.damagingEntity; system.run(() => segurar(p, q, true)); return true; });
defesa(34, (p, ev) => { const s = est(p), k = s.kagune; if (!k?.pronto || s.forma || s.fora || !corta(ev) || Math.random() > 0.34 + k.n * 0.09 + (k.t === "koukaku" ? 0.1 : 0)) return; ev.cancel = true; const q = ev.damageSource.damagingEntity; system.run(() => segurar(p, q, false)); return true; });
function segurar(p, quem, fechado) { const s = est(p), k = s.kagune; if (!p.isValid || !k) return; const t = system.currentTick, [, , cor, , letra] = TIPOS[k.t], d = p.dimension;
  if ((s.kagGuarda ?? 0) < t) { s.kagGuarda = t + (fechado ? 7 : 18); som(d, letra === "k" ? "random.anvil_land" : "item.shield.block", p.location, letra === "k" ? 1.7 : 0.8, 0.7); fx(d, "fagulha_" + cor, soma(acima(p.location, 1.1), frente(p), 0.9)); if (!fechado) { const e = visual(d, "kagune_casulo_" + letra, p.location, 17, { giro: p.getRotation().y }); repetir(p, 16, 1, () => levar(e, p.location, p.getRotation().y)); } else muralha(d, p.location, 1.5, { qtd: 14 + k.n * 3, tempo: 0.5, giro: 420, alto: 2, cor: "_" + cor }); }
  if (quem?.isValid && ehAlvo(p, quem) && dist(quem.location, p.location) < ALCANCE[k.n] + 4 && (s.kagRevida ?? 0) < t) { s.kagRevida = t + 9; mexer(p); for (let i = 0; i < 1 + Math.floor(k.n / 3); i++) depois(3 + i * 2, () => p.isValid && golpear(p, quem, t + i, i === 0)); } }

// ---------- o painel ----------
const C = "Kagune";
/** liga a última kagune se estiver recolhida, espera ela nascer e só então solta o golpe */
const com = (min, f) => (p) => { const k = agora(p); if (k?.pronto && k.n >= min) { mexer(p); return f(p, k); } const u = k ?? ultimo(p); if (est(p).gigante || (k && !k.pronto)) return; kagune(p, u.t, Math.max(min, Math.min(6, u.n))); const novo = est(p).kagune; if (!novo) return; let i = 0; const espera = () => { if (!p.isValid || est(p).kagune !== novo || i++ > 40) return; if (!novo.pronto) return void depois(3, espera); depois(6, () => p.isValid && est(p).kagune === novo && f(p, novo)); }; espera(); };
poder(C, "kag_liga", "Soltar ou recolher a Kagune", "A última que você usou, com a cena de nascer", "k_rinkaku", (p) => { if (agora(p)) return recolher(p); const u = ultimo(p); kagune(p, u.t, u.n); }, 20);
poder(C, "kag_sobe", "Subir de Rank", "Mais fios, mais longe, mais força", "k_quimera", (p) => { const k = agora(p); if (!k) { const u = ultimo(p); return kagune(p, u.t, 1); } if (k.n < 7) kagune(p, String(cfg(p, "kagune_t", k.t)), k.n + 1); }, 20);
poder(C, "kag_desce", "Baixar de Rank", "Um nível a menos", "k_bikaku", (p) => { const k = agora(p); if (k) kagune(p, String(cfg(p, "kagune_t", k.t)), k.n - 1); }, 20);
const TEC = {
  rinkaku(p, k) { const d = p.dimension; repetir(p, 6 + k.n * 3, 2, (i) => { const l = inimigos(p, p.location, ALCANCE[k.n]).filter((e) => i > 6 || enxerga(p, e)), a = naMira(p, ALCANCE[k.n]), x = a && i % 2 ? a : l[i % (l.length || 1)]; if (x) golpear(p, x, i, i % 4 === 3); else { const f = p.getViewDirection(), v = soma(p.getHeadLocation(), { x: f.x + Math.sin(i * 2.1) * 0.5, y: f.y + Math.cos(i * 1.7) * 0.25, z: f.z + Math.cos(i * 2.1) * 0.5 }, 6 + k.n); estica(p, () => v, i, "r", () => estala(d, v, "carmesim"), 9); } if (i % 3 === 0) som(d, "mob.enderdragon.flap", p.location, 1.4, 0.6); }); },
  ukaku(p, k) { const d = p.dimension, l = inimigos(p, p.location, ALCANCE[k.n]).filter((e) => enxerga(p, e)); empurrar(p, frente(p), -0.4, 0.75); ef(p, "slow_falling", 2.5, 0); repetir(p, 10 + k.n * 5, 1, (i) => { const f = frente(p), g = i % 2 ? 1 : -1, v = p.getViewDirection(), ab = (Math.random() - 0.5) * 0.7, o = { x: p.location.x - f.z * g * 1.3, y: p.location.y + 1.8 + Math.random(), z: p.location.z + f.x * g * 1.3 }; atirar(p, { de: o, dir: norm({ x: v.x - f.z * ab, y: v.y + (Math.random() - 0.4) * 0.3, z: v.z + f.x * ab }), alvo: l[i % (l.length || 1)], modelo: "kagune_lasca", escala: 0.8 + k.n * 0.12, vel: 1.9, curva: 0.3, vida: 46, dano: dano(k) * 0.9, raio: 1.5, trilha: "fagulha_carmesim", fim: (z) => estala(d, z, "carmesim") }); if (i % 3 === 0) som(d, "random.glass", o, 1.5, 0.6); }); },
  koukaku(p, k) { const d = p.dimension, v = pontoMira(p, ALCANCE[k.n]); som(d, "mob.irongolem.walk", p.location, 0.5, 1.4); for (let i = 0; i < 3; i++) estica(p, () => acima(v, 0.6), i * 2, "k", i ? undefined : () => { if (!p.isValid) return; som(d, "random.explode", v, 0.7, 1.6); fx(d, "clarao_noite", acima(v, 1)); tremer(p, 0.7, 0.5); for (let j = 0; j < 3; j++) depois(j * 3, () => muralha(d, v, 2 + j * 2, { qtd: 60, tempo: 0.7, giro: 90, alto: 5 - j, cor: "_noite" })); for (const e of area(p, v, 3.5 + k.n * 0.7, dano(k) * 1.8, { joga: 1.6, cima: 0.7, quieto: true })) ef(e, "slowness", 4, 3); }, 18); },
  bikaku(p, k) { const d = p.dimension, r = 5 + k.n * 1.4, n = Math.min(4, 1 + Math.floor(k.n / 2)), es = Array.from({ length: n }, (_, i) => visual(d, "kagune_golpe_b", costas(p), 24, { modo: i + 1, tam: r, dir: frente(p) })); acao(p, "danca"); repetir(p, 22, 1, (i) => { es.forEach((e, j) => { const a = i * 0.62 + (j / n) * 6.283; apontar(e, costas(p), { x: Math.cos(a), y: 0.04, z: Math.sin(a) }, r); }); if (i % 3 === 0) { muralha(d, p.location, r * 0.8, { qtd: 34, tempo: 0.4, giro: 700, alto: 1.4, cor: "_mare" }); som(d, "item.trident.riptide_1", p.location, 1.2, 0.7); } if (i % 6 === 5) area(p, p.location, r + 1, dano(k) * 0.8, { joga: i > 18 ? 2.2 : 0.2, cima: i > 18 ? 0.7 : 0.1, quieto: true }); }); },
  quimera(p, k) { TEC.ukaku(p, { ...k, n: Math.max(1, k.n - 2) }); depois(14, () => p.isValid && agora(p) && TEC.rinkaku(p, k)); depois(36, () => p.isValid && agora(p) && TEC.koukaku(p, k)); },
};
poder(C, "kag_tecnica", "Técnica da Kagune", "Rinkaku perfura, Ukaku faz chover cristal, Koukaku esmaga, Bikaku varre", "k_golpe", com(1, (p, k) => TEC[k.t](p, k)), 60);
poder(C, "kag_agarra", "Agarrar e Arremessar", "Os fios prendem quem você olha, apertam e jogam longe", "k_golpe", com(1, (p, k) => { const x = naMira(p, ALCANCE[k.n]); if (!x) return aviso(p, "§7Mire em alguém"); erguer(p, x); }), 34);
poder(C, "kag_salto", "Salto das Kagunes", "Elas cravam onde você olha e puxam você até lá", "k_salto", com(1, (p, k) => { const o = p.getHeadLocation(), v = p.getViewDirection(), R = ALCANCE[k.n] + 6, h = tentar(() => p.getBlockFromViewDirection({ maxDistance: R, includePassableBlocks: false }), "mira do salto"), z = h ? h.block.center() : soma(o, v, R * 0.6), u = TIPOS[k.t][4] === "u" ? "r" : TIPOS[k.t][4]; for (const i of [0, 3]) estica(p, () => z, i, u, i ? undefined : () => { if (!p.isValid) return; const w = sub(z, p.location), m = Math.hypot(w.x, w.z) || 1; empurrar(p, { x: w.x / m, z: w.z / m }, Math.min(6, 0.8 + m * 0.2), Math.min(1.7, Math.max(0.35, 0.42 + w.y * 0.075))); som(p.dimension, "mob.enderdragon.flap", p.location, 1.2, 1); fx(p.dimension, "sopro_" + TIPOS[k.t][2], p.location); }, 12); som(p.dimension, "item.trident.throw", o, 1, 1); }), 14);
/** espinhos que nascem do chão em volta do ponto */
function raizes(p, v, k, escala) { const d = p.dimension, c = { ...v, y: achaChao(d, v, 6, 10) ?? v.y }, r = 2.4 * escala; visual(d, "kagune_raizes", c, 46, { escala, giro: Math.random() * 360 }); som(d, "dig.gravel", c, 0.5, 1.6); som(d, "mob.evocation_fangs.attack", c, 0.6, 1.4); subida(d, c, r, { qtd: 30, tempo: 0.7, alto: 3 * escala, giro: 60, cor: "_carmesim" }); tremer(p, 0.25, 0.25); for (const e of inimigos(p, c, r + 0.6)) { ferir(p, e, dano(k) * 1.4, { quieto: true }); if (e.isValid) { empurrar(e, { x: 0, z: 0 }, 0, 0.85); ef(e, "slowness", 3, 4); } } }
poder(C, "kag_empala", "Empalar", "Um fio para cada inimigo: atravessa, ergue no ar e bate todos no chão", "k_golpe", com(2, (p, k) => { const d = p.dimension, l = inimigos(p, p.location, ALCANCE[k.n]).filter((e) => enxerga(p, e)).slice(0, 2 + k.n), cor = TIPOS[k.t][2]; if (!l.length) return aviso(p, "§7Ninguém ao alcance"); acao(p, "rugido"); som(d, "mob.warden.heartbeat", p.location, 0.6, 2);
  l.forEach((x, i) => depois(Math.floor(i / 3) * 2, () => { if (!p.isValid || !x.isValid) return; const y0 = x.location.y; estica(p, () => (x.isValid ? peito(x) : undefined), i, TIPOS[k.t][4] === "u" ? "r" : TIPOS[k.t][4], (v) => { estala(d, v, cor); som(d, "item.trident.hit", v, 0.7, 1); ferir(p, x, dano(k), { quieto: true }); }, 34);
    repetir(p, 24, 1, (q) => { if (!x.isValid) return false; if (q < 4) return; ef(x, "slowness", 1, 9); puxar(x, { x: x.location.x, y: y0 + 5 + (i % 3), z: x.location.z }, 0.55, 0.4); if (q % 6 === 0) { ferir(p, x, dano(k) * 0.4, { quieto: true }); curar(p, 0.6); if (x.isValid) estala(d, peito(x), cor); } }, () => { if (!p.isValid || !x.isValid) return; empurrar(x, { x: 0, z: 0 }, 0, -2.6); depois(5, () => { if (!p.isValid || !x.isValid) return; const c = { ...x.location }; ferir(p, x, dano(k) * 1.8, { quieto: true }); fx(d, "clarao_" + cor, acima(c, 0.5)); muralha(d, c, 2.4, { qtd: 34, tempo: 0.6, giro: 90, alto: 2.6, cor: "_" + cor }); som(d, "random.explode", c, 1.1, 0.8); tremer(p, 0.4, 0.25); }); }); })); }), 70);
poder(C, "kag_louca", "Fome de Ghoul", "Por 14 segundos elas batem quase no dobro da velocidade, pegam mais longe e curam você", "k_quimera", com(1, (p, k) => { const s = est(p), d = p.dimension; s.kagLouca = system.currentTick + 280; acao(p, "kag_brota"); som(d, "mob.warden.roar", p.location, 1.3, 2); tremer(p, 0.5, 0.6); esfera(d, costas(p), 0.3, 6, { qtd: 90, tempo: 0.8, giro: 160, cor: "_" + TIPOS[k.t][2] }); repetir(p, 28, 10, () => { if (!est(p).kagune) return false; curar(p, 0.6 + k.n * 0.25); ef(p, "strength", 1.5, 1); fx(p.dimension, "fagulha_carmesim", costas(p)); }); aviso(p, "§4Fome de Ghoul"); }), 420);
poder(C, "kag_raizes", "Floresta de Espinhos", "Espinhos de kagune furam o chão até onde você olha", "k_raizes", com(2, (p, k) => { const f = frente(p), o = { ...p.location }, n = 3 + k.n; acao(p, "selo"); for (let i = 0; i < n; i++) depois(4 + i * 3, () => p.isValid && raizes(p, soma(o, f, 3.5 + i * 3), k, 0.8 + i * 0.12)); }), 70);
poder(C, "kag_fim", "Mar de Espinhos", "Do Rank SS para cima: o chão inteiro em volta se abre em kagunes", "k_raizes", com(5, (p, k) => { const o = { ...p.location }, g = k.n === 7, d = p.dimension; acao(p, "rugido"); som(d, "mob.enderdragon.growl", o, 0.6, 3); tremer(p, 1, 1.4); for (let a = 0; a < (g ? 5 : 3); a++) for (let i = 0; i < 4 + a * 2; i++) depois(6 + a * 7 + (i % 3), () => p.isValid && raizes(p, roda(o, 5 + a * (g ? 5.5 : 4.5), (i / (4 + a * 2)) * 6.283 + a * 0.5), k, g ? 1.9 : 1.4)); repetir(p, g ? 24 : 14, 3, (i) => { const l = inimigos(p, p.location, ALCANCE[k.n]); if (l.length) golpear(p, l[i % l.length], i, i % 3 === 0); }); }), 160);
poder(C, "kag_dragao", "O Dragão", "O último nível: uma centopeia colossal de kagunes com você dentro", "k_dragao", (p) => { const k = agora(p); if (k?.n === 7) return recolher(p); kagune(p, k?.t ?? ultimo(p).t, 7); }, 40);
poder(C, "kag_centopeia", "Centopeia Kakuja", "Monstro de 34 patas que caça com você e deixa montar", "k_centopeia", (p) => invocar(p, "kagune_centopeia"), 20);
poder(C, "kag_coruja", "Coruja de Um Olho", "Kakuja completa, com lâmina no braço e asas de cristal", "k_coruja", (p) => invocar(p, "kagune_coruja"), 20);
export { PODERES };
