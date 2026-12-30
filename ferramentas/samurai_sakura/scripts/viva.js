// Lâmina Viva: ele vira a espada. Quem segura faz o pacto: a alma entra, anda, luta, mexe na bolsa e solta os poderes; quem segura só vive de boas.
import { world, system, InputButton, InputPermissionCategory, EquipmentSlot } from "@minecraft/server";
import { N, est, tentar, jogadores, cada, depois, fx, som, soma, acima, item, inv, dist, corpoLeve, voltarAoCorpo, cabe, aviso, curar, ef, inimigos, ferir, area, visual, levar, repetir, naMira, frente, remover, achaChao, mao, paraLonge, setCfg, cfg, rio, esfera, subida, peito, bloco, vazio, dar, veste } from "./nucleo.js";
import { seguir, soltarCamera } from "./camera.js";
import { atirar, emVolta } from "./projeteis.js";
import { controle, apertando } from "./voo.js";
import { carona } from "./bloco.js";
import { poder, PODERES } from "./registro.js";
import { tornado } from "./ataque.js";
import { cupula } from "./protecao.js";
import { risco, cortar } from "./espada.js";
import { acao, pararLaco } from "./passos.js";
import { empunharOrbe } from "./formas.js";
import { tecnicasDe, ESTILO } from "./laminas.js";
import { tela } from "./tela.js";
const ID = N + "espada_viva", dele = (it, p) => it?.typeId === ID && it.getDynamicProperty(N + "alma") === p.id;
/** finca a lâmina no chão: ela sobe girando, desce como um raio e floresce em volta */
function fincar(p, em, dim, espera) {
  const s = est(p), v = { x: em.x, y: achaChao(dim, em) ?? em.y, z: em.z }; remover(s.viva?.e);
  s.viva = { em: v, dim, e: visual(dim, "lamina_cravada", v, 0, { giro: p.getRotation().y }), pega: system.currentTick + espera, desde: system.currentTick };
  depois(19, () => { if (!p.isValid || !s.viva?.e?.isValid) return; fx(dim, "onda", v); fx(dim, "explosao", acima(v, 0.4)); fx(dim, "clarao_rosa", acima(v, 1)); fx(dim, "sopro_rosa", v); som(dim, "random.anvil_land", v, 1.5, 0.6); som(dim, "break.cherry_leaves", v, 0.8, 1.4); for (const e of inimigos(p, v, 3.5, dim)) { ferir(p, e, 12); paraLonge(e, v, 1, 0.35); } });
}
export function virarEspada(p) {
  const s = est(p); if (s.fora || s.forma || s.gigante || s.avatar || s.furia > 0) return aviso(p, "§dVolte ao normal primeiro"); if (s.virando) return; s.virando = true; const d = p.dimension; s.intocavel = system.currentTick + 30;
  acao(p, "virar_lamina"); fx(d, "sopro_rosa", p.location); som(d, "item.trident.riptide_1", p.location, 1.3, 1);
  repetir(p, 17, 1, (i) => { const l = p.location; if (i % 3 === 0) fx(d, "esteira", acima(l, 0.3 + i * 0.1)); if (i % 5 === 0) fx(d, "junta", acima(l, 1)); if (i > 9) fx(d, "fagulha_rosa", acima(l, 1.6)); }, () => {
    s.virando = undefined; if (s.fora || s.forma || s.gigante) return; const l = { ...p.location }; fx(d, "clarao_rosa", acima(l, 1.3)); fx(d, "estouro", acima(l, 1)); som(d, "item.trident.return", l, 1.2, 1); pararLaco(p); empunharOrbe(p); corpoLeve(p, "espada"); fincar(p, l, d, 26); aviso(p, "§dVocê é uma espada. §7Espere alguém encostar e pegar; agache 2 vezes para o menu"); });
}
/** entrega a lâmina na mão de quem chegou e sela o pacto */
function entregar(p, q) {
  const c = inv(q), i = !c.getItem(q.selectedSlotIndex) ? q.selectedSlotIndex : [...Array(c.size).keys()].find((k) => !c.getItem(k)); if (i === undefined) { aviso(q, "§7Abra um espaço para pegar a Lâmina Viva"); return false; }
  const s = est(p), it = item("espada_viva"); it.setDynamicProperty(N + "alma", p.id); it.nameTag = `§d${p.name}, a Lâmina Viva`; it.keepOnDeath = false; c.setItem(i, it); if (i < 9) q.selectedSlotIndex = i; remover(s.viva.e); s.viva.e = undefined; const d = q.dimension, l = q.location;
  acao(q, "respira"); fx(d, "sopro_rosa", l); fx(d, "clarao_rosa", acima(l, 1.4)); visual(d, "selo", acima(l, 0.05), 50, { escala: 3 }); som(d, "item.trident.return", l, 0.9, 1); som(d, "beacon.power", l, 1.6, 0.6); esfera(d, acima(l, 1), 4.5, 0.4, { qtd: 90, tempo: 1.1, giro: 520 }); subida(d, l, 2.2, { qtd: 40, alto: 3.4, luz: true });
  depois(20, () => { if (p.isValid && q.isValid && s.viva?.com === q.id) pactuar(p, q); }); return true;
}
// ---------- o pacto ----------
const TRAVA = [InputPermissionCategory.LateralMovement, InputPermissionCategory.Jump];
/** solta o corpo de quem segurava: os controles voltam sempre */
export function libertar(q) { if (!q?.isValid || !cfg(q, "pacto", false)) return; setCfg(q, "pacto", undefined); est(q).alma = undefined; for (const k of TRAVA) tentar(() => q.inputPermissions.setPermissionCategory(k, true), "libertar"); soltarCamera(q); }
export function pactuar(p, q) {
  const s = est(p); if (!s.viva || cfg(q, "pacto", false)) return; s.viva.pacto = q.id; est(q).alma = p.id; setCfg(q, "pacto", true); for (const k of TRAVA) tentar(() => q.inputPermissions.setPermissionCategory(k, false), "pacto");
  const d = q.dimension; rio(d, acima(q.location, 3), acima(q.location, 1), { qtd: 60, tempo: 0.8, abre: 1.4 }); fx(d, "estouro", acima(q.location, 1)); som(d, "beacon.activate", q.location, 1.7, 0.8);
  p.onScreenDisplay.setTitle("§dPacto Selado", { subtitle: `§fVocê controla ${q.name}`, fadeInDuration: 6, stayDuration: 44, fadeOutDuration: 12 }); aviso(p, "§7Ande, pule, bata e use o cristal. §dAgache 2 vezes §7para a bolsa e os poderes");
  q.onScreenDisplay.setTitle("§dPacto Selado", { subtitle: "§fRelaxe: a lâmina cuida de tudo", fadeInDuration: 6, stayDuration: 44, fadeOutDuration: 12 }); aviso(q, "§7Agache 2 vezes para retomar o seu corpo");
}
export function romper(p) { const s = est(p); if (!s.viva?.pacto) return; const q = world.getEntity(s.viva.pacto); s.viva.pacto = undefined; libertar(/** @type {any} */ (q)); }
/** quem segura agacha 2 vezes e volta a mandar no próprio corpo */
export function retomar(q) { const p = world.getAllPlayers().find((x) => x.id === est(q).alma); if (p) { romper(p); est(p).viva.recusou = true; aviso(p, "§7Quem te segura retomou o próprio corpo"); } else libertar(q); aviso(q, "§dVocê voltou a mandar no seu corpo"); }
/** gira o corpo sem teleporte, para não dar tranco */
function virar(q, r) { try { q.setRotation({ x: r.x, y: r.y }); } catch (e) { const v = q.getVelocity(); q.teleport(q.location, { rotation: { x: r.x, y: r.y } }); q.applyKnockback({ x: v.x, z: v.z }, v.y); } }
/** a alma dirige o corpo: olhar, andar, correr, pular e subir degrau */
function dirigir(p, q) {
  const t = system.currentTick, r = p.getRotation(), a = q.getRotation(), c = controle(p), anda = Math.hypot(c.x, c.z), v = q.getVelocity(), s = est(p).viva;
  if (t % 2 === 0 && (Math.abs(((r.y - a.y + 540) % 360) - 180) > 3 || Math.abs(r.x - a.x) > 4)) virar(q, r);
  const pula = apertando(p, InputButton.Jump) && q.isOnGround && t > (s.pulou ?? 0); if (anda < 0.1 && !pula) { s.preso = 0; return; }
  const k = p.isSprinting || anda > 0.95 && s.corre ? 0.62 : 0.44, preso = anda > 0.1 && Math.hypot(v.x, v.z) < 0.03 && q.isOnGround; s.preso = preso ? (s.preso ?? 0) + 1 : 0; const sobe = pula || s.preso > 3; if (sobe) { s.pulou = t + 8; s.preso = 0; }
  q.applyKnockback({ x: c.x * k, z: c.z * k }, sobe ? 0.5 : q.isInWater ? (apertando(p, InputButton.Jump) ? 0.16 : -0.02) : q.isOnGround ? 0 : v.y);
}
/** golpe da alma: o corpo de quem segura faz a sequência inteira */
export function golpear(p) { const h = portador(p); if (!h) return; const s = est(h.q), t = system.currentTick; if (!h.segura) { if (h.i < 9) h.q.selectedSlotIndex = h.i; return; } if (t < (s.golpeAte ?? 0)) return; cortar(h.q); }
export const pactuado = (p) => { const q = est(p).viva?.pacto && world.getEntity(est(p).viva.pacto); return q?.isValid ? /** @type {any} */ (q) : undefined; };

