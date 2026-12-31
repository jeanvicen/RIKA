// As magias da Merlin. Cada uma: nome, desc, custo (mana), cd (s) e f(p) -> false ou texto cancela sem cobrar nada.
import { world } from "@minecraft/server";
import { tentar, cada, daqui, agora, est, ef, tiraEf, dist, soma, menos, norma, tam, angulos, peito, chao, cabe, ponto, fala, aviso, treme } from "../../nucleo/base.js";
import { part, som, peca, mexe, apaga, renova, gesto, CIRCULO, COR } from "../../nucleo/efeitos.js";
import { mira, hostil, miravel, emVolta, aliados, fere, empurra, enfraquece, prende, solta, preso, selado, atira, cancelaTiros, barreira, portao, vivo, depois, marcaRival } from "../../nucleo/combate.js";
import { canta } from "../../nucleo/canto.js";
import { cratera, destrocos } from "../../nucleo/estrago.js";
import { impacto, tremeTodos, BORDA } from "../../nucleo/golpes.js";
import { anulaDominios } from "../king/chastiefol.js";

let M; export const liga = (o) => { M = o; };
const CHEFES = new Set(["minecraft:ender_dragon", "minecraft:wither", "minecraft:warden", "minecraft:elder_guardian"]);
const jog = (e) => e.typeId === "minecraft:player";

// ---------- magias de duração. Com Infinity ligada, a mana paga para elas não acabarem ----------
const vivas = new Set(), SUSTENTO = 3;                  // mana por segundo de cada magia sustentada
export const sustentadas = (p) => [...vivas].filter((x) => x.p.id === p.id && x.infinita);
export function encerra(x) { if (!vivas.delete(x)) return; for (const e of x.pecas ?? []) apaga(e); tentar(() => x.acaba?.()); }
function dura(p, id, s, x) { const v = { p, id, dim: p.dimension, desde: agora(), fim: agora() + s * 20, infinita: true, passo: 1, ...x }; for (const o of [...vivas]) if (o.p.id === p.id && o.id === id) encerra(o); vivas.add(v); return v; }
cada(1, () => {
  for (const x of [...vivas]) {
    const t = agora() - x.desde;
    if (!vivo(x.p) || x.p.dimension.id !== x.dim.id) { encerra(x); continue; }
    if (agora() >= x.fim - 5 && x.infinita && M.infinity(x.p) && M.gasta(x.p, SUSTENTO)) { x.fim += 20; for (const e of x.pecas ?? []) renova(e, 1.6); }
    if (agora() >= x.fim) { encerra(x); continue; }
    if (t % x.passo === 0) try { x.tick?.(t); } catch (e) { console.warn(`[7 Pecados NJ] ${x.id}: ${e}`); encerra(x); }
  }
});

// ---------- cubos ----------
const L = 2.5, cubos = new Set();
const dentro = (c, l, f = 0) => Math.abs(l.x - c.c.x) < L + f && Math.abs(l.z - c.c.z) < L + f && l.y > c.c.y - 1 - f && l.y < c.c.y + 5 + f;
barreira((dim, a, b, dono) => { for (const c of cubos) if (c.dim.id === dim.id && c.p.id !== dono.id && dentro(c, a) !== dentro(c, b)) return true; return false; });
portao(({ vitima: v, agressor: a }) => { if (!a || !cubos.size) return false; for (const c of cubos) if (a.id !== c.p.id && a.dimension.id === c.dim.id && v.dimension.id === c.dim.id && dentro(c, v.location) !== dentro(c, a.location)) return true; return false; }, 4);
const FLECHAS = new Set(["arrow", "small_fireball", "fireball", "snowball", "thrown_trident", "wither_skull", "wither_skull_dangerous", "shulker_bullet", "llama_spit", "splash_potion", "lingering_potion", "wind_charge_projectile", "breeze_wind_charge_projectile", "dragon_fireball"].map((x) => "minecraft:" + x));

