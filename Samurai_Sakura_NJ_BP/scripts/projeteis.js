// Tudo que voa sozinho: lâminas de pétala, flores e meteoros. Um laço só cuida de todos.
import { system } from "@minecraft/server";
import { visual, remover, apontar, soma, sub, norm, tam, dist, peito, inimigos, ferir, fx, tentar, vazio, bloco, som, paraLonge } from "./nucleo.js";

/** @type {any[]} */
const voando = [];
const TETO = 90;
/** o: {de, dir, alvo, vel, dano, raio, vida, escala, modelo, trilha, curva, fura, atravessa, ao(e), fim(v)} */
export function atirar(p, o) {
  if (voando.length > TETO) return;
  const dir = norm(o.dir ?? sub(o.alvo?.isValid ? peito(o.alvo) : p.getHeadLocation(), o.de)), m = o.modelo ?? "petala_lamina";
  const e = visual(p.dimension, m, o.de, 0, { escala: o.escala ?? 1, dir }); if (!e) return;
  const q = { p, e, v: { ...o.de }, vel: 1.1, dano: 8, raio: 1.4, vida: 50, trilha: "petala", curva: 0.22, pegos: new Set(), dim: p.dimension, ...o, dir }; voando.push(q); return q;
}
function acabar(i, q, bateu) { voando.splice(i, 1); remover(q.e); if (q.fim) tentar(() => q.fim(q.v, bateu), "fim do projétil"); else fx(q.dim, "petalas", q.v); }
/** anda de meio em meio bloco: tiro rápido não pode pular um chão fino. devolve onde encostou */
function parede(q, de) { const n = Math.ceil(q.vel * 2); let livre = de; for (let k = 1; k <= n; k++) { const v = soma(de, q.dir, (q.vel * k) / n); if (!vazio(bloco(q.dim, v))) return livre; livre = v; } }
system.runInterval(() => {
  for (let i = voando.length - 1; i >= 0; i--) { const q = voando[i]; tentar(() => {
    if (!q.p.isValid || !q.e.isValid || q.vida-- <= 0) return acabar(i, q, false);
    if (q.alvo?.isValid) q.dir = norm(soma(q.dir, norm(sub(peito(q.alvo), q.v)), q.curva));
    if (q.cai) q.dir = norm({ ...q.dir, y: q.dir.y - q.cai });
    const antes = { ...q.v }; q.v = soma(q.v, q.dir, q.vel); apontar(q.e, q.v, q.dir); fx(q.dim, q.trilha, q.v);
    const meio = soma(antes, q.dir, q.vel / 2);
    for (const e of inimigos(q.p, meio, q.raio + q.vel / 2 + 0.6, q.dim)) { if (q.pegos.has(e.id) || dist(peito(e), meio) > q.raio + q.vel / 2 + 0.5) continue; q.pegos.add(e.id); if (q.dano) ferir(q.p, e, q.dano); if (q.joga) paraLonge(e, antes, q.joga, 0.3); if (q.ao) tentar(() => q.ao(e), "acerto"); if (!q.fura) return acabar(i, q, true); }
    const parou = !q.atravessa && parede(q, antes); if (parou) { q.v = parou; som(q.dim, "break.cherry_leaves", q.v, 1.3, 0.6); acabar(i, q, true); }
  }, "projétil"); }
}, 1);
export const emVolta = (v, i, n, r, alto) => { const a = (i / n) * 6.283; return { x: v.x + Math.cos(a) * r, y: v.y + alto, z: v.z + Math.sin(a) * r }; };
export { tam };