// ---------- a bolsa de quem segura ----------
/** @type {[RegExp, string][]} */
const VESTE = [[/helmet|_head$|skull|chapeu|elmo|turtle_shell/, "Head"], [/chestplate|elytra|roupa_|peito/, "Chest"], [/leggings|hakama|calca/, "Legs"], [/boots|tabi|bota/, "Feet"], [/shield|totem|torch/, "Offhand"]];
const nomeDe = (it) => (it.nameTag ?? it.typeId.replace(/^\w+:/, "").replaceAll("_", " ")) + (it.amount > 1 ? ` x${it.amount}` : "");
export function bolsa(p) {
  const q = pactuado(p); if (!q) return aviso(p, "§7Só com o pacto ativo"); const c = inv(q), l = []; for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it && !dele(it, p)) l.push([(i < 9 ? "» " : "") + nomeDe(it), () => peca(p, q, i, it.typeId)]); }
  tela(p, "Bolsa de " + q.name, l.length ? "Os itens com » estão na barra. Toque para mexer." : "Vazia.", [["Dar algo meu", () => doar(p, q)], ["Tirar a armadura", () => { for (const [, k] of VESTE) { const it = veste(q, k); if (it) { q.getComponent("minecraft:equippable").setEquipment(EquipmentSlot[k]); dar(q, it); } } bolsa(p); }], ...l], () => pacto(p));
}
function peca(p, q, i, id) {
  const c = inv(q), it = c.getItem(i), v = () => bolsa(p); if (it?.typeId !== id) return v(); const onde = VESTE.find(([r]) => r.test(id))?.[1], o = [];
  o.push(["Trazer para a barra", () => { const k = [...Array(9).keys()].find((x) => !c.getItem(x)) ?? [...Array(9).keys()].find((x) => !dele(c.getItem(x), p)); if (i !== k) c.swapItems(i, k, c); v(); }]); if (onde) o.push(["Vestir", () => { const eq = q.getComponent("minecraft:equippable"), a = eq.getEquipment(EquipmentSlot[onde]); if (!eq.setEquipment(EquipmentSlot[onde], it)) return aviso(p, "§7Isso não veste"); c.setItem(i, a); som(q.dimension, "armor.equip_leather", q.location); v(); }]);
  o.push(["Pegar para mim", () => { c.setItem(i); dar(p, it); v(); }], ["Jogar no chão", () => { c.setItem(i); const e = q.dimension.spawnItem(it, acima(q.location, 1.2)), f = q.getViewDirection(); e.applyImpulse({ x: f.x * 0.3, y: 0.15, z: f.z * 0.3 }); v(); }]);
  if (it.amount > 1) o.push(["Jogar metade", () => { const n = Math.floor(it.amount / 2), m = it.clone(); m.amount = n; it.amount -= n; c.setItem(i, it); q.dimension.spawnItem(m, acima(q.location, 1.2)); v(); }]); tela(p, nomeDe(it), " ", o, v);
}
const doar = (p, q) => { const c = inv(p), l = []; for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it && it.typeId !== N + "orbe") l.push([nomeDe(it), () => { c.setItem(i); dar(q, it); doar(p, q); }]); } tela(p, "Dar a " + q.name, l.length ? "Toque para entregar." : "Você está sem itens.", l, () => bolsa(p)); };
/** quebrar e pôr blocos pelas mãos de quem segura */
function maos(p, q, quebra) {
  const h = q.getBlockFromViewDirection({ maxDistance: 7, includePassableBlocks: quebra }); if (!h) return aviso(p, "§7Olhe para um bloco"); acao(q, "bater");
  if (quebra) { const b = h.block; if (/bedrock|barrier|command|portal/.test(b.typeId) || b.isLiquid) return; q.runCommand(`setblock ${b.x} ${b.y} ${b.z} air destroy`); return; }
  const c = inv(q), b = { East: h.block.east(), West: h.block.west(), Up: h.block.above(), Down: h.block.below(), North: h.block.north(), South: h.block.south() }[String(h.face)]; if (!b || !vazio(b)) return;
  for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (!it || dele(it, p)) continue; if (!tentarBloco(b, it.typeId)) continue; if (it.amount > 1) { it.amount--; c.setItem(i, it); } else c.setItem(i); som(q.dimension, "dig.stone", b.location, 0.9, 0.8); return; } aviso(p, "§7Sem blocos na bolsa");
}
const tentarBloco = (b, id) => { try { b.setType(id); return true; } catch (e) { return false; } };
/** o painel do pacto */
export function pacto(p) {
  const s = est(p), h = portador(p), q = pactuado(p), nome = h?.q.name, i = s.viva?.arma ?? 3;
  if (!h) return tela(p, "Lâmina Viva", "Esperando alguém pegar você.", [["Voltar ao normal", () => sairDaEspada(p)]]);
  tela(p, "Lâmina Viva", q ? `Você controla ${nome}.\nBater corta. Usar o cristal solta: ${AJUDAS[i][0]}.` : `Nas mãos de ${nome}, com o corpo solto.`, [["Voltar ao normal\nSair da espada", () => sairDaEspada(p)], ...(q ? [["Bolsa\nPegar, vestir, dar e jogar itens", () => bolsa(p)], ["Quebrar o bloco que olho", () => maos(p, q, true)], ["Colocar um bloco da bolsa", () => maos(p, q, false)], ["Soltar o corpo\nQuem te segura volta a andar", () => romper(p)]] : [["Pedir o pacto\nEntrar no corpo de quem te segura", () => pedir(p, h.q)]]),
    ...Object.entries(ESTILO).map(([k, n]) => [`${n}\nTécnicas pela mão de quem segura`, () => tela(p, n, "Toque para soltar.", tecnicasDe(k).map((id) => PODERES.get(id)).map((x) => [`${x.nome}\n${x.desc}`, () => peloCorpo(p, x), x.icone]), () => pacto(p))]), ...AJUDAS.map(([n], k) => [`${k === i ? "» " : ""}${n}`, () => { s.viva.arma = k; ajudar(p, k); }])]);
}
/** usar o cristal com o pacto: solta o poder armado pela mão de quem segura */
export function armada(p) { if (!portador(p)) return pacto(p); ajudar(p, est(p).viva.arma ?? 3); }
function peloCorpo(p, x) { const h = portador(p); if (!h) return; if (h.i < 9) h.q.selectedSlotIndex = h.i; const cd = est(p).cd, t = system.currentTick; if ((cd[x.id] ?? 0) > t) return aviso(p, `§7${x.nome} volta em §f${((cd[x.id] - t) / 20).toFixed(1)}s`); cd[x.id] = t + x.cd; depois(2, () => h.q.isValid && x.f(h.q), "técnica da alma"); }
function pedir(p, q) { aviso(p, "§7Esperando a resposta..."); tela(q, "A lâmina pede um pacto", `${p.name} quer entrar no seu corpo e lutar por você. Você pode retomar quando quiser: agache 2 vezes.`, [["Aceitar", () => { if (est(p).viva) { est(p).viva.recusou = undefined; pactuar(p, q); } }], ["Agora não", () => aviso(p, "§7O pacto foi recusado")]]); }

