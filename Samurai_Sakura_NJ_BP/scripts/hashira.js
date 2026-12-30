// O corpo de um hashira: sobe parede correndo, dá mortal para o lado que quiser, desliza, rasteja e entra no Modo Instinto.
import { world, system, InputButton, ButtonState } from "@minecraft/server";
import { est, tentar, cada, jogadores, desperto, cfg, setCfg, som, fx, soma, sub, norm, acima, frente, bloco, vazio, corpoLuz, esfera, aviso, defesa, dist, ehAlvo, ef } from "./nucleo.js";
import { acao, laco, pararLaco, desviar } from "./passos.js";
import { voando, controle, apertando } from "./voo.js";
import { poder } from "./registro.js";
const solto = (p, s) => desperto(p) && !s.forma && !s.fora && !s.gigante && !s.pose && !voando(p) && !p.getComponent("minecraft:riding") && !p.isGliding && !p.isInWater && !["Spectator"].includes(String(p.getGameMode()));
/** parede de verdade: bloco que segura o corpo (escada, porta aberta e planta não contam) */
const solido = (d, v) => { const b = bloco(d, v); return !!b && !vazio(b) && !b.isLiquid && !/ladder|vine|door|gate|sign|banner|button|torch|carpet|pressure|rail|lever/.test(b.typeId); };
/** o lado da parede que ele está empurrando com o controle, se houver uma encostada */
function parede(p, c) {
  const d = p.dimension, l = p.location, lados = []; if (Math.abs(c.x) > 0.35) lados.push({ x: Math.sign(c.x), y: 0, z: 0 }); if (Math.abs(c.z) > 0.35) lados.push({ x: 0, y: 0, z: Math.sign(c.z) }); lados.sort((a, b) => Math.abs(b.x * c.x + b.z * c.z) - Math.abs(a.x * c.x + a.z * c.z));
  for (const v of lados) { const q = soma(l, v, 0.52); if (solido(d, acima(q, 0.2))) return { v, pe: true, alto: solido(d, acima(q, 1.3)) }; if (solido(d, acima(q, 1.3))) return { v, pe: false, alto: true }; }
}
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (!solto(p, s) || cfg(p, "escalar", true) === false || p.isSneaking || p.isClimbing) { s.escala = undefined; continue; }
  const c = controle(p), w = Math.hypot(c.x, c.z) > 0.3 ? parede(p, c) : undefined, t = system.currentTick;
  // começa quando ele pula contra uma parede de 2 ou mais; depois segue enquanto houver parede
  if (!s.escala) { if (!w?.alto || !w.pe || p.isOnGround || t < (s.chutou ?? 0)) continue; s.escala = { desde: t }; if (t >= (s.acaoAte ?? 0) - 12) s.acaoAte = 0; }
  if (!w) { s.escala = undefined; continue; } const teto = solido(p.dimension, acima(p.location, 2.1)); s.escala.v = w.v;
  if (!w.alto) { s.escala = undefined; s.chutou = t + 6; acao(p, "escala_fim"); p.applyKnockback({ x: w.v.x * 0.55, z: w.v.z * 0.55 }, 0.46); fx(p.dimension, "sopro_rosa", acima(p.location, 0.6)); som(p.dimension, "jump.cherry_leaves", p.location, 1.3, 0.8); continue; }
  p.applyKnockback({ x: w.v.x * 0.12, z: w.v.z * 0.12 }, teto ? 0 : p.isSprinting ? 0.62 : 0.46); laco(p, "escalar"); if (t % 6 < 2) { fx(p.dimension, "fagulha_rosa", soma(acima(p.location, 0.2), w.v, 0.4)); som(p.dimension, "step.cherry_wood", p.location, 1.4, 0.5); }
} }, "escalar");
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => tentar(() => {
  if (newButtonState !== ButtonState.Pressed || !desperto(p)) return; const s = est(p), t = system.currentTick;
  // pular de novo na parede: chuta e sai de costas num mortal
  if (button === InputButton.Jump && s.escala && t - s.escala.desde > 5) { const v = s.escala.v; s.escala = undefined; s.chutou = t + 14; s.duplo = false; s.puloEm = t; p.applyKnockback({ x: -v.x * 1.7, z: -v.z * 1.7 }, 0.82); acao(p, "mortal_tras"); fx(p.dimension, "sopro_rosa", p.location); som(p.dimension, "item.trident.riptide_1", p.location, 1.7, 0.5); return; }
  // correr e agachar: rasteira, e dela já sai rastejando
  if (button === InputButton.Sneak && solto(p, s) && p.isOnGround && p.isSprinting && cfg(p, "rastejar", true) !== false && t > (s.rasteira ?? 0)) { const f = frente(p); s.rasteira = t + 24; s.rasteja = { desde: t }; p.applyKnockback({ x: f.x * 2.1, z: f.z * 2.1 }, 0.05); acao(p, "rasteira"); som(p.dimension, "item.trident.riptide_1", p.location, 1.5, 0.4); fx(p.dimension, "corrida", acima(p.location, 0.1)); }
}, "corpo de hashira"));
/** o mortal do segundo pulo, para onde o controle aponta */
export function mortal(p) { const c = controle(p), f = frente(p), k = Math.hypot(c.x, c.z), a = c.x * f.x + c.z * f.z, b = c.x * -f.z + c.z * f.x, v = k > 0.2 ? { x: c.x / k, z: c.z / k } : { x: 0, z: 0 }; p.applyKnockback({ x: v.x * 1.35, z: v.z * 1.35 }, 0.8); acao(p, k <= 0.2 ? "pulo_duplo" : Math.abs(b) > Math.abs(a) ? (b > 0 ? "mortal_d" : "mortal_e") : a < 0 ? "mortal_tras" : "mortal_frente"); }

