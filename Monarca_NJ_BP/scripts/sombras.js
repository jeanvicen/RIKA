// As sombras em campo: nascer, obedecer, lutar, tombar e voltar ao Arsenal.
import { world, system, EntityDamageCause } from "@minecraft/server";
import { N, tentar, agora, jogadores, dist, soma, menos, norma, tam, alto, frente, sorte, vivo, chao, part, som, somDe, treme, peca, ehPeca, espera, aviso } from "./base.js";
import { dados, salva, mobDe, nome, ficha, vidaDe, danoDe, feridas, promove, PATENTES, COR, GENERAIS } from "./arsenal.js";
import { coroado } from "./coroados.js";
import { forca } from "./poder.js";
import { ganhaXp } from "./sistema.js";
export const campo = new Map();                 // id da entidade -> sombra
const ordens = new Map(), filas = new Map();    // id do dono -> modo / quem falta nascer
export const ordem = (p) => ordens.get(p.id) ?? "segue";
export const ehSombra = (e) => !!e && campo.has(e.id);
export const doDono = (p) => [...campo.values()].filter((s) => s.dono === p.id);
export const ativas = (p) => doDono(p).filter((s) => !s.cena && s.fase !== 2);
export const naFila = (p) => filas.get(p.id)?.length ?? 0;
/** quantas de cada patente estão descansando no Arsenal */
export function livres(p, chave) {
  const c = [...(dados(p).t[chave] ?? [0, 0, 0, 0, 0])];
  for (const s of doDono(p)) if (s.chave === chave && !s.cena) c[s.r]--;
  for (const f of filas.get(p.id) ?? []) if (f.chave === chave) c[f.r]--;
  for (const m of feridas(p)) if (m[0] === chave) c[m[1]]--;
  return c.map((x) => Math.max(0, x));
}
export const vagas = (p) => Math.max(0, dados(p).cfg.limite - ativas(p).length - naFila(p));
/** fileiras atrás do dono; cada uma é uma onda */
function lugares(p, n, colunas = 7) {
  const f = frente(p), l = { x: f.z, y: 0, z: -f.x }, o = p.location, r = [];
  for (let i = 0; i < n; i++) { const k = Math.floor(i / colunas), nesta = Math.min(colunas, n - k * colunas), c = (i % colunas) - (nesta - 1) / 2; r.push({ loc: soma(soma(o, f, -(3 + k * 2.3)), l, c * 2.1 + (k % 2) * 0.5), onda: k }); }
  return r;
}
export function invoca(p, pedidos, { colunas = 7, ritmo = 5, atraso = 0 } = {}) {
  const q = filas.get(p.id) ?? [], lista = pedidos.slice(0, vagas(p)), L = lugares(p, lista.length, colunas), t = agora() + atraso;
  lista.forEach(([chave, r], i) => q.push({ chave, r, loc: L[i].loc, quando: t + L[i].onda * ritmo * 2 + Math.floor((i % colunas) / 2) })); filas.set(p.id, q); return lista.length;
}
export function escolhe(p, chave, n) { const c = livres(p, chave), r = []; for (let k = 4; k >= 0; k--) for (let i = 0; i < c[k] && r.length < n; i++) r.push([chave, k]); return r; }
/** generais na frente e o resto misturado, para a tropa ter de tudo mesmo com limite baixo */
export function tropa(p, n) {
  const cv = Object.keys(dados(p).t), g = cv.filter((c) => GENERAIS.includes(c)).flatMap((c) => escolhe(p, c, 9)), o = cv.filter((c) => !GENERAIS.includes(c)).map((c) => escolhe(p, c, n)).sort((a, b) => (b[0] ? vidaDe(b[0][0], b[0][1]) : 0) - (a[0] ? vidaDe(a[0][0], a[0][1]) : 0)), r = g.slice(0, n);
  for (let i = 0; r.length < n && o.some((x) => x.length > i); i++) for (const x of o) if (x[i] && r.length < n) r.push(x[i]);
  return r;
}
export function nasce(p, chave, r, loc, { cena = false, mudo = false } = {}) {
  const dim = p.dimension, v = ficha(chave); if (!v) return;
  const e = tentar(() => dim.spawnEntity(N + mobDe(chave), alto(loc, v[2] ? 0.6 : 0), { initialRotation: p.getRotation().y })); if (!e) return;
  const s = { e, id: e.id, dono: p.id, chave, r, fase: 0, t: agora(), cena, golpe: 0, especial: 0, perto: 0 }; campo.set(e.id, s);
  tentar(() => e.getComponent("minecraft:tameable")?.tame(p)); e.setProperty(N + "patente", r); e.triggerEvent(N + "p" + r);
  if (chave.includes("|") || GENERAIS.includes(chave)) e.nameTag = COR[r] + nome(chave);
  part(dim, "fumaca", loc, { n: 7, raio: Math.max(0.6, v[5] * 0.7) }); part(dim, "brasa", loc, { n: 5, raio: 0.7 }); part(dim, "anel", loc, { raio: 0.8 + v[5] });
  if (!mudo) som(dim, "emerge", loc, 0.5, sorte(0.85, 1.15));
  espera(40, () => acorda(s)); return s;
}
function acorda(s) {
  if (!s.e.isValid || s.fase !== 0) return; s.fase = 1; s.e.setProperty(N + "fase", 1); if (s.cena) return;
  s.e.triggerEvent(N + "acorda"); const p = dono(s); if (p) { const o = ordem(p); if (o !== "segue") s.e.triggerEvent(N + o); if (o === "fica") s.posto = s.e.location; }
}
const dono = (s) => world.getEntity(s.dono);
/** afunda no chão e volta ao Arsenal */
export function afunda(s, mudo = true) {
  if (s.fase === 2) return; s.fase = 2; if (!s.e.isValid) { campo.delete(s.id); return; }
  tentar(() => { s.e.getComponent("minecraft:rideable")?.ejectRiders(); }); s.e.triggerEvent(N + "dorme"); s.e.setProperty(N + "fase", 2);
  part(s.e.dimension, "fumaca", s.e.location, { n: 5, raio: 0.8 }); part(s.e.dimension, "anel_dentro", s.e.location, { raio: 1.6 }); if (!mudo) som(s.e.dimension, "afunda", s.e.location, 0.6);
  espera(23, () => some(s));
}
export function some(s) { campo.delete(s.id); if (s.e.isValid) s.e.remove(); }
export function recolhe(p, { ja = false } = {}) {
  filas.delete(p.id); marcas.delete(p.id); const l = doDono(p); for (const s of l) ja ? some(s) : afunda(s);
  if (l.length && !ja) { som(p.dimension, "recolhe", p.location, 1); part(p.dimension, "anel_dentro", p.location, { raio: 9 }); part(p.dimension, "vortice", alto(p.location, 1), { raio: 2.5 }); } return l.length;
}
function tomba(s) {
  const p = dono(s); if (p && !s.cena) { dados(p).m.push([s.chave, s.r, Date.now() + 30000]); salva(p); }
  if (s.e.isValid) { part(s.e.dimension, "estilhaco", alto(s.e.location, 1), { n: 14, raio: 1 }); part(s.e.dimension, "alma", s.e.location, { n: 4, raio: 0.4 }); } afunda(s, false);
}
export function manda(p, modo) { ordens.set(p.id, modo); for (const s of ativas(p)) if (s.fase === 1 && !s.montada) { s.e.triggerEvent(N + modo); s.posto = s.e.location; } }
const marcas = new Map();   // dono -> alvo marcado
/** a sombra "sente" o alvo bater nela e revida; quem se distrai é lembrado de novo por 12 s */
function instiga(p, alvo) {
  let n = 0; for (const s of ativas(p)) { if (s.fase !== 1 || s.montada || !s.e.isValid || s.e.dimension.id !== alvo.dimension.id) continue; n++; if (tentar(() => s.e.target?.id) === alvo.id) continue; s.toque = agora(); tentar(() => s.e.applyDamage(1, { cause: EntityDamageCause.entityAttack, damagingEntity: alvo })); s.toque = 0; }
  return n;
}
export function ataca(p, alvo) { marcas.set(p.id, { alvo, ate: agora() + 240 }); return instiga(p, alvo); }
const MATA = new Set(["void", "selfDestruct", "override"]), BRIGA = new Set(["entityAttack", "projectile", "entityExplosion", "sonicBoom", "magic", "thorns", "ramAttack", "maceSmash", "charging", "wither", "stalactite"]);
const tiros = new Map();   // orbe em voo -> quem atirou (o jogo credita o dano ao próprio orbe)
const atirou = (e) => tiros.get(e.id) ?? tentar(() => campo.get(e.getComponent("minecraft:projectile")?.owner?.id));
/** a criatura por trás do dano, mesmo quando quem encosta é o orbe */
export const quem = (o) => { const a = o?.damagingEntity; return a?.typeId === N + "orbe_tiro" ? atirou(a)?.e : a; };
// ------- regras de dano -------
world.beforeEvents.entityHurt.subscribe((ev) => {
  const alvo = ev.hurtEntity, f = ev.damageSource, a = quem(f), sa = a && campo.get(a.id), s = campo.get(alvo.id);
  if (s) {
    if (MATA.has(f.cause)) return;
    if (s.toque === agora()) { ev.damage = 0.01; return; }
    if (s.fase !== 1 || s.cena || sa || !a || !BRIGA.has(f.cause) || a.id === s.dono || (a.typeId === "minecraft:player" && !world.gameRules.pvp)) { ev.cancel = true; return; }
    if (s.forte) ev.damage *= 0.6;
    const vida = alvo.getComponent("minecraft:health")?.currentValue ?? 0; if (ev.damage >= vida) { ev.cancel = true; s.fase = 3; system.run(() => tomba(s)); } return;
  }
  if (sa) {
    if (alvo.id === sa.dono || (alvo.typeId === "minecraft:player" && !world.gameRules.pvp)) { ev.cancel = true; return; }
    if (f.damagingEntity.typeId === N + "orbe_tiro") ev.damage = danoDe(sa.chave, sa.r); const p = dono(sa); if (p) ev.damage *= (1 + dados(p).at.lid * 0.05) * (sa.forte ? 1.5 : 1); return;
  }
  forca(ev, alvo, a, f);
});
world.afterEvents.entityDie.subscribe((ev) => { const s = campo.get(ev.deadEntity.id); if (s) { if (s.fase !== 2 && s.fase !== 3) tomba(s); campo.delete(s.id); } });
// ------- golpes animados -------
function golpeia(s, alvo) {
  s.golpe ^= 1; tentar(() => s.e.playAnimation(`animation.monarca.${mobDe(s.chave)}.golpe_${s.golpe ? "a" : "b"}`, { controller: "monarca_golpe", blendOutTime: 0.15 }));
  if (!alvo?.isValid) return; const c = ficha(s.chave)[1], t = agora(), l = alvo.location, dim = s.e.dimension; if (Math.random() < 0.5) part(dim, "estilhaco", alto(l, 1), { n: 6, raio: 0.8 });
  if (s.r >= 3) som(dim, "golpe", l, 0.5, sorte(0.85, 1.15));
  if (t - s.especial < 80) return;
  if (c === "estouro") { s.especial = t; system.run(() => tentar(() => dim.createExplosion(alto(l, 0.5), 2.2, { breaksBlocks: false, causesFire: false, source: s.e }))); }
  if (c === "sonico") { s.especial = t; system.run(() => tentar(() => { const o = alto(s.e.location, 1.6), d = menos(alto(l, 1), o); for (let i = 1; i < 6; i++) dim.spawnParticle("minecraft:sonic_explosion", soma(o, d, i / 5)); if (alvo.isValid) alvo.applyDamage(12, { cause: EntityDamageCause.sonicBoom, damagingEntity: s.e }); })); }
}
world.afterEvents.entityHitEntity.subscribe((ev) => { const s = campo.get(ev.damagingEntity?.id); if (s) golpeia(s, ev.hitEntity); });
world.afterEvents.entitySpawn.subscribe(({ entity: e }) => {
  const t = tentar(() => e.typeId); if (t !== "minecraft:arrow" && t !== N + "orbe_tiro") return;
  system.run(() => tentar(() => { const s = campo.get(e.getComponent("minecraft:projectile")?.owner?.id); if (!s) return; if (t !== "minecraft:arrow") { tiros.set(e.id, s); espera(120, () => tiros.delete(e.id)); } golpeia(s); if (t !== "minecraft:arrow") som(s.e.dimension, "magia", s.e.location, 0.5, sorte(0.9, 1.1)); }));
});
// sombras e efeitos que o mundo guardou de outra sessão já estão contados no Arsenal: somem
const orfa = (e) => tentar(() => { if (!e.typeId.startsWith(N) || campo.has(e.id) || ehPeca(e)) return; const f = e.getComponent("minecraft:type_family"); if (f?.hasTypeFamily("monarca_sombra") || f?.hasTypeFamily("monarca_visual")) e.remove(); });
world.afterEvents.entityLoad.subscribe(({ entity }) => system.run(() => { if (entity.isValid) orfa(entity); }));
world.afterEvents.worldLoad.subscribe(() => { for (const d of ["overworld", "nether", "the_end"]) tentar(() => world.getDimension(d).getEntities({ families: ["monarca_sombra"] }).forEach(orfa)); });
// ------- patentes -------
const META = [6, 15, 30, 60];
export function abate(s, morto) {
  const p = dono(s); if (!p || s.cena) return; ganhaXp(p, Math.ceil((morto.getComponent("minecraft:health")?.effectiveMax ?? 20) / 8)); if (s.r > 3) return;
  const d = dados(p), k = `${s.chave}#${s.r}`; d.e[k] = (d.e[k] ?? 0) + 1;
  if (d.e[k] >= META[s.r] && promove(p, s.chave, s.r)) {
    delete d.e[k]; s.r++; s.e.setProperty(N + "patente", s.r); s.e.triggerEvent(N + "p" + s.r); if (s.e.nameTag) s.e.nameTag = COR[s.r] + nome(s.chave);
    tentar(() => s.e.playAnimation(`animation.monarca.${mobDe(s.chave)}.ruge`, { controller: "monarca_golpe", blendOutTime: 0.2 })); peca(s.e.dimension, "fx_pilar", s.e.location, { escala: 1, vida: 2 }); part(s.e.dimension, "runa", s.e.location, { n: 10, raio: 1 }); som(s.e.dimension, "nivel", s.e.location, 0.8, 0.8);
    espera(2, () => s.e.isValid && s.e.getComponent("minecraft:health")?.resetToMaxValue()); p.sendMessage(`§5◆ §f${nome(s.chave)} §7subiu para ${COR[s.r]}${PATENTES[s.r]}§7!`);
  } salva(p);
}
// ------- montaria -------
export function monta(s, p) { s.montada = p.id; s.e.triggerEvent(N + "montar"); som(s.e.dimension, "rugido", s.e.location, 0.8, 0.8); aviso(p, "§dOlhe para cima e avance para voar §7• agache para descer"); }
function desmonta(s) { const p = world.getEntity(s.montada); s.montada = undefined; s.e.triggerEvent(N + "desmontar"); if (p?.isValid) tentar(() => p.addEffect("slow_falling", 120, { showParticles: false })); const o = dono(s); if (o && ordem(o) !== "segue") s.e.triggerEvent(N + ordem(o)); }
world.beforeEvents.playerInteractWithEntity.subscribe((ev) => { const s = campo.get(ev.target.id); if (s && s.dono !== ev.player.id) ev.cancel = true; });
// ------- o passo do tempo -------
function busca(s, p) {
  const a = sorte(0, 6.28), d = sorte(2.5, 5), l = chao(p.dimension, soma(p.location, { x: Math.cos(a) * d, y: 0, z: Math.sin(a) * d })) ?? p.location;
  part(s.e.dimension, "fumaca", s.e.location, { n: 5, raio: 0.8 }); if (tentar(() => s.e.tryTeleport(alto(l, ficha(s.chave)[2] ? 1 : 0), { dimension: p.dimension }))) { part(p.dimension, "fumaca", l, { n: 6, raio: 0.8 }); part(p.dimension, "anel", l, { raio: 1.4 }); }
}
/** empurra de leve até o ponto; quem tem alvo luta em vez de voltar */
function desliza(s, c, folga, t) {
  if (!s.e.isValid || s.e.target) return; const v = { x: c.x - s.e.location.x, y: 0, z: c.z - s.e.location.z }, d = tam(v); if (d < folga || d > 20) return; const u = norma(v), q = Math.min(0.16, 0.05 + d * 0.03);
  tentar(() => { s.e.applyImpulse({ x: u.x * q, y: 0, z: u.z * q }); if (t % 20 === 0 && d > 1.5 && s.e.isOnGround && !ficha(s.chave)[2] && Math.hypot(s.e.getVelocity().x, s.e.getVelocity().z) < 0.03) s.e.applyImpulse({ x: 0, y: 0.42, z: 0 }); });
}
system.runInterval(() => {
  const t = agora(); let cota = 2;
  for (const p of jogadores()) {
    const q = filas.get(p.id); if (q) { for (let i = 0; i < q.length && cota > 0; i++) if (q[i].quando <= t) { const f = q.splice(i--, 1)[0]; cota--; if (!nasce(p, f.chave, f.r, chao(p.dimension, f.loc) ?? p.location, { mudo: Math.random() < 0.55 }) && (f.n = (f.n ?? 0) + 1) < 20) { f.quando = t + 20; f.loc = p.location; q.push(f); } } if (!q.length) filas.delete(p.id); }
  }
  if (t % 2 === 0) for (const p of jogadores()) { // guarda: um anel em volta do dono. ficar: volta ao próprio posto
    const o = ordem(p); if (o === "segue") continue; const l = ativas(p).filter((s) => s.fase === 1 && !s.montada); l.forEach((s, i) => {
      if (o === "fica") { if (s.posto) desliza(s, s.posto, 1.5, t); return; } const k = Math.floor(i / 12), n = Math.min(12, l.length - k * 12), a = (i % 12) / n * 6.283 + k * 0.26, r = 3.4 + k * 2.2; desliza(s, { x: p.location.x + Math.cos(a) * r, z: p.location.z + Math.sin(a) * r }, 0.7, t);
    });
  }
  if (t % 10) return;
  for (const [id, m] of marcas) { const p = world.getEntity(id); if (!p?.isValid || !vivo(m.alvo) || t > m.ate) marcas.delete(id); else instiga(p, m.alvo); }
  for (const s of [...campo.values()]) {
    const p = dono(s); if (!p?.isValid) { some(s); continue; }
    if (!s.e.isValid || s.e.dimension.id !== p.dimension.id) { // ficou para trás (chunk descarregado ou outra dimensão): sai da sombra do dono de novo
      const volta = !s.cena && (s.fase === 0 || s.fase === 1) && coroado(p) && (ordem(p) !== "fica" || s.e.isValid); some(s); if (volta) { const q = filas.get(p.id) ?? []; q.push({ chave: s.chave, r: s.r, loc: soma(p.location, { x: sorte(-5, 5), y: 0, z: sorte(-5, 5) }), quando: t + 20 }); filas.set(p.id, q); } continue;
    } if (s.fase !== 1 || s.cena) continue;
    const r = s.e.getComponent("minecraft:rideable"); if (r) { const g = r.getRiders()[0]; if (g && !s.montada) monta(s, g); else if (!g && s.montada) desmonta(s); if (s.montada) continue; }
    if (!vivo(p)) continue; const c = ficha(s.chave)[1], a = (c === "magia" || c === "arco") && tentar(() => s.e.target);
    if (a && t - s.perto > 30 && dist(a.location, s.e.location) < 2.4 + ficha(s.chave)[5] / 2) { s.perto = t; golpeia(s, a); tentar(() => a.applyDamage(danoDe(s.chave, s.r), { cause: EntityDamageCause.entityAttack, damagingEntity: s.e })); }   // colado demais para atirar: bate
    if (ficha(s.chave)[2] && s.e.location.y > (tentar(() => s.e.target) ?? p).location.y + 4) tentar(() => s.e.applyImpulse({ x: 0, y: -0.16, z: 0 })); const d = dist(s.e.location, p.location);
    if (ordem(p) === "fica") { if (s.posto && dist(s.e.location, s.posto) > 20) tentar(() => s.e.tryTeleport(s.posto)); } else if (d > (ordem(p) === "guarda" ? 18 : 30)) busca(s, p);
  }
}, 1);
world.beforeEvents.playerLeave.subscribe(({ player }) => { const id = player.id; system.run(() => { filas.delete(id); ordens.delete(id); for (const s of [...campo.values()]) if (s.dono === id) some(s); }); });