export function portador(p) { for (const q of world.getAllPlayers()) { if (q.id === p.id) continue; const c = tentar(() => inv(q), "inventário"); if (!c) continue; for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) return { q, i, segura: i === q.selectedSlotIndex }; } }
function recolher(p) { for (const q of world.getAllPlayers()) tentar(() => { const c = inv(q); for (let i = 0; i < c.size; i++) if (dele(c.getItem(i), p)) c.setItem(i); }, "recolher"); for (const e of tentar(() => p.dimension.getEntities({ type: "minecraft:item" }), "itens") ?? []) if (dele(e.getComponent("minecraft:item")?.itemStack, p)) e.remove(); }
export function sairDaEspada(p) { const s = est(p); if (!s.viva) return; romper(p); const v = cabe(p.dimension, s.viva.em ?? p.location); recolher(p); remover(s.viva.e); s.viva = undefined; soltarCamera(p); voltarAoCorpo(p, v); fx(p.dimension, "explosao", acima(v, 1)); som(p.dimension, "place.cherry_leaves", v, 1, 1); }
cada(1, () => { for (const p of jogadores()) { const s = est(p); if (s.fora !== "espada" || !s.viva) continue; const q = pactuado(p); if (q) dirigir(p, q); } }, "pacto");
cada(2, () => { for (const p of jogadores()) { const s = est(p); if (s.fora !== "espada" || !s.viva) continue; const h = portador(p), t = system.currentTick;
  if (h) {
    s.viva.falta = 0; s.viva.em = { ...h.q.location }; if (s.viva.com !== h.q.id) { romper(p); s.viva.com = h.q.id; aviso(p, `§f${h.q.name}§d está com você`); aviso(h.q, "§dA lâmina está viva §7e luta ao seu lado"); }
    if (s.viva.pacto && s.viva.pacto !== h.q.id) romper(p); carona(p, h.q); seguir(p, 1.6, 4.6, h.q.location); if (s.viva.pacto) seguir(h.q, 1.6, 4.6, h.q.location, p);
    if (t % 40 === 0) { ef(h.q, "strength", 4, 1); ef(h.q, "speed", 4); ef(h.q, "resistance", 4, 1); if (s.viva.pacto) curar(h.q, 2); subida(h.q.dimension, h.q.location, 0.9, { qtd: 8, alto: 2.4 }); } continue; }
  const caiu = s.viva.com, dim = s.viva.dim ?? p.dimension; if (caiu) romper(p); s.viva.com = undefined;
  if (s.viva.e?.isValid) { const c = s.viva.em; s.viva.falta = 0; const k = Math.min(1, (t - s.viva.desde) / 26); seguir(p, 1.6 - k * 0.3, 5.2 - k * 0.8, c); if (p.dimension.id !== dim.id || dist(p.location, c) > 0.5) p.teleport(c, { dimension: dim }); if (t % 24 === 0) fx(dim, "brilho", acima(c, 1)); if (t >= s.viva.pega) { const q = dim.getPlayers({ location: c, maxDistance: 1.9 }).find((x) => x.id !== p.id && String(x.getGameMode()) !== "Spectator" && !est(x).fora); if (q && !entregar(p, q)) s.viva.pega = t + 30; } continue; }
  // quem segurava largou ou caiu: a lâmina solta se finca de novo onde parou
  const solta = p.dimension.getEntities({ type: "minecraft:item", location: s.viva.em, maxDistance: 40 }).find((x) => dele(x.getComponent("minecraft:item")?.itemStack, p));
  if (solta) { s.viva.em = { ...solta.location }; s.viva.falta = 0; if (solta.isOnGround || (s.viva.solta = (s.viva.solta ?? 0) + 1) > 16) { const em = { ...solta.location }; solta.remove(); fincar(p, em, p.dimension, 44); } }
  else if ((s.viva.falta = (s.viva.falta ?? 0) + 1) > (caiu ? 10 : 100)) { if (s.viva.falta > 100) { aviso(p, "§7A espada se perdeu; você voltou"); sairDaEspada(p); } } } }, "lâmina viva");
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { const id = p.id, com = est(p).viva?.pacto; if (com) system.run(() => libertar(/** @type {any} */ (world.getEntity(com)))); void id; });
// lâmina guardada num baú depois que ele voltou ao corpo: não sobra cópia na mão de ninguém
cada(20, () => { for (const q of jogadores()) { const it = mao(q), a = it?.typeId === ID && it.getDynamicProperty(N + "alma"); if (!a) continue; const p = world.getAllPlayers().find((x) => x.id === a); if (!p || est(p).fora !== "espada") { inv(q).setItem(q.selectedSlotIndex); fx(q.dimension, "estouro", acima(q.location, 1)); } } }, "lâmina sem alma");
// a alma luta junto: cada golpe de quem segura solta duas pétalas, e o quinto é o corte dos dois
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: q, hitEntity: e }) => tentar(() => {
  if (q?.typeId !== "minecraft:player" || !e?.isValid) return; const a = mao(/** @type {any} */ (q))?.typeId === ID && mao(/** @type {any} */ (q)).getDynamicProperty(N + "alma"); if (!a) return; const s = est(q), t = system.currentTick; if ((s.ecoAte ?? 0) > t) return; s.ecoAte = t + 7; s.eco = (s.eco ?? 0) + 1; const f = frente(q);
  for (const l of [-1, 1]) atirar(q, { de: { x: q.location.x - f.z * l, y: q.location.y + 1.9, z: q.location.z + f.x * l }, dir: { x: f.x - f.z * l * 0.8, y: 0.3, z: f.z + f.x * l * 0.8 }, alvo: e, vel: 0.9, curva: 0.5, dano: 5, vida: 30 });
  if (s.eco % 5 === 0) { const v = { ...e.location }; som(q.dimension, "item.trident.thunder", v, 1.8, 0.4); for (const k of [-1, 1]) risco(q, acima(v, 1), f, 2.1, { inc: 45 * k, vira: k > 0 }); fx(q.dimension, "sopro_rosa", v); area(q, v, 3.4, 12, { joga: 0.6, cima: 0.35 }); }
}, "eco da alma"));
/** poderes que ele solta de dentro da espada, em nome de quem segura */
/** @type {any[][]} */
export const AJUDAS = [["Curar", (q) => { acao(q, "conjurar"); curar(q, 10); fx(q.dimension, "junta", acima(q.location, 1)); }], ["Escudo de flores", (q) => { acao(q, "selo"); cupula(q, 100); ef(q, "resistance", 5, 4); }], ["Lâminas voando", (q) => { acao(q, "apontar"); for (let i = 0; i < 9; i++) atirar(q, { de: emVolta(q.location, i, 9, 1.4, 1.6), alvo: inimigos(q, q.location, 24)[i % 3], dir: q.getViewDirection(), dano: 12, vel: 1.5, curva: 0.4 }); }], ["Corte gigante", (q) => { const v = q.getViewDirection(); atirar(q, { de: soma(acima(q.location, 1.1), v, 1.4), dir: v, modelo: "corte", escala: 3, vel: 1.5, vida: 30, dano: 26, raio: 3, fura: true, trilha: "petalas" }); }],
  ["Tornado", (q) => { acao(q, "danca"); tornado(q, soma(q.location, frente(q), 6), 2.6, 120, 7); }], ["Força da primavera", (q) => { acao(q, "respira"); fx(q.dimension, "sopro_rosa", q.location); fx(q.dimension, "junta", acima(q.location, 1)); ef(q, "strength", 30, 3); ef(q, "speed", 30, 2); ef(q, "jump_boost", 30, 1); }], ["Arrancada", (q) => { acao(q, "estocada"); const v = q.getViewDirection(); q.applyKnockback({ x: v.x * 3.6, z: v.z * 3.6 }, 0.25 + v.y * 0.6); repetir(q, 8, 1, () => { fx(q.dimension, "rastro", acima(q.location, 1)); area(q, q.location, 2.4, 6); }); }], ["Marcar inimigo", (q) => { const a = naMira(q, 30); if (a) { ferir(q, a, 16); ef(a, "slowness", 5, 4); risco(q, acima(a.location, 1), { x: 0.5, y: 0.6, z: 0.6 }, 2); } }],
  ["Mil cortes", (q) => { acao(q, "danca"); som(q.dimension, "item.trident.riptide_2", q.location, 1.5, 1); repetir(q, 12, 2, (i) => { const w = { x: Math.cos(i * 1.1), y: Math.sin(i * 2) * 0.3, z: Math.sin(i * 1.1) }; risco(q, soma(acima(q.location, 1.1), w, 1.4), w, 1.8); area(q, q.location, 5.5, 6, { joga: 0.1 }); }, () => { fx(q.dimension, "explosao", acima(q.location, 1)); area(q, q.location, 6.5, 22, { joga: 1.2, cima: 0.4 }); }); }],
  ["Voar juntos", (q) => { acao(q, "conjurar"); q.applyKnockback({ x: 0, z: 0 }, 1.25); fx(q.dimension, "redemoinho_grande", q.location); depois(16, () => { if (!q.isValid) return; ef(q, "slow_falling", 12); const v = q.getViewDirection(); q.applyKnockback({ x: v.x * 2.4, z: v.z * 2.4 }, 0.3); }); }]];
export function ajudar(p, i) { const h = portador(p); if (!h) return aviso(p, "§7Ninguém está segurando você"); const s = est(p); if (!h.segura && h.i < 9) h.q.selectedSlotIndex = h.i; if ((s.cd.ajuda ?? 0) > system.currentTick) return; s.cd.ajuda = system.currentTick + 12; tentar(() => AJUDAS[i][1](h.q), "ajuda"); aviso(h.q, "§d✿ " + AJUDAS[i][0]); }
poder("Virar", "espada_viva", "Virar Espada", "Você sobe girando, vira a lâmina e finca no chão; quem pegar luta com você", "espada_viva", virarEspada, 20);
export { depois, visual, levar, bloco, vazio, peito };