// ---------- contratos ----------
const contratos = new Map();                            // id do protegido -> { p, fim, ult: Map }
world.afterEvents.entityHurt.subscribe(({ hurtEntity: v, damageSource: { damagingEntity: a } }) => tentar(() => {
  const c = v && contratos.get(v.id); if (!c || !a || a.id === v.id || a.id === c.p.id || c.fim < agora() || (c.ult.get(a.id) ?? 0) > agora() || !vivo(a)) return;
  c.ult.set(a.id, agora() + 20); marcaRival(c.p, a); fere(c.p, a, 4); ef(a, "weakness", 100, 1); ef(a, "slowness", 100, 1);
  const l = peito(a); part(a.dimension, "suga", l, "sangue", 20, 1.4); part(a.dimension, "explode", l, "sangue", 16, 1); peca(a.dimension, "selo", a.location, { escala: 0.5, vida: 1.2, cor: CIRCULO.maldicao }); som(a.dimension, "mob.elderguardian.curse", l, 0.4, 1.6);
}));

const altura = (e) => tentar(() => e.getHeadLocation().y - e.location.y + 0.4, 1.8);
const ELEM = [["roxo", null], ["fogo", (e) => tentar(() => e.setOnFire(4, true))], ["gelo", (e) => ef(e, "slowness", 80, 2)], ["raio", (e) => ef(e, "weakness", 80, 0)], ["veneno", (e) => ef(e, "poison", 100, 1)]];
const estoura = (d, l, cor, n, r) => { part(d, "explode", l, cor, n, r); part(d, "clarao", l, cor, 1, r * 1.1); part(d, "onda", l, cor, 1, r * 1.3); };
/** o projétil abre túnel por onde passa */
const fura = (p, t, r, cor) => { if (!t) return; let n = 0; const d = t.dim, roda = () => { if (!tentar(() => t.e.isValid, false) || agora() >= t.morre) return; if (n++ % 2 === 0) { cratera(d, t.l, r, { achata: 1, borda: BORDA[cor] ?? BORDA.terra, chance: 0.35, poupa: p }); part(d, "caco", t.l, cor, 8, 1.6); part(d, "anel", t.l, cor, 1, r * 1.6); } if (n % 7 === 1) destrocos(d, t.l, 0.7 + r * 0.1); daqui(1, roda); }; daqui(1, roda); };
const noChao = (p, m) => chao(p.dimension, m.alvo ? m.alvo.location : m.ponto, 16) ?? (m.alvo ? { ...m.alvo.location } : m.ponto);

