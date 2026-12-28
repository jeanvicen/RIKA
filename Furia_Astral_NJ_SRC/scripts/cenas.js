// Cenas: transformacao, nascimento da raca, desejo. A camera e SEMPRE devolvida no fim.
import { system, InputPermissionCategory, EasingType, world } from "@minecraft/server";
import { V, tenta, vivo, depois, repete, som, part, treme, fx, estouro, forma, rnd, alvos, imunes } from "./base.js";
import { est, vestePecas, bonus, formaNatural, kiMax, guarda, daItem, RACA } from "./estado.js";
import { anima, cura } from "./golpes.js";

const presos = new Map();
export function prende(p, ticks) {
  est(p).ocupado = system.currentTick + ticks; imunes.set(p.id, system.currentTick + ticks + 20);
  for (const c of [InputPermissionCategory.Movement, InputPermissionCategory.Camera]) tenta(() => p.inputPermissions.setPermissionCategory(c, false));
  presos.set(p.id, system.currentTick + ticks);
}
export function solta(p) {
  presos.delete(p.id); est(p).ocupado = 0;
  for (const c of [InputPermissionCategory.Movement, InputPermissionCategory.Camera]) tenta(() => p.inputPermissions.setPermissionCategory(c, true));
  tenta(() => p.camera.clear());
}
/** cao de guarda: se uma cena quebrar no meio, o jogador volta sozinho */
export function vigia(p) { const t = presos.get(p.id); if (t !== undefined && system.currentTick > t + 10) solta(p); }

function cam(p, foco, yaw, dist, alt, t, tipo = EasingType.InOutSine) {
  tenta(() => {
    const a = yaw * Math.PI / 180, d = V.norm({ x: Math.cos(a) * dist, y: alt, z: Math.sin(a) * dist }), L = Math.hypot(dist, alt);
    const b = p.dimension.getBlockFromRay(foco, d, { maxDistance: L, includePassableBlocks: false, includeLiquidBlocks: false });
    const q = b ? Math.max(1.2, V.dist(foco, V.add(b.block.location, b.faceLocation)) - .4) : L;
    const o = { location: V.add(foco, d, q), facingLocation: foco }; if (t > 0) o.easeOptions = { easeTime: t, easeType: tipo };
    p.camera.setCamera("minecraft:free", o);
  });
}
const flash = (p, c, i, h, o) => tenta(() => p.camera.fade({ fadeColor: { red: c[0], green: c[1], blue: c[2] }, fadeTime: { fadeInTime: i, holdTime: h, fadeOutTime: o } }));
const titulo = (p, a, b, fica = 50) => tenta(() => p.onScreenDisplay.setTitle(a, { subtitle: b, fadeInDuration: 4, stayDuration: fica, fadeOutDuration: 14 }));

