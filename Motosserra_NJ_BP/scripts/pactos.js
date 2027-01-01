// Pactos com criaturas do folclore brasileiro. Cada uma cobra um preço diferente.
import { system } from "@minecraft/server";
import { st, agora, ocupa, ocupado, quando, seiva, criativo, P, som, treme, tremeTodos, anima, visual, fere, lanca, alvos, racha, olhar, frente, acima, soma, dist, filme, camera, vivo } from "./base.js";
import { furia, avisa } from "./forma.js";
const poeira = (p, l, r = 1) => P(p.dimension, "lasca", l, "poeira", 16, r);
export const PACTOS = {
  boitata: { nome: "Boitatá", lenda: "Cobra de fogo que guarda os campos", dica: "Serpente em chamas dá a volta em você e queima em volta", preco: { vida: 6 }, recarga: 400, cena: 50, faz(p) {
    const l = p.location, v = visual(p.dimension, "boitata", l, p.getRotation().y, 84); som(p.dimension, "boitata", l); P(p.dimension, "onda", l, "brasa", 1, 7);
    for (let t = 4; t < 78; t += 2) quando(p, t, () => { if (v?.isValid) v.teleport(p.location); const a = -t * 12, q = acima(soma(p.location, frente(a), 2.6), .8 + Math.sin(t / 84 * Math.PI) * 1.2); P(p.dimension, "brilho", q, "brasa", 5, .6); if (t % 12 === 4) { for (const e of alvos(p, p.location, 6.5)) { fere(p, e, 7, { empurra: .5, seiva: 1 }); e.setOnFire(5, true); } tremeTodos(p.dimension, p.location, 8, .15, .2); } });
  } },
  mapinguari: { nome: "Mapinguari", lenda: "Gigante peludo da Amazônia, com a boca na barriga", dica: "Surge e esmaga tudo na sua frente", preco: { seiva: 30 }, recarga: 360, cena: 48, faz(p) {
    const l = soma(p.location, olhar(p), 3.2), c = soma(p.location, olhar(p), 6.4), v = visual(p.dimension, "mapinguari", l, p.getRotation().y, 68); void v; som(p.dimension, "mapinguari", l); poeira(p, l, 1.6); tremeTodos(p.dimension, l, 12, .3, .8);
    quando(p, 26, () => { P(p.dimension, "onda", acima(c, .1), "poeira", 1, 7); P(p.dimension, "onda", acima(c, .15), "rubi", 1, 4.5); poeira(p, acima(c, .3), 2); P(p.dimension, "fumo", c, "poeira", 14, 2); tremeTodos(p.dimension, c, 20, 1.1, .6); for (const e of alvos(p, c, 5.5)) fere(p, e, 24, { empurra: 1.1, sobe: .6, de: l }); racha(p, c, 3, 40); });
  } },
  curupira: { nome: "Curupira", lenda: "Guardião da mata, de pés virados para trás", dica: "Assobia: inimigos ficam tontos e voam para longe", preco: { seiva: 15 }, recarga: 300, cena: 46, faz(p) {
    const l = soma(p.location, frente(p.getRotation().y + 40), 2); visual(p.dimension, "curupira", l, p.getRotation().y, 64); P(p.dimension, "brilho", acima(l, 1), "mata", 16, .8);
    quando(p, 22, () => som(p.dimension, "curupira", l)); for (const [i, t] of [24, 32, 40].entries()) quando(p, t, () => { P(p.dimension, "onda", acima(l, .8), "mata", 1, 6 + i * 2); for (const e of alvos(p, p.location, 9, 16)) { if (!i) fere(p, e, 6, { empurra: 0 }); for (const [n, a] of [["slowness", 2], ["weakness", 1], ["nausea", 0]]) e.addEffect(n, 140, { amplifier: a }); lanca(e, e.location.x - p.location.x, e.location.z - p.location.z, 1, .25); } });
  } },
  iara: { nome: "Iara", lenda: "Canta nas águas e atrai quem ouve", dica: "Redemoinho puxa os inimigos e cura você", preco: {}, recarga: 1200, cena: 60, faz(p) {
    const c = soma(p.location, olhar(p), 4); visual(p.dimension, "iara", c, p.getRotation().y + 180, 92); som(p.dimension, "iara", c);
    for (let t = 8; t < 84; t += 4) quando(p, t, () => { const a = t * 27; P(p.dimension, "brilho", acima(soma(c, frente(a), 3.4 - t * .03), .5), "agua", 6, .5); if (t % 8 === 0) for (const e of alvos(p, c, 9, 14)) { const d = dist(e.location, c); if (d > 1.6) lanca(e, c.x - e.location.x, c.z - e.location.z, .35 + d * .06, .05); } if (t % 20 === 8) { P(p.dimension, "onda", acima(c, .1), "agua", 1, 6); const h = p.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 3)); P(p.dimension, "brilho", acima(p.location, 1), "agua", 8, .5); } });
    quando(p, 86, () => { som(p.dimension, "impacto", c, .8, 1.3); P(p.dimension, "onda", c, "agua", 1, 8); for (const e of alvos(p, c, 5)) fere(p, e, 14, { empurra: .4, sobe: .9, de: c }); });
  } },
  maedoouro: { nome: "Mãe-do-Ouro", lenda: "Bola de fogo que mostra onde há ouro", dica: "Meteoro dourado onde você mira", preco: { vida: 8 }, recarga: 500, cena: 40, faz(p) {
    const b = p.getBlockFromViewDirection({ maxDistance: 32, includePassableBlocks: false }), fim = b ? acima(b.block.location, 1) : soma(p.location, olhar(p), 14), o = soma(acima(fim, 17), olhar(p), -11), v = visual(p.dimension, "maedoouro", o, p.getRotation().y, 40); som(p.dimension, "ouro", fim); P(p.dimension, "onda", acima(fim, .1), "ouro", 1, 5);
    for (let t = 1; t <= 26; t++) quando(p, t, () => { const k = (t / 26) ** 1.7, q = { x: o.x + (fim.x - o.x) * k, y: o.y + (fim.y - o.y) * k, z: o.z + (fim.z - o.z) * k }; if (v?.isValid) v.teleport(q); if (t % 2) P(p.dimension, "brilho", q, "ouro", 7, .7); });
    quando(p, 27, () => { if (v?.isValid) v.remove(); som(p.dimension, "impacto", fim); P(p.dimension, "clarao", acima(fim, 1), "ouro", 1, 4.5); P(p.dimension, "onda", acima(fim, .1), "ouro", 1, 8); P(p.dimension, "fagulha", fim, "ouro", 24, 1); poeira(p, fim, 1.5); tremeTodos(p.dimension, fim, 24, 1.2, .6); for (const e of alvos(p, fim, 6.5)) { fere(p, e, 28, { empurra: 1.3, sobe: .6, de: fim }); e.setOnFire(4, true); } racha(p, fim, 3, 40); });
  } },
  saci: { nome: "Saci", lenda: "Vive no redemoinho de vento", dica: "Redemoinho te leva para a frente e levanta quem estiver no caminho", preco: { seiva: 10 }, recarga: 200, cena: 0, faz(p) {
    const v = visual(p.dimension, "saci", p.location, 0, 38), ja = new Map(); som(p.dimension, "saci", p.location); st(p).semQueda = agora() + 80;
    for (let t = 6; t < 36; t++) quando(p, t, () => { const d = olhar(p); if (t % 3 === 0) p.applyKnockback({ x: d.x * 1.35, z: d.z * 1.35 }, t < 12 ? .3 : .06); if (v?.isValid) v.teleport(p.location); if (t % 2) P(p.dimension, "fumo", p.location, "vento", 4, .9); if (t % 3 === 0) for (const e of alvos(p, p.location, 3.4, 8)) { if ((ja.get(e.id) ?? -99) > t - 11) continue; ja.set(e.id, t); fere(p, e, 7, { empurra: .5, sobe: .95 }); } });
  } },
};
export const preco = (x) => x.preco.vida ? `${x.preco.vida / 2} corações` : x.preco.seiva ? `${x.preco.seiva} de seiva` : `recarga de ${x.recarga / 20}s`;
export function invoca(p, k) {
  const s = st(p), x = PACTOS[k], t = agora(), D = p.dimension; if (!x) return false; if (!s.forma) { avisa(p, "§eLigue o motor antes de chamar um pacto"); return false; } if (ocupado(p)) return false;
  const falta = (s.espera[k] ?? 0) - t; if (falta > 0) { avisa(p, `§7${x.nome} volta em ${Math.ceil(falta / 20)}s`); return false; }
  if (!criativo(p)) {
    const h = p.getComponent("minecraft:health"); if (x.preco.vida) { if (h.currentValue <= x.preco.vida + 1) { avisa(p, `§c${x.nome} cobra ${preco(x)}: você não aguenta`); return false; } h.setCurrentValue(h.currentValue - x.preco.vida); }
    if (x.preco.seiva) { if (s.d.seiva < x.preco.seiva) { avisa(p, `§c${x.nome} cobra ${preco(x)}`); return false; } seiva(p, -x.preco.seiva); }
  }
  s.espera[k] = t + (criativo(p) ? 60 : x.recarga); const c = x.cena && !s.d.pula ? x.cena : 0; ocupa(p, x.cena ? 44 : 12); furia(p, 60); anima(p, "pacto"); som(D, "acelera", p.location, .8, .8);
  // mão para o alto, mão no chão no tick 14: é aí que a criatura aparece
  if (c) filme(p, c + 14, [[1, () => camera(p, 30, 2.6, 1, .35, 1.5)], [14, () => camera(p, 150, 7.5, 3.6, .5, 1.6)], [34, () => camera(p, 196, 8.5, 4.4, 1.2, 1.4)]], undefined, { some: true });
  p.onScreenDisplay.setTitle(`§6${x.nome}`, { fadeInDuration: 3, stayDuration: 26, fadeOutDuration: 10, subtitle: `§7Preço: ${preco(x)}` });
  quando(p, 14, () => { const l = acima(p.location, .1); P(D, "onda", l, "rubi", 1, 4); P(D, "fagulha", l, "brasa", 14, .5); som(D, "impacto", l, .7, 1.2); treme(p, .5, .3); x.faz(p); });
  return true;
}
