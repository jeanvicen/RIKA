// O chapéu: dá os poderes, fica na cabeça, nas costas ou some; cresce e vira cama voadora; e luta como guardião.
import { world, system, InputButton } from "@minecraft/server";
import { pet, N, est, tentar, desperto, cfg, setCfg, jogadores, cada, depois, fx, som, soma, acima, veste, vestir, item, dar, aviso, inv, mao, visual, remover, frente, ef, bloco, vazio, largar as soltaKagune } from "./nucleo.js";
import { acao, pose } from "./passos.js";
import { chamar, guardar, ligado } from "./guardia.js";
import { poder } from "./registro.js";
import { apertando, controle, voar } from "./voo.js";
const EH = (it) => /^njsakura:chapeu(_costas)?$/.test(it?.typeId ?? "");
export const modoDoChapeu = (p) => String(cfg(p, "chapeu", "cabeca"));
/** cabeca | costas | sumido | cama | guardiao */
export function porChapeu(p, m) {
  const s = est(p), antes = modoDoChapeu(p); setCfg(p, "chapeu", m); if (antes === "guardiao" && m !== "guardiao") guardar(p, "chapeu");
  if ((s.kagune || s.cobras || (s.furia > 0 && s.furia < 10)) && m !== "cama") { if (s.pecas) delete s.pecas.Head; setCfg(p, "peca_Head", m === "cabeca" || m === "costas" ? JSON.stringify({ id: N + (m === "cabeca" ? "chapeu" : "chapeu_costas") }) : undefined); if (m === "guardiao") chamar(p, "chapeu"); return; }
  const it = veste(p, "Head"); if (EH(it)) vestir(p, "Head"); else if (it && (m === "cabeca" || m === "costas")) { vestir(p, "Head"); dar(p, it); }
  if (m === "cabeca" || m === "costas") { vestir(p, "Head", item(m === "cabeca" ? "chapeu" : "chapeu_costas")); acao(p, "ajeitar_chapeu"); } else if (m === "sumido") { fx(p.dimension, "estouro", acima(p.location, 2)); som(p.dimension, "break.cherry_leaves", p.location, 1.3, 1); }
  else if (m === "guardiao") { acao(p, "lancar_chapeu"); fx(p.dimension, "petalas", acima(p.location, 2)); chamar(p, "chapeu"); }
}
/** primeira vez: a cerimônia. depois disso os poderes ficam, com ou sem chapéu */
export function despertar(p) {
  setCfg(p, "desperto", true); setCfg(p, "chapeu", "cabeca"); const s = est(p), d = p.dimension; s.intocavel = system.currentTick + 80; acao(p, "selo"); visual(d, "selo", acima(p.location, 0.05), 90, { escala: 6 }); visual(d, "flor_gigante", p.location, 80, { escala: 2.6 }); som(d, "beacon.activate", p.location, 1.3, 1); for (let i = 0; i < 8; i++) depois(i * 8, () => { if (p.isValid) { fx(p.dimension, "redemoinho_grande", p.location); fx(p.dimension, "chuva_farta", acima(p.location, 6)); } });
  p.onScreenDisplay.setTitle("§dSamurai Sakura", { subtitle: "§fMil Pétalas", fadeInDuration: 12, stayDuration: 50, fadeOutDuration: 18 }); depois(40, () => { if (!p.isValid) return; darOrbe(p); p.sendMessage("§d✿ A Sakura despertou em você ✿§r\n§7Com o cristal preto na mão, §fagache 2 vezes§7 para abrir o painel.\n§7Usar o cristal repete o último poder. Os poderes ficam mesmo sem o chapéu."); });
}
export function darOrbe(p) { const c = inv(p); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === N + "orbe") { if (i < 9) p.selectedSlotIndex = i; return; } if (!mao(p)) c.setItem(p.selectedSlotIndex, item("orbe")); else { let v = -1; for (let i = 0; i < 9 && v < 0; i++) if (!c.getItem(i)) v = i; if (v >= 0) { c.setItem(v, item("orbe")); p.selectedSlotIndex = v; } else dar(p, item("orbe")); } som(p.dimension, "random.orb", p.location, 0.6, 1); fx(p.dimension, "brilho", acima(p.location, 1.2)); }
cada(10, () => { for (const p of jogadores()) if (!desperto(p) && EH(veste(p, "Head"))) despertar(p); }, "despertar");