export function transforma(p, id) {
  const s = est(p), nova = forma(id), antiga = s.forma, natural = formaNatural(s);
  if (!vivo(p) || s.ocupado > system.currentTick || antiga === id) return false;
  const volta = id === natural, dim = p.dimension, base = { ...p.location }, foco = V.add(base, { x: 0, y: 1.35, z: 0 });
  if (volta) {
    s.forma = id; vestePecas(p, ["cab"]); bonus(p); s.ki = Math.min(s.ki, kiMax(s)); const f = forma(antiga);
    som(dim, "vento", base, 1, 1.3); part(dim, "sumir", foco, f.a1, { n: 30, r: 1.4, v: 2 }); part(dim, "fumaca", base, f.a1, { n: 8, r: .6, v: 1.2 }); titulo(p, " ", "§7" + nova.nome, 20); return true;
  }
  const nivel = s.raca === "celeste" ? nova.cor - 26 : Math.floor((nova.cor - 1) / 8); // 0,1,2 = tamanho da cena
  if (s.cine === 2) { s.forma = id; vestePecas(p, ["cab"]); bonus(p); cura(p, 9999); s.ki = kiMax(s); estouro(dim, foco, nova, 4, true); som(dim, "grito1", base, 1.5, nova.grito); anima(p, "explodir"); return true; }
  const T = s.cine === 1 ? 34 : [64, 96, 136][nivel], completo = s.cine === 0, no = Math.round(T * .66), yaw = p.getRotation().y + 90;
  s.voo = s.voo && !p.isOnGround; prende(p, T + 6); const cel = s.raca === "celeste";
  // --- ato 1: a energia acorda
  anima(p, cel ? "graca" : "carregar"); som(dim, "carga", base, 1.4, cel ? 1.5 : .9 + (2 - nivel) * .15);
  if (completo) { flash(p, [0, 0, 0], .1, .05, .35); cam(p, V.add(foco, { x: 0, y: .25, z: 0 }), yaw + 24, 2.1, -.5, 0); depois(3, () => cam(p, foco, yaw - 26, 3.4, .1, no / 20 * .55)); depois(no * .52, () => cam(p, foco, yaw - 150, 5.6 + nivel, 1.6, no / 20 * .5)); }
  const anel = fx(dim, "anel", nova.cor, V.add(base, { x: 0, y: .12, z: 0 }), { tam: .4, giro: 160, vida: T }); depois(2, () => anel.tam(1.6 + nivel));
  const pedras = Array.from({ length: 5 + nivel * 3 }, (_, i) => { const a = i * 2.4, q = 1.7 + (i % 3) * .8, l = { x: base.x + Math.cos(a) * q, y: base.y - .4, z: base.z + Math.sin(a) * q }; return { l, v: fx(dim, "laje", nova.cor, l, { tam: rnd(.14, .34), giro: rnd(60, 220), vida: T + 4 }), k: rnd(.018, .045) }; });
  repete(Math.floor(T / 2), 2, (i) => {
    if (!vivo(p)) return false; const u = i * 2 / T;
    for (const q of pedras) { q.l.y += q.k * (1 + u * 2.4); q.v.vai(q.l); }
    part(dim, "subida", base, nova.a1, { n: 5 + Math.round(u * 14), r: 1.1 + u * 1.4, v: 3 + u * 8 }); if (i % 3 === 0) part(dim, "sumir", foco, nova.a1, { n: 8, r: 2.6, v: 5 }); if (i % 7 === 0) treme(dim, base, 14 + nivel * 10, .06 + u * .28, .5);
    if (nivel > 0 && i % 6 === 2 && u > .25) { const a = rnd(0, 6.3), q = rnd(3, 7); fx(dim, "raio", nova.cor, { x: base.x + Math.cos(a) * q, y: base.y - .3, z: base.z + Math.sin(a) * q }, { tam: 1, vida: 3, some: 0 }); som(dim, "trovao", base, .7, rnd(1.1, 1.6)); }
  });
  // --- ato 2: o cabelo pisca entre as duas formas, cada vez mais rapido, e o grito cresce
  depois(no * .38, () => { if (!vivo(p)) return; som(dim, cel ? "sino" : ["grito1", "grito2", "grito3"][nivel], base, 2, nova.grito * (cel ? .8 : 1)); });
  if (completo) { let t = no * .4, k = 0; const troca = (qual) => { if (!vivo(p) || s.trocaFim) return; s.forma = qual; vestePecas(p, ["cab"]); part(dim, "fagulha", V.add(foco, { x: 0, y: .6, z: 0 }), nova.a1, { n: 10, r: .5, v: 4 }); if (qual === id) som(dim, "pulso", base, 1.3, 1.1); }; s.trocaFim = false; for (let esp = 9; t < no - 3; esp = Math.max(3, esp - 1.6)) { const q = k++ % 2 ? antiga : id; depois(t, () => troca(q)); t += esp; } }
  // --- ato 3: explosao
  depois(no, () => {
    if (!vivo(p)) return; s.trocaFim = true; s.forma = id; vestePecas(p, ["cab"]); s.ki = kiMax(s); bonus(p); cura(p, 9999); anima(p, "explodir");
    if (completo) { flash(p, nova.a1, .05, .06, .55); cam(p, V.add(foco, { x: 0, y: 1, z: 0 }), yaw - 178, 8 + nivel * 4, 2.6 + nivel, .3, EasingType.OutExpo); }
    som(dim, "explosao", base, 2.4, 1 - nivel * .12); treme(dim, base, 30 + nivel * 20, .7 + nivel * .5, .9); const pil = fx(dim, "pilar", nova.cor, base, { tam: .4, giro: 300, vida: Math.round(T * .24) }); depois(1, () => pil.tam(2.6 + nivel * 2.4)); estouro(dim, foco, nova, 4 + nivel * 2.5, true);
    for (const k of [0, 4, 8].slice(0, nivel + 1)) depois(k + 1, () => { const a = fx(dim, "anel", nova.cor, V.add(base, { x: 0, y: .4 + k * .25, z: 0 }), { tam: .5, vida: 14, giro: 240 }); depois(1, () => a.tam(7 + nivel * 5 - k * .4)); }); part(dim, "fumaca", base, [.6, .55, .5], { n: 22, r: 1.4, v: 7 + nivel * 3 });
    for (const e of alvos(p, base, 6 + nivel * 3, 30)) { const d = V.norm(V.sub(e.location, base)); tenta(() => e.applyKnockback({ x: d.x * 2.4, z: d.z * 2.4 }, .55)); }
  });
  // --- ato 4: pose
  depois(no + T * .15, () => { if (!vivo(p)) return; titulo(p, `§l§6${nova.nome}`, `§o§f${nova.frase}`, Math.round(T * .3)); if (completo) { cam(p, foco, yaw + 18, 3.0, .15, T * .13 / 20 + .2, EasingType.OutCubic); anima(p, "heroi", { blendOutTime: .3, stopExpression: "q.anim_time > 1.6" }); } });
  depois(T, () => { if (vivo(p)) { solta(p); vestePecas(p); bonus(p); } });
  return true;
}

