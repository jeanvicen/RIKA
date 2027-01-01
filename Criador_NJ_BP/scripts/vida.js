// Onisciência, Criação de Vida, Controle da Morte e Ilusões Absolutas.
import { world, system, EntityDamageCause, BlockVolume } from "@minecraft/server";
import { N, JOG, T, V, tentar, soma, sobe, sub, norm, dist, sorte, meio, plano, part, som, barra, repete, depois, alvos, hostil, fere, empurra, efeito, mirado, pontoMirado, piso, cena, some, treme, clarao, neblina, semNeblina, voz, linha, bum, vivas, ehObra, podeFerir } from "./base.js";

// ---------------------------------------------------------------- onisciência
const vendo = new Map(), prevendo = new Map();
const MINERIOS = { "minecraft:diamond_ore": 1, "minecraft:deepslate_diamond_ore": 1, "minecraft:ancient_debris": 2, "minecraft:emerald_ore": 3, "minecraft:deepslate_emerald_ore": 3, "minecraft:gold_ore": 2, "minecraft:deepslate_gold_ore": 2 };
const NOMES = { 1: "§bdiamante", 2: "§6ouro ou detrito", 3: "§aesmeralda" };
export const onisciencia = {
  ver(p) { vendo.set(p.id, { ate: T() + 600, min: [] }); som(p.dimension, "olho", p.location, 1.4); cena(p.dimension, "olho", sobe(soma(p.location, plano(p), 12), 11), { tam: 2, seg: 4, yaw: p.getRotation().y + 180 }); efeito(p, "night_vision", 40); barra(p, "§eVocê vê tudo por 30 s"); },
  prever(p) { prevendo.set(p.id, { ate: T() + 400, n: 3 }); som(p.dimension, "olho", p.location, 1.2, 1.4); part(p.dimension, "faisca", p.getHeadLocation(), { raio: .5, qtd: 16 }); barra(p, "§eVocê já viu os próximos 3 golpes"); }
};
/** marca colada na frente do olho, na direção da coisa: aparece até através de parede */
function marca(p, olho, l, n, tam) { const v = norm(sub(l, olho)); tentar(() => p.spawnParticle(N + n, soma(olho, v, 2.2))); }
system.runInterval(() => {
  for (const [id, s] of vendo) tentar(() => {
    const p = world.getEntity(id); if (!p?.isValid || T() > s.ate) return vendo.delete(id); const d = p.dimension, olho = p.getHeadLocation();
    if (!s.varre || T() - s.varre > 60) { s.varre = T(); s.min = []; const c = p.location, H = d.heightRange, a = V(Math.floor(c.x) - 16, Math.max(H.min, Math.floor(c.y) - 16), Math.floor(c.z) - 16), b = V(a.x + 32, Math.min(H.max - 1, a.y + 32), a.z + 32); for (const l of d.getBlocks(new BlockVolume(a, b), { includeTypes: Object.keys(MINERIOS) }, true).getBlockLocationIterator()) { if (s.min.length >= 40) break; const k = tentar(() => d.getBlock(l)?.typeId); if (k) s.min.push([V(l.x + .5, l.y + .5, l.z + .5), MINERIOS[k]]); } }
    const l = d.getEntities({ location: p.location, maxDistance: 64, excludeTypes: ["minecraft:item", "minecraft:xp_orb"] }).filter((e) => e.id !== id && !ehObra(e) && e.getComponent("minecraft:health")).map((e) => ({ e, D: dist(e.location, p.location) })).sort((a, b) => a.D - b.D);
    for (const { e } of l.slice(0, 30)) marca(p, olho, meio(e), e.typeId === JOG ? "vejo_gente" : hostil(e) ? "vejo_mau" : "vejo_bom"); for (const [q, c] of s.min) marca(p, olho, q, "vejo_minerio" + c);
    const perigo = l.filter(({ e }) => hostil(e)), q = perigo[0] ?? l[0], cont = [1, 2, 3].map((c) => [s.min.filter((m) => m[1] === c).length, NOMES[c]]).filter((x) => x[0]).map((x) => `${x[1]} ${x[0]}`).join(" ");
    const txt = [{ text: `§eVejo §f${l.length}§e vivos, §c${perigo.length}§e hostis` }]; if (q) { const h = q.e.getComponent("minecraft:health"); txt.push({ text: "\n§7Mais perto: §f" }, q.e.typeId === JOG ? { text: q.e.name } : { translate: q.e.localizationKey }, { text: ` §7a ${Math.round(q.D)} blocos, vida §c${Math.ceil(h.currentValue)}§7/${h.effectiveMax}` }); } if (cont) txt.push({ text: "\n" + cont }); barra(p, { rawtext: txt });
  });
}, 4);
/** antes do dano: desvia de golpe de mob, jogador ou projétil. Não vale pra queda, fogo, lava... */
export function preve(ev) {
  const s = prevendo.get(ev.hurtEntity.id); if (!s) return false; if (T() > s.ate) { prevendo.delete(ev.hurtEntity.id); return false; } const f = ev.damageSource.damagingEntity; if (!f || f.id === ev.hurtEntity.id) return false;
  ev.cancel = true; s.n--; if (s.n <= 0) prevendo.delete(ev.hurtEntity.id); const p = ev.hurtEntity;
  system.run(() => tentar(() => { const g = plano(p), k = Math.random() < .5 ? 1 : -1; part(p.dimension, "rasgo", meio(p), { raio: .7 }); p.applyKnockback({ x: -g.z * k * 1.6, z: g.x * k * 1.6 }, .2); som(p.dimension, "salto", p.location, 1, 1.5); barra(p, s.n > 0 ? `§ePrevisto! §7Faltam ${s.n}` : "§ePrevisto! §cO futuro agora é incerto"); })); return true;
}