// ---------- rastejar: agachado e andando por um segundo ele deita; diante de um vão de 1 bloco, escorrega para dentro ----------
const baixo = (p) => p.getHeadLocation().y - p.location.y < 0.9;
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (!solto(p, s) || cfg(p, "rastejar", true) === false || !p.isSneaking || (!p.isOnGround && !s.rasteja) || apertando(p, InputButton.Jump)) { s.rasteja = undefined; s.agachou = 0; continue; }
  const c = controle(p), anda = Math.hypot(c.x, c.z) > 0.3, t = system.currentTick; s.agachou = anda ? (s.agachou ?? 0) + 2 : s.agachou ?? 0; if (!s.rasteja && s.agachou >= 20) s.rasteja = { desde: t }; if (!s.rasteja) continue;
  if (baixo(p)) { s.vaoN = 0; pararLaco(p); continue; }   // dentro do vão o jogo já deita o corpo sozinho
  if (t >= (s.acaoAte ?? 0)) laco(p, "rastejar"); if (!anda || t < (s.vao ?? 0)) continue; const v = Math.abs(c.x) > Math.abs(c.z) ? { x: Math.sign(c.x), y: 0, z: 0 } : { x: 0, y: 0, z: Math.sign(c.z) }, l = p.location, q = { x: Math.floor(l.x + v.x) + 0.5, y: Math.floor(l.y + 0.01), z: Math.floor(l.z + v.z) + 0.5 };
  const perto = Math.abs(v.x ? q.x - l.x : q.z - l.z) < 1.05; if (perto && vazio(bloco(p.dimension, q)) && solido(p.dimension, acima(q, 1.1)) && solido(p.dimension, acima(q, -0.5))) { s.vao = t + 12; if ((s.vaoN = (s.vaoN ?? 0) + 1) > 2) { s.vao = t + 60; s.vaoN = 0; continue; } tentar(() => p.teleport(q), "vão"); som(p.dimension, "step.cherry_leaves", q, 1, 0.6); }
} }, "rastejar");
export const rastejando = (p) => !!est(p).rasteja;

// ---------- Modo Instinto: um brilho branco colado no corpo, e nada mais encosta nele ----------
export const comReflexo = (p) => cfg(p, "reflexo", false) === true;
export function ligarReflexo(p, quer = !comReflexo(p)) {
  setCfg(p, "reflexo", quer); const d = p.dimension; if (!quer) { corpoLuz(p, { qtd: 40, tempo: 0.9, sobe: 1.6 }); som(d, "beacon.deactivate", p.location, 1.8, 0.7); return aviso(p, "§7O instinto adormeceu"); }
  acao(p, "respira"); som(d, "beacon.activate", p.location, 2, 1); for (let i = 0; i < 4; i++) system.runTimeout(() => { if (p.isValid) corpoLuz(p, { qtd: 40, tempo: 0.7, sobe: 0.8, tam: 0.11 }); }, i * 5); esfera(d, acima(p.location, 1), 2.4, 0.3, { qtd: 50, tempo: 0.7, giro: 200, cor: "_neve" }); fx(d, "clarao_neve", acima(p.location, 1.1)); aviso(p, "§f✧ Modo Instinto §7nada mais encosta em você");
}
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (!desperto(p) || !comReflexo(p) || s.forma || s.fora || s.gigante) continue; corpoLuz(p, { qtd: 13, tempo: 0.45, sobe: 0.55, tam: 0.075, segue: true }); } }, "brilho do instinto");
const NADA = new Set(["void", "override", "none", "selfDestruct", "starve"]);
defesa(6, (p, ev) => { const s = est(p); if (!comReflexo(p) || !desperto(p) || s.forma || s.fora || s.gigante || NADA.has(String(ev.damageSource.cause))) return; ev.cancel = true; const t = system.currentTick, q = ev.damageSource.damagingEntity ?? ev.damageSource.damagingProjectile; if (t < (s.desviaAte ?? 0) || !q?.isValid) return true; s.desviaAte = t + 7; const onde = { ...q.location }; system.run(() => tentar(() => { if (!p.isValid) return; corpoLuz(p, { qtd: 46, tempo: 0.55, sobe: 0, tam: 0.1 }); if (!s.pose) desviar(p, onde, q, true); if (q.isValid && ehAlvo(p, q) && q.typeId !== "minecraft:player") ef(q, "slowness", 0.8, 2); }, "instinto")); return true; });
poder("Proteção", "reflexo", "Modo Instinto", "Fica ligado: um brilho branco no corpo e você desvia de 100% dos golpes", "orbe", (p) => ligarReflexo(p), 10);
export { sub, norm, dist };