// ---------- cama voadora ----------
export const POSES = [["Mão atrás da cabeça", "deitar"], ["De ladinho", "deitar_lado"], ["Esparramado", "deitar_esparramado"], ["Sentado, apoiado nas mãos", "deitar_sentado"], ["De bruços, balançando os pés", "deitar_bruco"]], FLUTUA = ["Calmo", "Rede balançando", "Girando devagar", "Barquinho no vento"];
export const naCama = (p) => !!est(p).cama;
export function deitarNoChapeu(p) {
  const s = est(p); if (s.cama) return levantar(p); if (s.fora || s.forma || s.gigante) return aviso(p, "§dVolte ao normal primeiro"); if (s.furia > 0) return aviso(p, "§dAcalme a fúria antes de descansar"); soltaKagune.kagune(p); voar(p, false); const antes = modoDoChapeu(p) === "cama" ? "cabeca" : modoDoChapeu(p); porChapeu(p, "cama"); setCfg(p, "chapeu_antes", antes);
  acao(p, "lancar_chapeu"); som(p.dimension, "item.trident.return", p.location, 1, 0.8); const v = acima(p.location, 0.7), e = tentar(() => p.dimension.spawnEntity(/** @type {any} */ (N + "chapeu_voador"), v), "chapéu voador"); if (!e) return porChapeu(p, antes); e.teleport(v, { rotation: { x: 0, y: p.getRotation().y } }); e.setDynamicProperty(N + "dono", p.id); e.setProperty(N + "modo", Number(cfg(p, "cama_modo", 0))); tentar(() => e.getComponent("minecraft:tameable")?.tame(p), "amansar chapéu");
  s.cama = { e, i: Math.max(0, POSES.findIndex((x) => x[1] === cfg(p, "cama_pose", "deitar"))), troca: system.currentTick + 400, em: { ...v }, parado: 0, nasce: system.currentTick }; fx(p.dimension, "redemoinho_grande", v); fx(p.dimension, "estouro", v);
  depois(17, () => { if (!p.isValid || !e.isValid) return; if (!tentar(() => e.getComponent("minecraft:rideable")?.addRider(p), "deitar")) { p.teleport(acima(e.location, 0.6)); depois(3, () => tentar(() => e.isValid && e.getComponent("minecraft:rideable")?.addRider(p), "deitar 2")); } pose(p, POSES[s.cama?.i ?? 0][1]); aviso(p, "§dRelaxa. §7Ande para voar, pule para subir; o painel muda a pose"); });
}
export function levantar(p) { const s = est(p), c = s.cama; if (!c) return; s.cama = undefined; pose(p, undefined); if (c.e?.isValid) { fx(c.e.dimension, "junta", acima(c.e.location, 0.5)); c.e.remove(); } ef(p, "slow_falling", 4); porChapeu(p, String(cfg(p, "chapeu_antes", "cabeca"))); }
export function mudarPose(p, i) { const s = est(p); if (!s.cama) { setCfg(p, "cama_pose", POSES[i][1]); return deitarNoChapeu(p); } s.cama.i = i; s.cama.troca = system.currentTick + 1200; setCfg(p, "cama_pose", POSES[i][1]); acao(p, "espreguica"); pose(p, POSES[i][1]); }
export function mudarBalanco(p, i) { setCfg(p, "cama_modo", i); const c = est(p).cama; if (c?.e?.isValid) c.e.setProperty(N + "modo", i); }
cada(1, () => { for (const p of jogadores()) { const s = est(p), c = s.cama; if (!c) continue; const t = system.currentTick; if (!c.e?.isValid) { s.cama.e = undefined; levantar(p); continue; } if (t - c.nasce < 26) continue;
  if (p.getComponent("minecraft:riding")?.entityRidingOn?.id !== c.e.id) { levantar(p); continue; } const l = c.e.location, m = controle(p), quer = Math.hypot(m.x, m.z) > 0.1 || apertando(p, InputButton.Jump);
  // se a montaria do jogo não andar sozinha, o chapéu é levado pelo script
  const andou = Math.hypot(l.x - c.em.x, l.y - c.em.y, l.z - c.em.z); if (quer && andou < 0.03) c.parado++; else if (andou > 0.03 && !c.leva) c.parado = 0; if (c.parado > 12) c.leva = true; if (c.leva) { c.vx = (c.vx ?? 0) * 0.86 + m.x * 0.075; c.vz = (c.vz ?? 0) * 0.86 + m.z * 0.075; c.vy = (c.vy ?? 0) * 0.8 + (apertando(p, InputButton.Jump) ? 0.07 : p.getRotation().x > 55 && quer ? -0.06 : 0); const v = c.e.getVelocity(); tentar(() => c.e.applyImpulse({ x: c.vx - v.x, y: c.vy - v.y, z: c.vz - v.z }), "levar chapéu"); }
  c.em = { ...l }; if (t % 10 === 0) pet(p, "petala", acima(l, 0.2)); if (t % 60 === 0) { pet(p, "petalas", acima(l, 1)); ef(p, "regeneration", 5); }
  if (t > c.troca && cfg(p, "cama_auto", true)) { c.troca = t + 500 + Math.random() * 400; if (Math.random() < 0.4) acao(p, "espreguica"); else { c.i = (c.i + 1 + Math.floor(Math.random() * 3)) % POSES.length; pose(p, POSES[c.i][1]); } } } }, "cama voadora");
cada(100, () => { const usados = new Set(jogadores().map((p) => est(p).cama?.e?.id)); for (const p of jogadores()) for (const e of p.dimension.getEntities({ type: N + "chapeu_voador", location: p.location, maxDistance: 64 })) if (!usados.has(e.id)) e.remove(); }, "chapéus soltos");
const C = "Aparência";
poder(C, "chapeu_cama", "Deitar no Chapéu", "Ele cresce, flutua, e você vai aonde quiser quase dormindo", "m_voador", deitarNoChapeu, 14);
poder("Proteção", "chapeu_guardiao", "Chapéu Guardião", "Ele sai da cabeça, voa, corta os bichos e segura os golpes. Use de novo e ele volta", "chapeu", (p) => { if (naCama(p)) levantar(p); if (ligado(p, "chapeu")) { porChapeu(p, "cabeca"); aviso(p, "§dO chapéu voltou"); } else { porChapeu(p, "guardiao"); aviso(p, "§dO chapéu cuida de você"); } }, 12);
export { world, frente, soma, bloco, vazio, remover };
