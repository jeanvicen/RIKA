// Duelo: quando duas lâminas chegam juntas elas se encontram, e ninguém leva o golpe.
import { world, system } from "@minecraft/server";
import { N, est, tentar, mao, fx, som, soma, sub, norm, dist, acima, peito, tremer, paraLonge, linha, aviso, sorte } from "./nucleo.js";
import { acao } from "./passos.js";
import { TOM } from "./forja.js";
const ultimo = new Map(), LAMINA = /katana_|espada_|sword|lamina|adaga|foice/;
const armado = (e) => (e.typeId === N + "oni" ? Number(e.getProperty(N + "arma")) > 0 : e.typeId === "minecraft:player" && LAMINA.test(mao(e)?.typeId ?? ""));
world.beforeEvents.entityHurt.subscribe((ev) => { const v = ev.hurtEntity, a = ev.damageSource.damagingEntity; if (ev.cancel || ev.damageSource.cause !== "entityAttack" || !a?.isValid || a.id === v.id || ev.damage >= 200) return; tentar(() => {
  if (!armado(a) || !armado(v)) return; const t = system.currentTick, volta = ultimo.get(v.id + ">" + a.id) ?? -99, aqui = a.id + ">" + v.id, cd = ultimo.get("x" + aqui) ?? -99; ultimo.set(aqui, t); if (ultimo.size > 200) for (const [k, x] of ultimo) if (t - x > 200) ultimo.delete(k); if (t - volta > 7 || t - cd < 30 || dist(a.location, v.location) > 7 || Math.random() > 0.45) return;
  ev.cancel = true; ultimo.set("x" + aqui, t); ultimo.set("x" + v.id + ">" + a.id, t); system.run(() => tentar(() => faisca(a, v), "lâminas")); }, "duelo"); });
function faisca(a, v) {
  if (!a.isValid || !v.isValid) return; const d = a.dimension, m = soma(peito(a), sub(peito(v), peito(a)), 0.5), c = [a, v].map((e) => TOM[est(e).classe]?.tt ?? (e.typeId === N + "oni" ? "carmesim" : "rosa")); fx(d, "clarao_" + c[0], m); fx(d, "fagulha_" + c[1], m); fx(d, "sopro_" + c[1], m); for (let i = 0; i < 6; i++) { const w = norm({ x: sorte(-1, 1), y: sorte(-0.2, 1), z: sorte(-1, 1) }); linha(d, m, soma(m, w, sorte(0.8, 1.8)), "fagulha_" + c[i % 2], 0.5); }
  som(d, "random.anvil_land", m, 1.6, 0.9); som(d, "item.trident.hit", m, 1.9, 1); paraLonge(a, v.location, 0.7, 0.12); paraLonge(v, a.location, 0.7, 0.12); for (const e of [a, v]) if (e.typeId === "minecraft:player") { const p = /** @type {any} */ (e); if (system.currentTick >= (est(p).acaoAte ?? 0)) acao(p, Math.random() < 0.5 ? "aparar1" : "aparar2"); tremer(p, 0.22, 0.2); aviso(p, "§f⚔ Lâminas travadas"); }
}
export { acima };