/** nascimento: o traje se monta peca por peca */
export function nasce(p, raca) {
  guarda(p, "raca", raca); const s = est(p); s.forma = formaNatural(s); if (raca === "vazio") guarda(p, "cor", 7); if (raca === "celeste") guarda(p, "cor", 6); guarda(p, "vestido", true); const f = forma(s.forma), dim = p.dimension, b = { ...p.location }, foco = V.add(b, { x: 0, y: 1.1, z: 0 }), yaw = p.getRotation().y + 90; prende(p, 132);
  flash(p, [0, 0, 0], .2, .3, .7); depois(6, () => cam(p, foco, yaw - 20, 4.2, .2, 0)); depois(9, () => cam(p, foco, yaw + 200, 4.0, .9, 4.4)); som(dim, "sino", b, 1.4, .7); anima(p, "graca");
  const pil = fx(dim, "pilar", f.cor, b, { tam: 1.6, giro: 120, vida: 110 }); repete(50, 2, (i) => { part(dim, "subida", b, f.a1, { n: 8, r: 1.4, v: 4 }); if (i % 5 === 0) part(dim, "brilho", foco, f.a1, { n: 8, r: 1.6, v: .6 }); });
  [["bota", 26], ["perna", 42], ["peito", 58], ["cab", 76]].forEach(([k, t], i) => depois(t, () => { vestePecas(p, [k]); som(dim, "impacto", b, 1, 1.1 + i * .15); som(dim, "estilhaco", b, .8, .8 + i * .15); part(dim, "fagulha", V.add(b, { x: 0, y: [.2, .7, 1.3, 1.8][i], z: 0 }), f.a1, { n: 22, r: .6, v: 4 }); const a = fx(dim, "anel", f.cor, V.add(b, { x: 0, y: [.1, .6, 1.2, 1.8][i], z: 0 }), { tam: 2, vida: 8, giro: 300 }); depois(1, () => a.tam(.6)); }));
  depois(98, () => { pil.fim(6); estouro(dim, foco, f, 5, true); som(dim, "explosao", b, 1.6, 1.1); treme(dim, b, 20, .7, .5); flash(p, f.a1, .05, .05, .5); cam(p, foco, yaw, 3.2, .1, .4, EasingType.OutCubic); titulo(p, `§l§6${RACA[raca]}`, `§o§f${f.frase}`, 34); });
  depois(130, () => { solta(p); daItem(p, "nja:bracelete", true); daItem(p, "nja:orbe", true); bonus(p); p.sendMessage("§6Pronto!§r Segure o §6Orbe§r e §eagache 2 vezes§r para abrir a roda. Escolha o poder, levante e §euse o orbe§r para soltar.\n§7Voar: pule e aperte pular de novo no ar. Agachar desce."); });
}

