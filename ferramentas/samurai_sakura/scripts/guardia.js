// Quem voa e luta por ele: a Espada Guardiã e o próprio chapéu.
import { system } from "@minecraft/server";
import { N, est, tentar, desperto, cfg, setCfg, jogadores, cada, depois, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, remover, sumir, apontar, ameacas, inimigos, ferir, paraLonge, defesa, aviso, ehAlvo, naMira, giroDe, area, repetir } from "./nucleo.js";
import { acao } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";
import { risco } from "./espada.js";
/** quem: "espada" | "chapeu". cada um tem sua órbita, seu jeito de atacar e seu modo de defender */
const TIPOS = { espada: { modelo: "espada_guardia", dano: 15, alcance: 18, ritmo: 12, som: "item.trident.throw" }, chapeu: { modelo: "chapeu_guarda", dano: 12, alcance: 16, ritmo: 10, som: "item.trident.return" } };
const chave = (q) => "guardiao_" + q;
export const ligado = (p, q) => cfg(p, chave(q), false) === true;
export function chamar(p, q) { setCfg(p, chave(q), true); fx(p.dimension, "junta", acima(p.location, 2)); som(p.dimension, "item.trident.return", p.location, 1.4, 1); }
export function guardar(p, q) { setCfg(p, chave(q), undefined); const g = est(p).guard?.[q]; if (g) { fx(p.dimension, "estouro", g.v); remover(g.e); delete est(p).guard[q]; } }
function modo(g, m) { if (g.m !== m && g.e.isValid) { g.m = m; g.e.setProperty("njsakura:modo", m); } }
cada(1, () => { for (const p of jogadores()) { const s = est(p), t = system.currentTick; for (const q of ["espada", "chapeu"]) {
  const quer = desperto(p) && ligado(p, q) && !s.fora && !s.forma, T = TIPOS[q]; let g = (s.guard ??= {})[q]; if (!quer) { if (g) { remover(g.e); delete s.guard[q]; } continue; }
  if (!g?.e?.isValid || g.e.dimension.id !== p.dimension.id) { remover(g?.e); const v = acima(p.location, 2), e = visual(p.dimension, T.modelo, v, 0); if (!e) continue; g = s.guard[q] = { e, v, a: 0, m: 0, alvo: undefined, prox: t + 20, pos: { ...p.location } }; }
  g.a += q === "espada" ? 0.055 : -0.07; const casa = { x: p.location.x + Math.cos(g.a) * 1.7, y: p.location.y + (q === "espada" ? 1.5 : 2.2) + Math.sin(g.a * 2.3) * 0.25, z: p.location.z + Math.sin(g.a) * 1.7 };
  if ((g.escudo ?? 0) > t) { g.v = soma(g.v, sub(g.frente, g.v), 0.7); apontar(g.e, g.v, g.dir); modo(g, 2); continue; }
  if (g.alvo && (!g.alvo.isValid || dist(g.alvo.location, p.location) > T.alcance + 8 || g.passadas <= 0)) { g.alvo = undefined; g.prox = t + 8; }
  if (!g.alvo && t >= g.prox && t % 4 === 0) { const l = ameacas(p, p.location, T.alcance); const a = g.ordem?.isValid ? g.ordem : l[q === "espada" ? 0 : l.length - 1]; g.ordem = undefined; if (a) { g.alvo = a; g.passadas = 4; g.lado = undefined; som(p.dimension, T.som, g.v, 1.4, 0.6); } }
  if (g.alvo) {   // atravessa o bicho, passa do outro lado e volta
    modo(g, 1); const o = peito(g.alvo); g.lado ??= soma(o, norm(sub(o, g.v)), 2.6); const v = sub(g.lado, g.v), d = Math.hypot(v.x, v.y, v.z), passo = Math.min(d, 1.25), dir = norm(v); g.v = soma(g.v, dir, passo); apontar(g.e, g.v, dir); fx(p.dimension, "rastro", g.v); if (t % 3 === 0) fx(p.dimension, "petala", g.v);
    if (dist(g.v, o) < 1.7 && g.acertou !== g.passadas) { g.acertou = g.passadas; ferir(p, g.alvo, T.dano); if (g.alvo.isValid) { risco(p, o, dir, 1.1); if (q === "chapeu") for (const x of inimigos(p, o, 2.6)) if (x.id !== g.alvo?.id) ferir(p, x, T.dano * 0.6); } som(p.dimension, T.som, g.v, 1.7, 0.5); }
    if (d < 0.6) { g.passadas--; g.lado = undefined; } continue; }
  modo(g, 0); const k = dist(g.v, casa); g.v = k > 24 ? casa : soma(g.v, sub(casa, g.v), 0.22); const f = q === "espada" ? { x: 0, y: k > 2 ? 0 : 0, z: 1 } : { x: 0, y: 0, z: 1 }; apontar(g.e, g.v, k > 2 ? norm(sub(casa, g.v)) : f); if (t % 14 === 0) fx(p.dimension, "petala", g.v); if (t % 50 === 0) fx(p.dimension, "brilho", g.v); } } }, "guardiões");