// ---------------------------------------------------------------- criação de vida
const leviatas = new Map(); export const temLeviata = (id) => leviatas.has(id);
export const vida = {
  guardiao(p) {
    const d = p.dimension, l = piso(d, soma(p.location, plano(p), 4)), meus = d.getEntities({ type: N + "guardiao" }).filter((e) => e.getDynamicProperty("dono") === p.id); if (meus.length >= 4) { barra(p, "§7Você já tem 4 guardiões por perto"); return null; }
    som(d, "cria", l, 1.6, .9); part(d, "suga", sobe(l, 1.5), { raio: 4 }); cena(d, "raio", l, { tam: 1, seg: .7 }); depois(12, () => { const e = d.spawnEntity(N + "guardiao", l); e.setDynamicProperty("dono", p.id); e.nameTag = "§eGuardião Estelar"; e.getComponent("minecraft:tameable")?.tame(p); treme(d, l, .7, .4, 24); part(d, "faisca", sobe(l, 1.5), { raio: 1.5, qtd: 40 }); });
  },
  leviata(p) {
    const d = p.dimension; if (leviatas.has(p.id)) { some(leviatas.get(p.id).e); leviatas.delete(p.id); barra(p, "§7O Leviatã voltou pras estrelas"); return "livre"; }
    const c = sobe(p.location, 12), e = cena(d, "leviata", c, { tam: 1, seg: 0 }); if (!e) return false; e.nameTag = "§dLeviatã Cósmico"; leviatas.set(p.id, { p, e, a: 0, ate: T() + 2400, l: c }); som(d, "leviata", c, 3); cena(d, "galaxia", c, { tam: 4, seg: 3 }); treme(d, c, .8, 1);
  },
  animais(p) { const d = p.dimension, l = ["cow", "sheep", "pig", "horse", "wolf", "parrot", "fox", "rabbit", "panda", "llama"]; for (let i = 0; i < 6; i++) { const q = piso(d, soma(p.location, V(Math.cos(i * 1.05) * 4, 3, Math.sin(i * 1.05) * 4))); part(d, "faisca", sobe(q, .6), { raio: .6, qtd: 12 }); tentar(() => d.spawnEntity("minecraft:" + l[Math.floor(Math.random() * l.length)], q)); } som(d, "cria", p.location, 1.4, 1.3); },
  gente(p) { const d = p.dimension; for (const k of [-1, 1]) { const g = plano(p), q = piso(d, soma(soma(p.location, g, 3), V(-g.z, 0, g.x), k * 1.3)); part(d, "faisca", sobe(q, 1), { raio: .8, qtd: 20 }); d.spawnEntity("minecraft:villager_v2", q); } som(d, "cria", p.location, 1.4, 1.1); }
};
system.runInterval(() => { for (const [id, s] of leviatas) tentar(() => {
  const { p, e } = s; if (!e.isValid) { leviatas.delete(id); if (p.isValid) barra(p, "§7O Leviatã se foi"); return; } if (!p.isValid || p.dimension.id !== e.dimension.id || T() > s.ate) { some(e); leviatas.delete(id); return; }
  s.a += .035; const c = p.location, q = V(c.x + Math.cos(s.a) * 13, c.y + 11 + Math.sin(s.a * 1.7) * 2.5, c.z + Math.sin(s.a) * 13); s.l = soma(s.l, sub(q, s.l), .12); const v = sub(q, e.location), y = (Math.atan2(-v.x, v.z) * 180) / Math.PI; e.teleport(s.l, { rotation: { x: 0, y } });
  if (T() % 30 === 0) { const a = alvos(p, e.dimension, c, 30).filter(hostil).sort((x, z) => dist(x.location, c) - dist(z.location, c))[0]; if (a) { linha(e.dimension, "feixe", s.l, meio(a), 1, 40); som(e.dimension, "energia", s.l, 1.4, 1.6); part(e.dimension, "faisca", meio(a), { raio: 1, qtd: 16 }); fere(p, a, 18); } }
}); }, 1);