/** Cethyr atravessa o ceu, desce, pergunta. aoPedir() deve devolver uma promessa com o nome do desejo ou undefined */
export function chamaBaleia(p, aoPedir) {
  const dim = p.dimension, d = V.deAng(p.getRotation().y), b = V.add(p.location, d, 5), chao = { x: b.x, y: p.location.y, z: b.z }, f = forma("aurora"), cap = dim.spawnEntity("nja:capsula", chao), hora = world.getTimeOfDay(), H = Math.min(34, dim.heightRange.max - chao.y - 12); prende(p, 1300);
  const yaw = Math.atan2(-d.z, -d.x) * 180 / Math.PI, topo = V.add(chao, { x: 0, y: 1.6, z: 0 }); flash(p, [0, 0, 0], .2, .2, .6); depois(4, () => cam(p, topo, yaw + 30, 5, 1.4, 0)); depois(8, () => cam(p, topo, yaw - 60, 4, 2.6, 3.4)); som(dim, "sino", chao, 1.6, .6);
  const l = Array.from({ length: 9 }, (_, i) => { const e = tenta(() => dim.spawnEntity("nja:estilhaco", topo)); return e && { e, a: i * 2 * Math.PI / 9 }; }).filter(Boolean);
  repete(40, 2, (i) => { const u = i / 40, q = 3.2 * (1 - u * .72), y = .4 + u * 3; for (const x of l) { const a = x.a + i * (.09 + u * .2); tenta(() => x.e.teleport({ x: chao.x + Math.cos(a) * q, y: chao.y + y, z: chao.z + Math.sin(a) * q })); } if (i % 4 === 0) { som(dim, "estilhaco", topo, .8, .8 + u); part(dim, "brilho", V.add(topo, { x: 0, y: y - 1, z: 0 }), f.a1, { n: 12, r: 2.4, v: .8 }); } }, () => { for (const x of l) tenta(() => x.e.remove()); });
  let bal; const ceu = V.add(chao, { x: 0, y: H, z: 0 });
  depois(84, () => { tenta(() => world.setTimeOfDay(18000)); const pil = fx(dim, "pilar", f.cor, topo, { tam: 1, giro: 200, vida: 90 }); depois(1, () => pil.tam(5)); estouro(dim, topo, f, 6, true); som(dim, "explosao", chao, 2, .8); treme(dim, chao, 60, 1, 1); flash(p, f.a1, .08, .1, .8); cam(p, V.add(chao, { x: 0, y: H * .75, z: 0 }), yaw, 15, -H * .55, 2.4); });
  depois(120, () => { bal = tenta(() => dim.spawnEntity("nja:baleia", V.add(ceu, { x: 30, y: 2, z: 0 }), { initialRotation: 0 })); som(dim, "baleia", p.location, 3); repete(75, 1, (i) => { const u = i / 75, a = u * Math.PI * 1.5, q = 30 * (1 - u) + 12; if (!vivo(bal)) return false; const l0 = { x: ceu.x + Math.cos(a) * q, y: ceu.y + 4 - u * (H * .55), z: ceu.z + Math.sin(a) * q }, prox = { x: ceu.x + Math.cos(a + .12) * q, y: l0.y, z: ceu.z + Math.sin(a + .12) * q }; bal.teleport(l0, { facingLocation: prox }); if (i % 3 === 0) part(dim, "brilho", l0, i % 2 ? f.a1 : f.a2, { n: 14, r: 7, v: 1 }); }, () => { if (vivo(bal)) { const c = V.add(chao, V.add({ x: 0, y: H * .42, z: 0 }, d, 12)); repete(26, 1, (i) => bal.teleport(V.mix(bal.location, c, .14), { facingLocation: p.location })); } }); });
  depois(150, () => cam(p, V.add(ceu, { x: 0, y: -4, z: 0 }), yaw + 40, 26, -12, 2.6)); depois(204, () => cam(p, V.add(chao, V.add({ x: 0, y: H * .42, z: 0 }, d, 10)), yaw + 8, 24, -H * .3, 1.6, EasingType.OutCubic));
  depois(232, () => { som(dim, "baleia", p.location, 2.4, 1.2); titulo(p, "§l§bCethyr", "§o§fBaleia das Auroras. Um pedido. Qualquer um.", 50); });
  depois(290, async () => {
    let r; try { r = await aoPedir(); } catch { r = undefined; }
    if (!vivo(p)) { tenta(() => cap.remove()); tenta(() => bal?.remove()); return; }
    som(dim, "baleia", p.location, 2.6, .9); titulo(p, r ? "§l§bFeito." : "§7Outro dia, então.", r ? "§f" + r : "§7A cápsula devolveu os estilhaços.", 40); flash(p, f.a1, .3, .3, 1); cam(p, V.add(ceu, { x: 0, y: 2, z: 0 }), yaw - 30, 22, -14, 2.4);
    repete(70, 1, (i) => { if (!vivo(bal)) return false; const u = i / 70, a = u * 7, l0 = V.add(ceu, { x: Math.cos(a) * 10 * (1 - u), y: -H * .5 + u * (H * .5 + 8), z: Math.sin(a) * 10 * (1 - u) }); bal.teleport(l0, { facingLocation: V.add(l0, { x: -Math.sin(a), y: 0, z: Math.cos(a) }) }); if (i % 2 === 0) part(dim, "brilho", l0, i % 4 ? f.a1 : f.a2, { n: 18, r: 5, v: 1.5 }); }, () => { if (vivo(bal)) { const l0 = bal.location; som(dim, "sino", p.location, 1.5, 1.3); for (let k = 0; k < 6; k++) part(dim, "brilho", l0, k % 2 ? f.a1 : f.a2, { n: 40, r: 9, v: 4 }); estouro(dim, l0, f, 14, true); bal.remove(); } tenta(() => part(dim, "sumir", topo, f.a1, { n: 40, r: 1, v: 3 })); tenta(() => cap.remove()); if (!["amanhecer", "noite"].includes(r)) tenta(() => world.setTimeOfDay(hora)); depois(24, () => solta(p)); });
  });
}