export const MAGIAS = {
  random_ball: { nome: "Random Ball", desc: "5 esferas de elementos sorteados", custo: 15, cd: 2, f(p) {
    const m = mira(p, 28), de = M.boca(p), d = p.dimension; som(d, "mob.shulker.shoot", de, 0.9, 1.3); peca(d, "selo", { ...de, y: de.y - 0.5 }, { escala: 0.3, vida: 1.2, cor: CIRCULO.roxo });
    for (let i = 0; i < 5; i++) { const [cor, faz] = ELEM[Math.floor(Math.random() * ELEM.length)], a = i / 5 * Math.PI * 2; atira(p, { cor, corIdx: COR[cor][0], escala: 0.42, de: { x: de.x + Math.cos(a) * 0.6, y: de.y + 0.3 + Math.sin(a) * 0.5, z: de.z + Math.sin(a) * 0.6 }, dir: norma({ x: m.dir.x + Math.cos(a) * 0.35, y: m.dir.y + Math.sin(a) * 0.35, z: m.dir.z + Math.sin(a) * 0.35 }), vel: 0.85, alvo: m.alvo, gira: 0.17, vida: 60, espera: 4 + i * 5, bate(e, l) { fere(p, e, 2.5); faz?.(e); estoura(d, l, cor, 14, 0.8); som(d, "random.glass", l, 0.4, 1.5); }, fim(l, bateu) { if (!bateu) return; estoura(d, l, cor, 18, 1); destrocos(d, l, 0.4); cratera(d, l, 1.3, { achata: 1, borda: BORDA[cor] ?? BORDA.terra, poupa: p }); som(d, "random.explode", l, 0.5, 1.5); } }); }
  } },
  shock_stinger: { nome: "Shock Stinger", desc: "3 agulhas que paralisam", custo: 18, cd: 4, f(p) {
    const m = mira(p, 28), de = M.boca(p), d = p.dimension; som(d, "item.trident.throw", de, 1, 1.7); som(d, "mob.breeze.shoot", de, 0.6, 1.6);
    for (let i = -1; i <= 1; i++) { const a = p.getRotation().y * Math.PI / 180; atira(p, { tipo: "agulha", cor: "raio", corIdx: COR.raio[0], escala: 0.9, de: { x: de.x - Math.cos(a) * i * 0.5, y: de.y + (i ? 0 : 0.35), z: de.z - Math.sin(a) * i * 0.5 }, dir: norma(menos(m.ponto, de)), vel: 1.5, alvo: m.alvo, gira: 0.3, vida: 34, espera: 3 + i * 3 + 3, bate(e, l) { fere(p, e, 3); prende(e, CHEFES.has(e.typeId) ? 8 : jog(e) ? 20 : 40); estoura(d, l, "raio", 18, 0.8); som(d, "random.anvil_land", l, 0.25, 2); } }); }
  } },
  exterminate_ray: { nome: "Exterminate Ray", desc: "Raio que desintegra por 2 s", custo: 45, cd: 14, gesto: "ergue", ferve: 70, f(p) {
    const d = p.dimension, longo = M.infinity(p) ? 80 : 40, de = M.boca(p); som(d, "mob.warden.sonic_charge", de, 1.2, 1.3); part(d, "suga", de, "roxo", 40, 2.4); peca(d, "selo", { ...de, y: de.y - 0.8 }, { escala: 0.7, vida: 1.1, cor: CIRCULO.roxo }); M.ferve(p, 24 + longo);
    depois(20, p, () => {
      const r = peca(d, "raio", M.boca(p), { escala: 1.7, vida: longo / 20, cor: 0, comp: 1 }); som(d, "mob.warden.sonic_boom", p.location, 1.2, 1.1); gesto(p, "conjura"); treme(p, 0.3, longo / 20);
      dura(p, "exterminate_ray", longo / 20, { infinita: false, pecas: [r], tick(t) {
        const olho = p.getHeadLocation(), v = p.getViewDirection(), b = tentar(() => d.getBlockFromRay(olho, v, { maxDistance: 32, includePassableBlocks: false, includeLiquidBlocks: false })), fim = b ? ponto(b) : soma(olho, v, 32), o = M.boca(p), q = menos(fim, o), c = Math.max(1, tam(q)), u = norma(q), a = angulos(q);
        mexe(r, o, a.yaw, a.pitch); tentar(() => r.setProperty("nj7p:comp", Math.min(64, c / 1.7))); part(d, "caco", fim, "roxo", 7, 1.6); if (b && t % 4 === 0) { cratera(d, fim, 2.3, { achata: 1, borda: BORDA.roxo, chance: 0.35, poupa: p }); part(d, "onda", fim, "roxo", 1, 2.6); } if (b && t % 12 === 0) { destrocos(d, fim, 0.9); peca(d, "rachadura", { ...fim, y: fim.y + 0.05 }, { escala: 1, vida: 3, cor: 0, yaw: Math.random() * 360 }); } if (t % 3 === 0) { part(d, "fumaca", fim, "roxo", 2, 0.4); part(d, "rastro", soma(o, u, Math.random() * c), "roxo", 3, 0.5); }
        if (t % 10 !== 0) return; som(d, "mob.guardian.attack_loop", fim, 0.6, 1.4); part(d, "anel", fim, "roxo", 1, 1.8);
        for (const e of d.getEntities({ location: soma(o, u, c / 2), maxDistance: c / 2 + 2 })) { if (!hostil(p, e) && !miravel(p, e)) continue; const w = menos(peito(e), o), s = Math.max(0, Math.min(c, w.x * u.x + w.y * u.y + w.z * u.z)); const r3 = soma(o, u, s), pe = e.location, y = Math.max(pe.y, Math.min(pe.y + altura(e), r3.y)); if (dist({ x: pe.x, y, z: pe.z }, r3) < 1.4) { fere(p, e, 5); part(d, "explode", peito(e), "roxo", 14, 1); } }
      } });
    });
  } },
  double_impact: { nome: "Double Impact", desc: "Fraqueza + vento e raio perseguem", custo: 25, cd: 12, f(p) {
    const m = mira(p, 24); if (!m.alvo) return "Mire em um inimigo"; const a = m.alvo, d = p.dimension; enfraquece(a, 200, 1.35); ef(a, "weakness", 200, 0); const s = peca(d, "selo", a.location, { escala: 0.55, vida: 8, cor: CIRCULO.azul }); som(d, "beacon.power", a.location, 1, 1.7); part(d, "suga", peito(a), "gelo", 26, 1.8);
    dura(p, "double_impact", 8, { pecas: [s], tick(t) { if (!vivo(a) || a.dimension.id !== d.id || dist(a.location, p.location) > 40) { this.fim = 0; return; } if (t % 2 === 0) mexe(s, { ...a.location, y: a.location.y + altura(a) * 0.2 }); if (t % 60 === 0) enfraquece(a, 200, 1.35); if (t % 22 !== 10) return; const raio = t % 44 === 10; atira(p, { tipo: "agulha", cor: raio ? "raio" : "gelo", corIdx: COR[raio ? "raio" : "gelo"][0], escala: 0.7, de: M.boca(p), dir: { x: Math.random() - 0.5, y: 0.8, z: Math.random() - 0.5 }, vel: 1.1, alvo: a, gira: 0.28, vida: 50, bate(e, l) { fere(p, e, 2); if (!raio) empurra(e, l.x - p.location.x, l.z - p.location.z, 0.5, 0.25); estoura(d, l, raio ? "raio" : "gelo", 12, 0.7); } }); som(d, "mob.breeze.shoot", p.location, 0.4, 1.5); } });
  } },
  perfect_cube: { nome: "Perfect Cube", desc: "Barreira 5x5: protege ou aprisiona", custo: 35, cd: 16, gesto: "ergue", f(p) {
    const m = mira(p, 20), d = p.dimension, preso_ = !!m.alvo, base = preso_ ? m.alvo.location : p.location, c = { p, dim: d, c: { x: base.x, y: chao(d, base, 3, 1)?.y ?? base.y, z: base.z } }, lados = new Map(); if (preso_ && CHEFES.has(m.alvo.typeId)) return "Isso é grande demais para o cubo";
    cubos.add(c); const e3 = peca(d, "cubo", c.c, { vida: 12, cor: 0, escala: 1 }); som(d, "beacon.activate", c.c, 1.2, 1.7); som(d, "random.glass", c.c, 0.8, 0.6); part(d, "anel", c.c, "roxo", 1, 4);
    dura(p, "perfect_cube", 12, { pecas: [e3], cubo: c, acaba() { cubos.delete(c); part(d, "caco", { ...c.c, y: c.c.y + 2.5 }, "roxo", 40, 1.6); som(d, "random.glass", c.c, 1, 0.8); }, tick(t) {
      for (const e of d.getEntities({ location: { ...c.c, y: c.c.y + 2 }, maxDistance: 7 })) {
        if (e.id === p.id) continue; const l = e.location, esta = dentro(c, l);
        if (FLECHAS.has(e.typeId)) { if (!lados.has(e.id)) lados.set(e.id, esta && t < 2); else if (lados.get(e.id) !== esta) { part(d, "explode", l, "roxo", 8, 0.7); e.remove(); } continue; }
        if (!e.getComponent("minecraft:health") || e.typeId.startsWith("njking:") || e.typeId.startsWith("nj7p:")) continue; if (!lados.has(e.id)) lados.set(e.id, esta); if (lados.get(e.id) === esta || (jog(e) && !hostil(p, e))) { if (jog(e) && !hostil(p, e)) lados.set(e.id, esta); continue; }
        const v = { x: l.x - c.c.x, z: l.z - c.c.z }, k = lados.get(e.id) ? L - 0.45 : L + 0.5, g = Math.max(Math.abs(v.x), Math.abs(v.z)) || 1; const q = lados.get(e.id) ? { x: c.c.x + Math.max(-k, Math.min(k, v.x)), y: Math.max(c.c.y, Math.min(c.c.y + 4, l.y)), z: c.c.z + Math.max(-k, Math.min(k, v.z)) } : { x: c.c.x + v.x / g * k, y: l.y, z: c.c.z + v.z / g * k }; e.teleport(q, { keepVelocity: false }); part(d, "onda", peito(e), "roxo", 1, 1);
      }
    } });
  } },
  absolute_cancel: { nome: "Absolute Cancel", desc: "Desfaz magias a 14 blocos", custo: 30, cd: 15, gesto: "ergue", f(p) {
    const d = p.dimension, l = p.location, R = 14; let n = cancelaTiros(d, l, R, p.id) + tentar(() => anulaDominios(d, l, R, p.id), 0);
    for (const x of [...vivas]) if (x.p.id !== p.id && x.dim.id === d.id && (dist(x.p.location, l) <= R || (x.cubo && dist(x.cubo.c, l) <= R + 3))) { encerra(x); n++; }
    for (const e of d.getEntities({ location: l, maxDistance: R })) { if (FLECHAS.has(e.typeId)) { part(d, "explode", e.location, "gelo", 6, 0.6); e.remove(); n++; continue; } if (jog(e) && preso(e) && !hostil(p, e)) { solta(e); n++; } if (hostil(p, e)) { const f = e.getEffects(); if (f.length) n++; tiraEf(e, "strength", "resistance", "regeneration", "speed", "absorption", "invisibility", "fire_resistance", "jump_boost"); contratos.delete(e.id); } }
    for (const a of [p, ...aliados(p, R)]) tiraEf(a, "slowness", "weakness", "mining_fatigue", "poison", "wither", "blindness", "darkness", "levitation", "hunger", "nausea");
    peca(d, "circulo", l, { escala: 3, vida: 1.6, cor: CIRCULO.azul }); part(d, "anel", { ...l, y: l.y + 0.3 }, "gelo", 1, R); part(d, "onda", peito(p), "gelo", 1, 6); part(d, "runa", l, "gelo", 30, 5); som(d, "beacon.deactivate", l, 1.4, 1.5); som(d, "random.glass", l, 1, 0.6); depois(1, p, () => aviso(p, `§bAbsolute Cancel §7— ${n} efeito${n === 1 ? "" : "s"} desfeito${n === 1 ? "" : "s"}`));
  } },
  teleportation: { nome: "Teleportation", desc: "Vai até 24 blocos na mira", custo: 8, cd: 0.5, gesto: null, ferve: 6, f(p) {
    const d = p.dimension, olho = p.getHeadLocation(), v = p.getViewDirection(), b = tentar(() => d.getBlockFromRay(olho, v, { maxDistance: 24, includePassableBlocks: false, includeLiquidBlocks: false })), t = b ? dist(olho, ponto(b)) : 24, c0 = peito(p), l0 = { ...p.location }; let vai;
    if (b?.face === "Up") { const q = ponto(b); q.y += 0.02; if (cabe(d, q)) vai = q; }
    for (let k = t - 0.6; !vai && k > 1.5; k -= 0.7) { const q = soma(olho, v, k); q.y -= 1.2; for (const y of [0, 1]) if (cabe(d, { ...q, y: q.y + y })) { vai = { ...q, y: q.y + y }; break; } }
    if (!vai || !p.tryTeleport(vai, { keepVelocity: false, checkForBlocks: true })) return "Sem espaço para aparecer ali";
    estoura(d, c0, "roxo", 22, 1); part(d, "runa", l0, "roxo", 10, 0.7); som(d, "mob.endermen.portal", c0, 0.7, 1.3); const c1 = peito(p); depois(1, p, () => { estoura(d, c1, "roxo", 26, 1.2); part(d, "anel", vai, "roxo", 1, 2); som(d, "mob.endermen.portal", c1, 0.8, 1.5); }); ef(p, "slow_falling", 24); est(p).semQueda = agora() + 40;
  } },
  purgatory_venom: { nome: "Purgatory Venom", desc: "Nuvem de veneno por 8 s", custo: 30, cd: 12, f(p) {
    const d = p.dimension, l = noChao(p, mira(p, 24)), c = peca(d, "circulo", { ...l, y: l.y + 0.06 }, { escala: 2.6, vida: 8, cor: CIRCULO.maldicao }); som(d, "mob.witch.throw", l, 1, 0.7); som(d, "random.fizz", l, 1, 0.5); part(d, "fumaca", l, "veneno", 30, 2.4);
    dura(p, "purgatory_venom", 8, { pecas: [c], passo: 5, tick(t) { part(d, "fumaca", { ...l, y: l.y + 0.7 }, "veneno", 7, 3.2); if (t % 10) return; part(d, "sobe", l, "veneno", 8, 3.6); for (const e of emVolta(p, l, 4.4, d)) { fere(p, e, 1); ef(e, "poison", 60, 2); ef(e, "slowness", 30, 1); } } });
  } },
  cursed_engagement: { nome: "Cursed Engagement", desc: "Quem ferir o protegido é punido", custo: 28, cd: 35, gesto: "ergue", f(p) {
    const m = mira(p, 16), hit = tentar(() => p.getEntitiesFromViewDirection({ maxDistance: 16 }), []).find((h) => jog(h.entity) && !hostil(p, h.entity))?.entity, a = hit ?? p, d = p.dimension; void m; contratos.set(a.id, { p, fim: agora() + 600, ult: new Map() });
    const s = peca(d, "selo", a.location, { escala: 0.42, vida: 30, cor: CIRCULO.maldicao }); dura(p, "cursed_engagement", 30, { infinita: false, pecas: [s], acaba() { contratos.delete(a.id); }, tick() { if (!vivo(a) || !contratos.has(a.id)) { this.fim = 0; return; } if (a.dimension.id === d.id) mexe(s, { ...a.location, y: a.location.y + 1.5 }); } });
    part(d, "suga", peito(a), "sangue", 30, 2); som(d, "mob.elderguardian.curse", a.location, 0.6, 1.2); if (a.id !== p.id) fala(a, "§5[Merlin] §fUm contrato te protege por 30s: quem te ferir paga caro.");
  } },
  chrono_coffin: { nome: "Chrono Coffin", desc: "8 s conjurando; sela no tempo", custo: 90, cd: 90, gesto: null, ferve: 170, f(p) {
    const m = mira(p, 20); if (!m.alvo) return "Mire em quem será selado"; if (m.alvo.typeId === "minecraft:ender_dragon") return "O dragão não cabe em caixão nenhum"; const a = m.alvo, d = p.dimension, c1 = peca(d, "circulo", p.location, { escala: 1.5, vida: 8.2, cor: CIRCULO.relogio }), c2 = peca(d, "circulo", a.location, { escala: 1.1, vida: 8.2, cor: CIRCULO.relogio });
    canta(p, { ticks: 160, nome: "Chrono Coffin", limite: 6, cancela() { apaga(c1); apaga(c2); }, passo(k, n) { if (vivo(a)) mexe(c2, a.location); if (n % 20 === 0) { som(d, "random.click", p.location, 1, 0.6 + k * 0.6); part(d, "runa", p.location, "ouro", 8, 1.6); part(d, "suga", M.boca(p), "ouro", 14, 1.6); } }, fim() {
      apaga(c1); apaga(c2); if (!vivo(a) || a.dimension.id !== d.id || dist(a.location, p.location) > 32) return aviso(p, "§7O alvo escapou do caixão"); const s = jog(a) ? 8 : CHEFES.has(a.typeId) ? 8 : M.infinity(p) ? 25 : 20, x = peca(d, "caixao", a.location, { escala: Math.max(0.7, altura(a) / 2.2), vida: s, cor: COR.gelo[0] });
      prende(a, s * 20, { selo: true, aoFim() { apaga(x); part(d, "caco", { ...a.location, y: a.location.y + 1 }, "gelo", 40, 1.4); som(d, "random.glass", a.location, 1.2, 0.7); } }); gesto(p, "ergue"); estoura(d, peito(a), "ouro", 40, 2); som(d, "random.anvil_land", a.location, 0.8, 0.5); som(d, "beacon.deactivate", a.location, 1.4, 0.6); treme(p, 0.3, 0.3); aviso(p, `§6Selado no tempo por ${s}s §7— não age e não se fere`);
    } });
  } },
  power_limit_break: { nome: "Power Limit Break", desc: "Fortalece aliados; te esgota", custo: 60, cd: 90, gesto: "ergue", f(p) {
    const d = p.dimension, l = aliados(p, 12), so = !l.length; for (const a of so ? [p] : l) { ef(a, "strength", 400, 2); ef(a, "resistance", 400, 1); ef(a, "speed", 400, 1); ef(a, "regeneration", 400, 0); part(d, "sobe", a.location, "ouro", 30, 0.9); part(d, "clarao", peito(a), "ouro", 1, 1.8); peca(d, "circulo", a.location, { escala: 0.8, vida: 2, cor: CIRCULO.relogio }); if (!so) fala(a, "§6[Merlin] §fPoder no limite por 20s!"); }
    som(d, "beacon.power", p.location, 1.4, 1); som(d, "random.totem", p.location, 0.6, 1.3); const paga = () => { M.zera(p); ef(p, "weakness", 400, 1); ef(p, "slowness", 400, 0); aviso(p, "§7O preço do Power Limit Break: 20s de fraqueza"); }; if (so) { depois(400, p, paga); depois(1, p, () => aviso(p, "§6Sem aliado por perto: o poder é teu por 20s. A conta vem depois.")); } else depois(2, p, paga);
  } },
  power_full_conversion: { nome: "Power Full Conversion", desc: "Reúne a força do grupo num golpe", custo: 70, cd: 40, gesto: null, ferve: 80, f(p) {
    const d = p.dimension, l = aliados(p, 14), c1 = peca(d, "circulo", p.location, { escala: 1.4, vida: 3.2, cor: CIRCULO.roxo }), dano = Math.min(38, 14 + 8 * l.length), bola = peca(d, "esfera", { ...p.location, y: p.location.y + 2.8 }, { escala: 2.2, vida: 3.2, cor: 0 }); som(d, "mob.warden.sonic_charge", p.location, 1.4, 0.8);
    canta(p, { ticks: 60, nome: "Power Full Conversion", limite: 12, cancela() { apaga(c1); apaga(bola); }, passo(k, n) { const q = { ...p.location, y: p.location.y + 3.8 }; if (n % 6 === 0) part(d, "suga", q, "roxo", 14, 2.6); for (const a of l) if (vivo(a)) { const v = menos(q, peito(a)); part(d, "rastro", soma(peito(a), v, (n % 12) / 12), "ouro", 2, 0.4); } }, fim() {
      apaga(c1); apaga(bola); gesto(p, "conjura"); const m = mira(p, 40), de = { ...p.location, y: p.location.y + 3 }; som(d, "mob.wither.shoot", de, 1.2, 0.7); treme(p, 0.3, 0.3);
      atira(p, { cor: "roxo", corIdx: 0, escala: 2.2, de, dir: norma(menos(m.ponto, de)), vel: 1.1, alvo: m.alvo, gira: 0.15, vida: 50, raio: 1.6, fim(q) { impacto(p, chao(d, q, 6, 2) ?? q, { raio: 10, dano: 0, cor: "roxo", cratera: 6.8, achata: 0.7, forca: 1.6, sobe: 0.8 }); estoura(d, q, "roxo", 80, 4); part(d, "anel", q, "ouro", 1, 7); part(d, "fumaca", q, "roxo", 20, 2.4); peca(d, "circulo", { ...q, y: q.y + 0.1 }, { escala: 2.4, vida: 1.4, cor: CIRCULO.roxo }); som(d, "random.explode", q, 1.6, 0.8); som(d, "item.trident.thunder", q, 1, 0.8); for (const e of emVolta(p, q, 6, d)) { const g = dist(peito(e), q); fere(p, e, dano * (1 - Math.min(1, g / 7) * 0.5)); empurra(e, e.location.x - q.x, e.location.z - q.z, 1.2, 0.55); } } });
    } });
  } },
  fire_storm: { nome: "Fire Storm", desc: "Chuva de fogo por 8 s", opcional: true, custo: 40, cd: 18, gesto: "ergue", f(p) {
    const d = p.dimension, l = noChao(p, mira(p, 28)), c = peca(d, "circulo", { ...l, y: l.y + 0.06 }, { escala: 3.2, vida: 8, cor: CIRCULO.relogio }); som(d, "mob.ghast.fireball", l, 1, 0.7);
    dura(p, "fire_storm", 8, { pecas: [c], passo: 6, tick() { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * 4.6, alvo = Math.random() < 0.4 ? emVolta(p, l, 5, d)[0]?.location : undefined, q = alvo ?? { x: l.x + Math.cos(a) * r, y: l.y, z: l.z + Math.sin(a) * r }; atira(p, { cor: "fogo", corIdx: COR.fogo[0], escala: 0.75, de: { x: q.x + 1.6, y: l.y + 9, z: q.z }, dir: { x: -0.17, y: -1, z: 0 }, vel: 0.9, vida: 20, raio: 0.6, fantasma: false, fim(h) { impacto(p, chao(d, h, 2, 1) ?? h, { raio: 3, dano: 0, cor: "fogo", cratera: 2.1, forca: 0.4, fogo: 4 }); estoura(d, h, "fogo", 16, 1.3); part(d, "fumaca", h, "fogo", 5, 0.7); som(d, "random.explode", h, 0.4, 1.6); for (const e of emVolta(p, h, 2, d)) { fere(p, e, 2.5); tentar(() => e.setOnFire(4, true)); } } }); } });
  } },
  dragon_wave: { nome: "Dragon Wave", desc: "Dragão de energia que atravessa", opcional: true, custo: 38, cd: 14, f(p) {
    const m = mira(p, 32), de = M.boca(p), d = p.dimension; som(d, "mob.enderdragon.growl", de, 0.5, 1.5); peca(d, "selo", { ...de, y: de.y - 0.8 }, { escala: 0.6, vida: 1.2, cor: CIRCULO.azul });
    fura(p, atira(p, { fantasma: true, tipo: "dragao", cor: "gelo", corIdx: COR.gelo[0], escala: 2.1, de, dir: norma(menos(m.ponto, de)), vel: 0.85, alvo: m.alvo, gira: 0.08, vida: 48, raio: 1.6, atravessa: true, bate(e, l) { fere(p, e, 6); empurra(e, e.location.x - p.location.x, e.location.z - p.location.z, 0.9, 0.4); estoura(d, l, "gelo", 24, 1.4); som(d, "random.splash", l, 0.8, 0.8); }, fim(l) { impacto(p, chao(d, l, 6, 2) ?? l, { raio: 6, dano: 5, cor: "gelo", cratera: 3.8 }); estoura(d, l, "gelo", 40, 2.2); som(d, "random.explode", l, 0.9, 1.2); } }), 2.4, "gelo");
  } },
  endless_whirl: { nome: "Endless Whirl", desc: "Tornado que puxa por 8 s", opcional: true, custo: 36, cd: 16, gesto: "ergue", f(p) {
    const d = p.dimension, l = noChao(p, mira(p, 24)), v = p.getViewDirection(), t3 = peca(d, "tornado", l, { escala: 1.9, vida: 8, cor: COR.gelo[0] }); som(d, "mob.breeze.shoot", l, 1.2, 0.5);
    dura(p, "endless_whirl", 8, { pecas: [t3], tick(t) { if (t % 4 === 0) { const a = emVolta(p, l, 9, d)[0], q = a ? norma(menos(a.location, l)) : { x: v.x, z: v.z }, n = { x: l.x + q.x * 0.22, y: l.y, z: l.z + q.z * 0.22 }, g = chao(d, n, 5, 1.6); if (g && cabe(d, { ...g, y: g.y + 0.05 }) && dist(g, p.location) < 34) Object.assign(l, g); } mexe(t3, l); if (t % 16 === 8) { cratera(d, l, 2.6, { achata: 0.45, borda: BORDA.terra, poupa: p }); destrocos(d, l, 1); tremeTodos(d, l, 0.12, 0.3, 16); } if (t % 5 === 0) { part(d, "sobe", l, "gelo", 5, 1.6); part(d, "fumaca", { ...l, y: l.y + 1 }, "gelo", 2, 1); } if (t % 8) return; if (t % 40 === 0) som(d, "mob.enderdragon.flap", l, 0.5, 0.6); for (const e of emVolta(p, l, 5.5, d)) { const w = menos(l, e.location); empurra(e, w.x - w.z * 0.6, w.z + w.x * 0.6, 0.45, 0.22); if (t % 16 === 0 && Math.hypot(w.x, w.z) < 3) fere(p, e, 1.5); } } });
  } },
  icicle_castle: { nome: "Icicle Castle", desc: "Ergue gelo e congela em área", opcional: true, custo: 32, cd: 13, gesto: "ergue", f(p) {
    const d = p.dimension, l = noChao(p, mira(p, 24)); peca(d, "circulo", { ...l, y: l.y + 0.06 }, { escala: 1.9, vida: 1.4, cor: CIRCULO.azul }); som(d, "beacon.power", l, 0.8, 1.9);
    depois(9, p, () => { impacto(p, l, { raio: 5.5, dano: 0, cor: "gelo", cratera: 2.6, achata: 0.5, forca: 0, sobe: 0, som: "random.glass" }); peca(d, "gelo", l, { escala: 1.9, vida: 3.4, cor: COR.gelo[0] }); estoura(d, { ...l, y: l.y + 1 }, "gelo", 40, 2.4); part(d, "caco", { ...l, y: l.y + 1 }, "gelo", 30, 1.6); som(d, "random.glass", l, 1.4, 0.6); som(d, "dig.snow", l, 1.4, 0.7); for (const e of emVolta(p, l, 4.4, d)) { fere(p, e, 4); prende(e, CHEFES.has(e.typeId) ? 10 : jog(e) ? 25 : 50); } });
  } },
};
// quem está selado também não explode
tentar(() => world.beforeEvents.explosion.subscribe((ev) => { if (ev.source && tentar(() => preso(ev.source) || selado(ev.source), false)) ev.cancel = true; }));
