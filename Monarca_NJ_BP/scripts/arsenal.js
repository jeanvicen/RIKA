// O Arsenal: o que o dono possui, guardado para sempre no próprio jogador.
// Guarda sempre o TOTAL. Quem está em campo só existe na memória, então sair do mundo nunca perde sombra.
import { system } from "@minecraft/server";
import { SOMBRAS, PATENTE } from "./dados.js";
import { N } from "./base.js";
export const PATENTES = ["Comum", "Elite", "Cavaleiro", "General", "Marechal"], COR = ["§7", "§b", "§d", "§5", "§6"];
export const GENERAIS = ["vesper", "quelix", "bastiao", "ominar", "vharun"];
const PEDACO = 8000, mem = new Map(), sujos = new Set();
const inicial = () => ({ v: 1, t: {}, m: [], e: {}, nv: 1, xp: 0, pts: 0, at: { for: 0, vit: 0, agi: 0, int: 0, lid: 0 }, cfg: { modo: 0, limite: 30, camera: true }, k: 0, pronto: false });
export function dados(p) {
  let d = mem.get(p.id); if (d) return d;
  d = inicial(); const n = p.getDynamicProperty(N + "n") ?? 0; let s = "";
  for (let i = 0; i < n; i++) s += p.getDynamicProperty(N + "a" + i) ?? "";
  if (s) { try { const g = JSON.parse(s); d = { ...d, ...g, at: { ...d.at, ...g.at }, cfg: { ...d.cfg, ...g.cfg } }; } catch (x) { console.warn("[Monarca] arsenal ilegível: " + x); p.setDynamicProperty(N + "copia", s.slice(0, 30000)); } }
  mem.set(p.id, d); return d;
}
export function salva(p) {
  if (sujos.has(p.id)) return; sujos.add(p.id); const id = p.id;
  system.run(() => { sujos.delete(id); if (p.isValid) grava(p); });
}
export function grava(p) {
  const s = JSON.stringify(dados(p)), n = Math.ceil(s.length / PEDACO), velho = p.getDynamicProperty(N + "n") ?? 0;
  for (let i = 0; i < n; i++) p.setDynamicProperty(N + "a" + i, s.slice(i * PEDACO, (i + 1) * PEDACO));
  p.setDynamicProperty(N + "n", n); for (let i = n; i < velho; i++) p.setDynamicProperty(N + "a" + i, undefined);
}
export const esquece = (id) => mem.delete(id);
// a chave é o id do mob ou "soldado|Nome"
export const mobDe = (chave) => chave.split("|")[0], ficha = (chave) => SOMBRAS[mobDe(chave)];
export const nome = (chave) => chave.includes("|") ? chave.slice(chave.indexOf("|") + 1) : ficha(chave)?.[0] ?? chave;
export const vidaDe = (chave, r) => Math.round(ficha(chave)[3] * PATENTE[r][0]), danoDe = (chave, r) => Math.round(ficha(chave)[4] * PATENTE[r][1]);
export function guarda(p, chave, r = 0, n = 1) { const t = dados(p).t; (t[chave] ??= [0, 0, 0, 0, 0])[r] += n; salva(p); }
export function promove(p, chave, r) { const c = dados(p).t[chave]; if (!c || r > 3 || c[r] < 1) return false; c[r]--; c[r + 1]++; salva(p); return true; }
export function feridas(p) { const d = dados(p), t = Date.now(), q = d.m.filter((x) => x[2] > t && x[2] < t + 120000); if (q.length !== d.m.length) { d.m = q; salva(p); } return q; }
export const total = (p) => Object.values(dados(p).t).reduce((s, c) => s + c.reduce((a, b) => a + b, 0), 0);
export const INICIO = [["zombie", 0, 20], ["skeleton", 0, 20], ["wolf", 0, 10], ["spider", 0, 10], ["wither_skeleton", 0, 10], ["iron_golem", 1, 5], ["enderman", 1, 5], ["ravager", 1, 3], ["warden", 2, 2], ...GENERAIS.map((g) => [g, 3, 1])];
export const inicio = (p) => { const d = dados(p); if (d.pronto) return false; d.pronto = true; for (const [c, r, n] of INICIO) guarda(p, c, r, n); return true; };