// ---------------------------------------------------------------- controle da morte
const mortos = [], caidos = new Map();
export function anotaMorte(e) {
  tentar(() => { const l = { ...e.location }; if (e.typeId === JOG) { caidos.set(e.id, { d: e.dimension, l, t: T() }); e.setDynamicProperty(N + "morte", JSON.stringify([e.dimension.id, l.x, l.y, l.z])); return; } if (ehObra(e) || !e.typeId.startsWith("minecraft:") || /ender_dragon|wither$|armor_stand/.test(e.typeId)) return; mortos.push({ tipo: e.typeId, nome: e.nameTag, d: e.dimension.id, l, t: T() }); if (mortos.length > 40) mortos.shift(); });
}
const alma = (d, a, b) => linha(d, "alma", a, b, .8);
export const morte = {
  tirar(p) { const e = mirado(p, 64); if (!e) return false; const d = p.dimension, l = meio(e); alma(d, l, p.getHeadLocation()); part(d, "apaga", l, { raio: .8 }); som(d, "morte", l, 1.5); if (!fere(p, e, 10000, EntityDamageCause.magic)) tentar(() => e.kill()); },
  ceifar(p) { const d = p.dimension, l = alvos(p, d, p.location, 20).filter(hostil); if (!l.length) return false; voz(p, .5); cena(d, "onda", p.location, { tam: 20, seg: 1.8, cor: 2 }); som(d, "morte", p.location, 2, .7); l.forEach((e, i) => depois(4 + i * 2, () => { if (!e.isValid) return; alma(d, meio(e), meio(p)); if (!fere(p, e, 10000, EntityDamageCause.magic)) e.kill(); })); },
  devolver(p) {
    const d = p.dimension; let n = 0; for (let i = mortos.length - 1; i >= 0 && n < 16; i--) { const m = mortos[i]; if (m.d !== d.id || T() - m.t > 6000 || dist(m.l, p.location) > 64) continue; mortos.splice(i, 1); n++; const k = n; depois(k * 3, () => { cena(d, "raio", m.l, { tam: .7, seg: .6, cor: 1 }); part(d, "alma", sobe(m.l, .5)); const e = d.spawnEntity(m.tipo, m.l); if (m.nome) e.nameTag = m.nome; }); }
    for (const q of world.getAllPlayers()) { if (q.id === p.id) continue; const c = caidos.get(q.id), h = tentar(() => q.getComponent("minecraft:health")); if (!h || h.currentValue <= 0) continue; if (c && T() - c.t < 6000) { caidos.delete(q.id); n++; q.teleport(c.l, { dimension: c.d }); cena(c.d, "raio", c.l, { tam: 1, seg: .7 }); barra(q, `§e${p.name} trouxe você de volta`); } if (q.dimension.id === d.id && dist(q.location, p.location) < 20 && h.currentValue < h.effectiveMax) { n++; h.setCurrentValue(h.effectiveMax); part(d, "alma", meio(q)); } }
    if (!n) return false; som(d, "devolve", p.location, 2); barra(p, `§eVidas devolvidas: §f${n}`);
  }
};