/** entra na frente do golpe */
defesa(25, (p, ev) => { const s = est(p), o = ev.damageSource.damagingEntity ?? ev.damageSource.damagingProjectile; if (!o?.isValid || s.forma || s.fora || s.gigante) return; const l = ["espada", "chapeu"].filter((q) => s.guard?.[q]); if (!l.length || Math.random() > (l.length === 2 ? 0.8 : 0.6)) return; ev.cancel = true; const q = l[Math.floor(Math.random() * l.length)], v = { ...o.location }, e = ev.damageSource.damagingEntity;
  system.run(() => { const g = s.guard?.[q]; if (!g || !p.isValid) return; const w = norm({ ...sub(v, p.location), y: 0 }); g.dir = w; g.frente = soma(acima(p.location, 1.2), w, 1.2); g.escudo = system.currentTick + 12; fx(p.dimension, "luz", g.frente); fx(p.dimension, "brilho", g.frente); som(p.dimension, q === "espada" ? "random.anvil_land" : "place.cherry_wood", g.frente, 1.8, 0.4); if (e?.isValid && ehAlvo(p, e)) { paraLonge(e, p.location, 1.1, 0.3); g.ordem = e; g.prox = 0; } }); return true; });
const C = "Proteção";
poder(C, "guardia", "Espada Guardiã", "Uma espada linda flutua do seu lado, bloqueia e luta sozinha", "m_guardia", (p) => { if (ligado(p, "espada")) { guardar(p, "espada"); aviso(p, "§dA espada descansa"); } else { chamar(p, "espada"); acao(p, "conjurar"); aviso(p, "§dA Espada Guardiã desperta"); } }, 12);
poder(C, "guardia_ataque", "Guardiões: Atacar Alvo", "A espada e o chapéu vão em quem você olha", "m_guardia", (p) => { const a = naMira(p, 34); if (!a) return aviso(p, "§7Mire em alguém"); acao(p, "apontar"); if (!ligado(p, "espada") && !ligado(p, "chapeu")) chamar(p, "espada"); depois(3, () => { for (const g of Object.values(est(p).guard ?? {})) { g.alvo = undefined; g.ordem = a; g.prox = 0; } }); }, 10);
poder(C, "sete_espadas", "Sete Espadas", "Sete espadas guardiãs descem ao mesmo tempo", "m_guardia", (p) => { acao(p, "conjurar"); const a = naMira(p, 34) ?? ameacas(p, p.location, 24)[0], f = frente(p); for (let i = 0; i < 7; i++) { const k = i - 3; depois(i * 3, () => { if (p.isValid) { atirar(p, { de: { x: p.location.x - f.z * k * 0.9, y: p.location.y + 3.4 - Math.abs(k) * 0.3, z: p.location.z + f.x * k * 0.9 }, modelo: "espada_guardia", dir: a?.isValid ? sub(peito(a), acima(p.location, 3)) : p.getViewDirection(), alvo: a, vel: 1.7, curva: 0.4, dano: 20, fura: true, vida: 40, trilha: "rastro", raio: 1.8 }); som(p.dimension, "item.trident.throw", p.location, 1.2, 0.8); } }); } }, 60);
export { N, sumir, giroDe, area, repetir, tentar };
