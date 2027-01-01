// O que várias frutas repetem: transformar, despertar, ligar voo, parede de bloco e braço que estica.
import { system } from "@minecraft/server";
import { J, roda, agora, aviso, sobe, soma, cada, jogadores } from "../nucleo/base.js";
import { veste, despe, cabe, FORMAS } from "../nucleo/formas.js";
import { decola, pousa } from "../nucleo/voo.js";
import { cena } from "../nucleo/cenas.js";
import { MODULOS } from "../nucleo/golpes.js";
import { ativa, ouvintes } from "../nucleo/dano.js";
export const ar = (b) => b.isAir || /short_grass|tall_grass|fern|snow_layer/.test(b.typeId);
export const agua = (b) => /^minecraft:(flowing_)?water$/.test(b.typeId);
export const natural = (b) => /grass_block|dirt|podzol|mycelium|^minecraft:(stone|sand|red_sand|gravel|andesite|diorite|granite|deepslate|snow|sandstone|netherrack|tuff|calcite|moss_block)$/.test(b.typeId);
/** liga a forma; se já está nela, desliga */
export function transforma(p, c, id, aoVestir) {
  const j = c.j; if (j.forma?.id === id) { despe(p); return { semXp: true }; } if (j.desp) { aviso(p, "§eVocê já está desperto"); return false; } if (!veste(p, id)) return false;
  c.estouro(sobe(p.location, 1), 2.4); c.peca("anel", p.location, { escala: 3.2, vida: 0.9 }); aoVestir?.(); aviso(p, `§a${FORMAS[id].nome}${FORMAS[id].voa ? " §7· pulo duplo voa" : ""}`);
}
/** despertar: cena, troca de corpo no meio dela e 90 s de poder */
export function desperta(p, c, id, titulo, sub, entrada, k = 1) {
  const j = c.j; if (!cabe(p)) { aviso(p, "§cAbra um espaço no inventário para guardar o peitoral"); return false; } if (j.forma) despe(p, true); const d = cena(p, titulo, sub, c.cor, k), t = d ? 26 : 4; j.desp = { id, ate: agora() + 1800 + d };
  c.part("suga", sobe(p.location, 1), 16, 3); c.depois(t, () => { if (!j.desp) return; if (!veste(p, id, true)) { j.desp = null; return; } const l = p.location; c.estouro(sobe(l, 1), 4); c.peca("anel", l, { escala: 9, vida: 1.2 }); c.treme(l, 0.9, 0.7); entrada?.(l); });
}
export function voo(p, c, v) { if (c.j.voo) { pousa(p); return { semXp: true }; } return decola(p, v) ? { semXp: true } : false; }
/** parede de bloco temporário em arco (graus) na frente, ou em volta com 360 */
export function parede(c, tipo, raio, graus, alt, seg) { const b = Math.atan2(c.frente.z, c.frente.x), n = Math.ceil(graus / 360 * 2 * Math.PI * raio * 1.3); for (let i = 0; i <= n; i++) { const a = b + (i / n - 0.5) * graus * Math.PI / 180, q = { x: c.pes.x + Math.cos(a) * raio, y: c.pes.y, z: c.pes.z + Math.sin(a) * raio }, ch = c.chao(q, 2, 3); c.depois(1 + i % 5, () => { for (let y = 0; y < alt; y++) c.temp(sobe(ch, y), tipo, seg, ar); }); } }
/** braço que estica até `n` blocos e volta */
export function braco(c, n, dir, escala, cor, bate, lado = 0) {
  const de = soma(sobe(c.p.location, 1.25), { x: -c.frente.z, y: 0, z: c.frente.x }, lado), e = c.peca("braco", de, { dir, escala, comp: 0.3, vida: 0.75, cor }); let feito = false;
  c.durante(12, 1, (i) => { const k = i < 4 ? (i + 1) / 4 : i < 6 ? 1 : 1 - (i - 5) / 6; c.leva(e, soma(sobe(c.p.location, 1.25), { x: -c.frente.z, y: 0, z: c.frente.x }, lado)); c.ajusta(e, "comp", Math.max(0.2, n * k / escala)); if (i === 3 && !feito) { feito = true; bate?.(soma(de, dir, n)); } });
}
/** sorteia um ponto no disco */
export const disco = (pos, raio) => { const a = Math.random() * Math.PI * 2, q = Math.sqrt(Math.random()) * raio; return { x: pos.x + Math.cos(a) * q, y: pos.y, z: pos.z + Math.sin(a) * q }; };
export const roda_ = (pos, raio, n, f) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; f({ x: pos.x + Math.cos(a) * raio, y: pos.y, z: pos.z + Math.sin(a) * raio }, i, { x: Math.cos(a), y: 0, z: Math.sin(a) }); } };
// batida de 10 em 10 ticks de cada fruta, fim do despertar e soco com efeito
cada(10, "frutas", (t) => { for (const p of jogadores()) { const j = J(p), m = MODULOS[j.d.f]; if (j.desp && (t > j.desp.ate || !ativa(p) || !j.forma && t > j.desp.ate - 1760)) { j.desp = null; if (j.forma) despe(p); } if (m?.tick && ativa(p) && !(j.cena > t)) roda("tick " + j.d.f, () => m.tick(p, j, t)); } });
ouvintes.melee.push((p, e) => { const j = J(p), m = MODULOS[j.d.f]; if (m?.soco && ativa(p)) system.run(() => roda("soco " + j.d.f, () => { const t = agora(); if (t - (j.socoT ?? 0) < 8 || !p.isValid || !e.isValid) return; j.socoT = t; m.soco(p, e, j); })); });