// ---------------------------------------------------------------- ilusões
export const ilusao = {
  ecos(p) {
    const d = p.dimension, l = []; for (let i = 0; i < 6; i++) { const a = i * 1.047, q = piso(d, soma(p.location, V(Math.cos(a) * 4.5, 2, Math.sin(a) * 4.5)), 8), e = cena(d, "eco", q, { tam: 1, seg: 12, cor: 0, yaw: (a * 180) / Math.PI - 90 }); if (e) { e.nameTag = p.name; l.push(e); } part(d, "rasgo", sobe(q, 1), { raio: .6 }); }
    efeito(p, "invisibility", 10); som(d, "ilusao", p.location, 1.6); const maus = alvos(p, d, p.location, 24).filter(hostil); maus.forEach((e, i) => { const x = l[i % l.length]; if (x) tentar(() => e.applyDamage(1, { cause: EntityDamageCause.entityAttack, damagingEntity: x })); });   // eles acham que o eco bateu e vão atrás dele
    repete(23, 10, () => { for (const e of l) tentar(() => e.isValid && part(d, "brilho", meio(e))); }); barra(p, "§dSeis ecos seus. §7Você some por 10 s");
  },
  fim(p) {
    const d = p.dimension, c = { ...p.location }, f = plano(p); som(d, "ilusao", c, 2, .6); cena(d, "fenda", sobe(soma(c, f, 22), 24), { tam: 1.5, seg: 11, cor: 2, yaw: p.getRotation().y + 180 }); const gente = d.getPlayers({ location: c, maxDistance: 48 }); for (const q of gente) neblina(q, "ruptura"); depois(220, () => { for (const q of gente) tentar(() => q.isValid && semNeblina(q, "ruptura")); });
    repete(10, 20, (n) => {   // nada disso existe: cai, explode e não quebra nada
      const l = piso(d, V(c.x + sorte(-22, 22), c.y + 8, c.z + sorte(-22, 22)), 30), e = cena(d, "planeta", sobe(l, 34), { tam: sorte(1.5, 3.2), cor: 1 + (n % 2) * 4, seg: 1.5 }); repete(28, 1, (k) => tentar(() => e?.isValid && e.teleport(sobe(l, 34 * (1 - ((k + 1) / 28) ** 2))))); depois(28, () => bum(d, l, 7, n % 3));
      const maus = alvos(p, d, c, 28).filter(hostil); for (const [i, e] of maus.entries()) { efeito(e, "weakness", 3, 2); efeito(e, "slowness", 3, 1); const o = maus[(i + 1) % maus.length]; if (o && o.id !== e.id) tentar(() => e.applyDamage(3, { cause: EntityDamageCause.entityAttack, damagingEntity: o })); }   // no pânico, um ataca o outro
    }); barra(p, "§dO fim do mundo. §7De mentira, mas eles não sabem");
  }
};
export const esqueceVida = (id) => { vendo.delete(id); prevendo.delete(id); caidos.delete(id); const s = leviatas.get(id); if (s) { some(s.e); leviatas.delete(id); } };
