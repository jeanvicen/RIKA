// Fúria de 1 a 10: caudas que agarram, batem e protegem. No 10, a raposa gigante.
import { system } from "@minecraft/server";
import { pet, N, est, tentar, desperto, cfg, jogadores, cada, depois, fx, som, soma, sub, norm, dist, acima, peito, frente, visual, remover, levar, apontar, inimigos, ameacas, ferir, area, paraLonge, puxar, curar, ef, defesa, FORCA, tremer, veste, vestir, item, guardarPeca, devolverPeca, aviso, repetir, naMira, roda } from "./nucleo.js";
import { acao } from "./passos.js";
import { atirar } from "./projeteis.js";
import { poder } from "./registro.js";
import { virarDeus, voltarDoDeus } from "./deuses.js";
import { guardaFixa } from "./protecao.js";
const NOMES = ["", "Instinto", "Duas Caudas", "Três Caudas", "Quatro Caudas", "Cinco Caudas", "Seis Caudas", "Sete Caudas", "Oito Caudas", "Nove Caudas", "A Raposa da Primavera"];
FORCA.push((p) => 1 + (est(p).furia ?? 0) * 0.14);
export function furia(p, n) {
  const s = est(p), d = p.dimension, antes = s.furia ?? 0; n = Math.max(0, Math.min(10, n)); if (n === antes || s.fora) return; if (n && s.forma) return aviso(p, "§dVolte ao normal primeiro"); if (n === 10 && (s.gigante || s.avatar)) return aviso(p, "§dDesfaça a outra transformação antes");
  s.furia = n; s.furiaAte = system.currentTick; if (antes === 10) voltarDoDeus(p, false);
  if (n === 0) { devolverPeca(p, "Head"); fx(d, "estouro", acima(p.location, 1.6)); som(d, "mob.fox.sniff", p.location, 1, 1); for (const k of ["speed", "jump_boost"]) p.removeEffect(k); return aviso(p, "§dVocê se acalmou"); }
  fx(d, "onda", p.location); fx(d, "furia", acima(p.location, 1)); fx(d, "explosao", acima(p.location, 1)); tremer(p, 0.12 * n, 0.4); som(d, "mob.fox.screech", p.location, 1.2 - n * 0.05, 1.2); if (n > 2) som(d, "mob.wolf.growl", p.location, 0.7, 1.4);
  if (n > antes) acao(p, "rugido"); if (n > 1) area(p, p.location, 4 + n * 0.5, n * 2, { joga: 0.8 + n * 0.14 });
  if (n < 10) { guardarPeca(p, "Head"); vestir(p, "Head", item("furia_" + n)); } else { devolverPeca(p, "Head"); s.furia = 0; virarDeus(p, "furia"); s.furia = 10; }
  aviso(p, `§cFúria ${n} §7• §f${NOMES[n]}`);
}
export const acalmar = (p) => furia(p, 0);
/** estica uma cauda até o alvo; devolve quando encosta */
export function esticar(p, alvo, i, ao) {
  const d = p.dimension, lado = i % 2 ? 1 : -1; let e; const base = () => { const f = frente(p); return { x: p.location.x - f.x * 0.35 - f.z * lado * 0.25, y: p.location.y + 0.95, z: p.location.z - f.z * 0.35 + f.x * lado * 0.25 }; };
  repetir(p, 14, 1, (k) => { if (!alvo.isValid) return false; const o = base(), v = sub(peito(alvo), o), c = Math.hypot(v.x, v.y, v.z), q = k < 5 ? k / 4 : k > 9 ? (14 - k) / 5 : 1; e ??= visual(d, "cauda_golpe", o, 0, { dir: v, tam: 0.5 }); apontar(e, o, v, Math.max(0.4, c * q)); if (k === 4) { som(d, "item.trident.throw", peito(alvo), 1.4, 0.6); fx(d, "estouro", peito(alvo)); ao(alvo); } }, () => remover(e));
}
cada(10, () => { for (const p of jogadores()) { const s = est(p), n = s.furia ?? 0; if (!n || n > 9) continue; if (veste(p, "Head")?.typeId !== N + "furia_" + n) { if (s.forma || s.gigante) continue; s.furia = 0; aviso(p, "§dA fúria passou"); continue; }
  ef(p, "speed", 1.5, Math.min(4, Math.floor(n / 2))); ef(p, "jump_boost", 1.5, Math.min(3, Math.floor(n / 3))); if (system.currentTick % 40 === 0) { curar(p, n * 0.25); fx(p.dimension, "furia", acima(p.location, 1)); }
  if (s.pose || cfg(p, "contra", true) === false || system.currentTick < (s.caudaEm ?? 0)) continue; const l = ameacas(p, p.location, 6 + n); if (!l.length) continue; s.caudaEm = system.currentTick + Math.max(10, 26 - n * 2);
  for (let i = 0; i < Math.min(n, 4); i++) { const x = l[i % l.length], agarra = n > 2 && i === 0 && Math.random() < 0.45; depois(i * 3, () => p.isValid && x.isValid && esticar(p, x, i, (e) => { ferir(p, e, 5 + n * 1.4); if (agarra) agarrar(p, e); else paraLonge(e, p.location, 1, 0.3); })); } } }, "caudas");
