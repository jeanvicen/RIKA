// Base: relógio, vetores, estado do jogador e opções do mundo.
import { world, system } from "@minecraft/server";
import { FRUTAS, CORES, RGB } from "../dados/golpes.js";
export const NS = "frutasnj:";
export const avisa = (onde, e) => console.warn(`[frutasnj] ERRO ${onde}: ${e} ${e?.stack ?? ""}`);
/** roda e devolve; se der erro, mostra no log e devolve o reserva */
export function roda(onde, f, reserva) { try { return f(); } catch (e) { if (!sumiu(e)) avisa(onde, e); return reserva; } }
// entidade que morreu, saiu ou pedaço de mapa que descarregou no meio do golpe: é normal, não é defeito
const sumiu = (e) => /InvalidEntity|LocationInUnloadedChunk|LocationOutOfWorld|InvalidActor|is invalid|being used.*removed|unloaded chunk/i.test(`${e?.name} ${e}`);
/** igual ao roda, mas calado: para o que pode falhar por natureza */
export function tenta(f, reserva) { try { return f(); } catch { return reserva; } }
export const agora = () => system.currentTick;
export const r = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const ri = (a, b) => Math.floor(r(a, b + 1));
export const um = (l) => l[Math.floor(Math.random() * l.length)];
export const lim = (v, a, b) => Math.max(a, Math.min(b, v));

// vetores
export const soma = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const menos = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const vezes = (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k });
export const tam = (a) => Math.hypot(a.x, a.y, a.z);
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const distH = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const norma = (a) => { const t = tam(a); return t < 1e-6 ? { x: 0, y: 0, z: 1 } : vezes(a, 1 / t); };
export const plano = (a) => norma({ x: a.x, y: 0, z: a.z });
export const ponto = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
export const chaoV = (a) => ({ x: Math.floor(a.x), y: Math.floor(a.y), z: Math.floor(a.z) });
export const sobe = (a, y) => ({ x: a.x, y: a.y + y, z: a.z });
/** yaw e pitch de uma direção, na convenção do jogo */
export const giro = (d) => ({ y: Math.atan2(-d.x, d.z) * 180 / Math.PI, x: -Math.asin(lim(d.y, -1, 1)) * 180 / Math.PI });
export const deGiro = (yaw, pitch = 0) => { const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180; return { x: -Math.sin(a) * Math.cos(b), y: -Math.sin(b), z: Math.cos(a) * Math.cos(b) }; };
/** vira a direção no plano, em graus */
export const vira = (d, g) => { const a = g * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return { x: d.x * c - d.z * s, y: d.y, z: d.x * s + d.z * c }; };

// tarefas
const fila = [];
export function cada(n, nome, f) { fila.push({ n, nome, f, d: fila.length % n }); }
system.runInterval(() => { const t = agora(); for (const q of fila) if ((t + q.d) % q.n === 0) roda(q.nome, () => q.f(t)); }, 1);
export const depois = (t, f, nome = "depois") => system.runTimeout(() => roda(nome, f), Math.max(1, Math.round(t)));
/** f(i, tick) a cada `passo` ticks durante `total`; devolva false para parar; fim() roda sempre uma vez */
export function durante(total, passo, f, fim, nome = "durante") {
  let t = 0, i = 0; const id = system.runInterval(() => {
    t += passo; let segue = roda(nome, () => f(i++, t), false);
    if (segue === false || t >= total) { system.clearRun(id); if (fim) roda(nome, fim); }
  }, passo); return id;
}

// mundo
const padrao = { estrago: true, canonica: false, leve: false };
let op; export const opcoes = () => op ??= { ...padrao, ...JSON.parse(tenta(() => world.getDynamicProperty(NS + "opcoes")) ?? "{}") };
export function muda(k, v) { opcoes()[k] = v; world.setDynamicProperty(NS + "opcoes", JSON.stringify(op)); }
export const jogadores = () => world.getAllPlayers().filter((p) => p?.isValid);

// jogador
const mem = new Map();
const novo = () => ({ f: null, xp: 0, n: 1, sel: null, h: { a: 0, o: 0, r: 0 }, ha: false, ho: false, b: 0, k: 0, cf: { tremor: true, cena: true, hud: true } });
/** estado do jogador: d = o que fica salvo para sempre; o resto vive só enquanto ele está no mundo */
export function J(p) {
  let j = mem.get(p.id); if (j) return j;
  const s = tenta(() => p.getDynamicProperty(NS + "dados")), d = { ...novo(), ...(s ? tenta(() => JSON.parse(s), {}) : {}) }; if (d.f && !FRUTAS[d.f]) d.f = null;
  j = { id: p.id, d, cd: {}, gas: 100, forma: null, desp: null, def: null, voo: null, nulo: 0, algema: 0, agua: 0, seguro: 0, semQueda: 0, sujo: false }; mem.set(p.id, j); return j;
}
export const esquece = (id) => mem.delete(id);
export function salva(p) { const j = J(p); j.sujo = false; p.setDynamicProperty(NS + "dados", JSON.stringify(j.d)); }
export const suja = (p) => { J(p).sujo = true; };
cada(100, "salvar", () => { for (const p of jogadores()) if (J(p).sujo) salva(p); });
world.beforeEvents.playerLeave.subscribe(({ player }) => { tenta(() => { if (mem.has(player.id)) salva(player); }); const id = player.id; system.run(() => esquece(id)); });

export const fruta = (p) => FRUTAS[J(p).d.f];
export const golpeDe = (f, id) => FRUTAS[f]?.golpes.find((g) => g.id === id);
export const corDe = (c) => Math.max(0, CORES.indexOf(c));
export const rgbDe = (c) => { const v = RGB[c] ?? "#ffffff"; return { red: parseInt(v.slice(1, 3), 16) / 255, green: parseInt(v.slice(3, 5), 16) / 255, blue: parseInt(v.slice(5, 7), 16) / 255 }; };
export const livre = (p) => { const m = String(tenta(() => p.getGameMode(), "")); return m === "Creative" || m === "Spectator"; };
export const vivo = (e) => !!e?.isValid && (tenta(() => e.getComponent("minecraft:health")?.currentValue, 0) ?? 0) > 0;
export const ef = (e, id, ticks, nv = 0, ver = false) => tenta(() => e.addEffect(id, Math.max(1, Math.round(ticks)), { amplifier: nv, showParticles: ver }));
export const aviso = (p, t) => { const j = J(p); j.avisoAte = agora() + 30; tenta(() => p.onScreenDisplay.setActionBar(t)); };
export const conta = (p, t) => tenta(() => p.sendMessage(`§6[Frutas do Diabo]§r ${t}`));
export const mao = (p) => tenta(() => p.getComponent("minecraft:equippable").getEquipment("Mainhand"));
/** põe no inventário; o que não couber cai no chão */
export function entrega(p, item) { const sobra = p.getComponent("minecraft:inventory").container.addItem(item); if (sobra) p.dimension.spawnItem(sobra, p.location); }