export function agarrar(p, e) { let a = 0; repetir(p, 16, 1, (i) => { if (!e.isValid) return false; ef(e, "slowness", 1, 9); a = i; puxar(e, soma(acima(p.location, 3.4), frente(p), 2), 0.7, 0.7); fx(p.dimension, "petala", peito(e)); }, () => { if (e.isValid && p.isValid && a) { paraLonge(e, p.location, 3, 0.55); ferir(p, e, 12); fx(p.dimension, "estouro", peito(e)); som(p.dimension, "random.explode", e.location, 1.6, 0.5); } }); }
// as caudas se enrolam nele e seguram o golpe
defesa(35, (p, ev) => { const s = est(p), n = s.furia ?? 0; if (!n || n > 9 || s.forma || !ev.damageSource.damagingEntity && !/xplosion|projectile/.test(String(ev.damageSource.cause))) return; if (Math.random() > 0.55 + n * 0.05) return; ev.cancel = true; const q = ev.damageSource.damagingEntity; system.run(() => enrolar(p, q)); return true; });
function enrolar(p, quem) { if (!p.isValid) return; const s = est(p), t = system.currentTick; if ((s.enrola ?? 0) < t) { s.enrola = t + 20; const e = visual(p.dimension, "caudas_guarda", p.location, 20, { giro: p.getRotation().y }); repetir(p, 19, 1, () => levar(e, p.location, p.getRotation().y)); som(p.dimension, "place.cherry_leaves", p.location, 0.7, 1); pet(p, "petalas", acima(p.location, 1)); } if (quem?.isValid && dist(quem.location, p.location) < 14 && (s.revida ?? 0) < t) { s.revida = t + 8; depois(4, () => quem.isValid && p.isValid && esticar(p, quem, t, (e) => { ferir(p, e, 8 + s.furia); paraLonge(e, p.location, 1.6, 0.45); })); } }
const C = "Fúria";
poder(C, "furia_sobe", "Subir a Fúria", "Mais um nível: mais uma cauda, mais força", "m_furia", (p) => furia(p, (est(p).furia ?? 0) + 1), 16);
poder(C, "furia_desce", "Baixar a Fúria", "Desce um nível", "m_furia", (p) => furia(p, (est(p).furia ?? 0) - 1), 8);
poder(C, "furia_calma", "Acalmar", "Volta ao normal na hora", "m_flor_gigante", acalmar, 8);
poder(C, "furia_raposa", "Raposa Gigante", "Direto para o nível 10", "m_raposa", (p) => furia(p, 10), 40);
const com = (min, f) => (p) => { if ((est(p).furia ?? 0) < min) furia(p, min); if (est(p).furia < 10) f(p); else tentar(() => f(p), "cauda"); };
poder(C, "cauda_pega", "Caudas: Agarrar", "Uma cauda estica até o alvo, ergue e arremessa", "m_raposa", com(1, (p) => { const a = naMira(p, 26); if (!a) return aviso(p, "§7Mire em alguém"); esticar(p, a, 0, (e) => { ferir(p, e, 8); agarrar(p, e); }); }), 22);
poder(C, "cauda_rajada", "Caudas: Rajada", "Todas as caudas batem uma atrás da outra", "m_raposa", com(3, (p) => { const n = est(p).furia; repetir(p, n * 2, 3, (i) => { const l = inimigos(p, p.location, 14); if (l.length) esticar(p, l[i % l.length], i, (e) => { ferir(p, e, 9); paraLonge(e, p.location, 0.7, 0.25); }); }); }), 50);
poder(C, "cauda_giro", "Caudas: Furacão", "Gira com as caudas abertas e varre tudo", "m_raposa", com(2, (p) => { acao(p, "danca"); som(p.dimension, "mob.enderdragon.flap", p.location, 1, 1); const es = Array.from({ length: Math.min(9, est(p).furia) }, () => visual(p.dimension, "cauda_golpe", acima(p.location, 0.9), 26, { tam: 5 })); repetir(p, 24, 1, (i) => { es.forEach((e, k) => { const a = i * 0.5 + (k / es.length) * 6.283; apontar(e, acima(p.location, 0.9), { x: Math.cos(a), y: 0.05, z: Math.sin(a) }, 5); if (i % 2 === 0) fx(p.dimension, "petala", roda(p.location, 5, a, 1)); }); if (i < 12) for (const x of inimigos(p, p.location, 8)) puxar(x, p.location, 0.7, 2.6); if (i % 6 === 5) area(p, p.location, 6.5, 16, { joga: i > 18 ? 1.6 : 0 }); }); }), 40);
const pCaudas = guardaFixa("cauda_casulo", { nome: "Casulo das caudas", modelo: "caudas_guarda", escala: 1.05, giro: true, liga: (p) => som(p.dimension, "place.cherry_leaves", p.location, 0.6, 1.3), tique: (p, i) => { if (i % 12 === 0) { const x = ameacas(p, p.location, 9)[0]; if (x) esticar(p, x, i, (e) => { ferir(p, e, 10); paraLonge(e, p.location, 1.4, 0.35); }); } } });
poder(C, "cauda_casulo", "Caudas: Casulo", "Elas se enrolam em você e ficam, batendo em quem chega, até você mandar soltar", "m_casulo", com(1, (p) => pCaudas(p)), 16);
poder(C, "rugido", "Rugido da Fúria", "Um grito que empurra e atordoa", "m_furia", com(1, (p) => { acao(p, "rugido"); som(p.dimension, "mob.wolf.growl", p.location, 0.5, 2); som(p.dimension, "mob.fox.screech", p.location, 0.6, 2); fx(p.dimension, "onda", p.location); tremer(p, 0.5, 0.6); for (const e of area(p, p.location, 10, 8, { joga: 1.9, cima: 0.45 })) ef(e, "slowness", 4, 3); }), 40);
poder(C, "bomba", "Esfera da Raposa", "Junta pétalas na boca e dispara uma bomba", "m_meteoro", com(4, (p) => { const d = p.dimension; acao(p, "rugido"); som(d, "beacon.power", p.location, 1.8, 1.2); repetir(p, 14, 2, () => fx(d, "junta", soma(p.getHeadLocation(), p.getViewDirection(), est(p).furia === 10 ? 6 : 1.6)), () => { if (!p.isValid) return; atirar(p, { de: soma(p.getHeadLocation(), p.getViewDirection(), 2), dir: p.getViewDirection(), modelo: "meteoro", escala: est(p).furia === 10 ? 2.6 : 1.4, vel: 1.9, vida: 60, dano: 0, trilha: "estouro", raio: 2, fim: (v) => { fx(d, "explosao", v); fx(d, "onda", v); visual(d, "flor_gigante", v, 60, { escala: 4 }); som(d, "random.explode", v, 0.6, 2); tremer(p, 0.8, 0.6); area(p, v, 8, 44, { joga: 2.2, cima: 0.7 }); } }); }); }), 90);
export { desperto, norm, NOMES };
