// Mãos de player: quebrar, ponte, pilar, escada e túnel. O caminho normal é do jogo; isto só entra quando o mob empaca.
import { world } from "@minecraft/server";
import { NS, OBRAS_MAX, cfg, dif } from "./config.js";
import { agora, distH, mais, piso, som, tentar } from "./util.js";
import { solido, livre, podeQuebrar, tempoDe, reservado, reserva, libera } from "./blocos.js";
import { ACAO, acao } from "./corpo.js";

const obreiros = new Map();
export const obrasAtivas = () => obreiros.size;
const PEDRA = "minecraft:cobblestone";

/* As regras, em ordem. Devolve { tipo, pos } ou nada. Pura de propósito: recebe só um leitor de blocos. */
export function planeja(pos, alvo, bloco, temBloco) {
  const b = piso(pos), dx = alvo.x - pos.x, dz = alvo.z - pos.z, dy = alvo.y - pos.y, h = Math.hypot(dx, dz);
  const s = Math.abs(dx) >= Math.abs(dz) ? { x: Math.sign(dx), z: 0 } : { x: 0, z: Math.sign(dz) };
  const em = (x, y, z) => mais(b, x, y, z), ve = (p) => bloco(p), quebra = (p) => ({ tipo: "quebra", pos: p });
  const pe = em(s.x, 0, s.z), cabeca = em(s.x, 1, s.z), teto = em(0, 2, 0), chao = em(s.x, -1, s.z);

  if (dy > 1.5 && h < 2.6) return solido(ve(teto)) ? quebra(teto) : temBloco ? { tipo: "pilar", pos: b } : undefined;
  if (dy < -1.5 && h < 1.6) return solido(ve(em(0, -1, 0))) ? quebra(em(0, -1, 0)) : undefined;
  if (dy > 1.5 && solido(ve(pe))) {            // degrau na frente: abre espaço pra subir nele
    for (const p of [teto, cabeca, em(s.x, 2, s.z)]) if (solido(ve(p))) return quebra(p);
    return undefined;
  }
  if (solido(ve(cabeca))) return quebra(cabeca);
  if (solido(ve(pe))) return quebra(pe);
  if (dy < -1.5 && solido(ve(chao))) return quebra(chao);     // túnel descendo em escada
  if (!solido(ve(chao))) {
    const fundo = solido(ve(em(s.x, -2, s.z))) || solido(ve(em(s.x, -3, s.z)));
    if (!fundo || dy > -0.5) return temBloco && !solido(ve(chao)) ? { tipo: "ponte", pos: chao, passo: s } : undefined;
    return undefined;
  }
  if (dy > 1.5 && temBloco) return { tipo: "escada", pos: pe, passo: s };
  return undefined;
}

export function tentaObra(m, alvo) {
  if (m.obra || obreiros.size >= OBRAS_MAX || !cfg.destruicao || !world.gameRules.mobGriefing) return false;
  const dim = m.e.dimension, pos = m.e.location, v = m.e.getVelocity(); if (Math.abs(v.y) > 0.2) return false;
  const ve = (p) => tentar(() => dim.getBlock(p));
  let o = planeja(pos, alvo, ve, m.blocos > 0), b = o && ve(o.pos); if (!b) return false;
  /* na frente tem baú, obsidiana ou alguém já quebrando: abre o buraco do lado */
  const serve = () => b && (o.tipo !== "quebra" ? !reservado(o.pos) : !reservado(o.pos) && podeQuebrar(b));
  if (!serve() && o.tipo === "quebra") {
    const naX = Math.abs(alvo.x - pos.x) >= Math.abs(alvo.z - pos.z);
    for (const k of [1, -1, 2, -2]) {
      const q = naX ? mais(pos, 0, 0, k) : mais(pos, k, 0, 0); if (!livre(ve(piso(q)))) continue;
      const a2 = naX ? { ...alvo, z: q.z } : { ...alvo, x: q.x }, o2 = planeja(q, a2, ve, false); if (o2?.tipo !== "quebra") continue;
      o = o2; b = ve(o.pos); if (serve()) break;
    }
  }
  if (!serve()) return false;
  let dura = 8;
  if (o.tipo === "quebra") dura = Math.round(tempoDe(b, m.papel) * dif().obra);
  else if (!livre(b) && !b.isLiquid) return false;
  else if (m.papel !== "engenheiro" && o.tipo === "ponte" && Math.random() < 0.4) return false;     // só o engenheiro é confiável em ponte
  m.obra = { ...o, fim: agora() + dura, bate: 0, base: pos.y }; obreiros.set(m.id, m); reserva(o.pos, m.id);
  acao(m, o.tipo === "quebra" ? ACAO.minerar : ACAO.construir);
  tentar(() => m.e.lookAt(mais(o.pos, 0.5, 0.5, 0.5)));
  if (o.tipo === "pilar") { const c = mais(o.pos, 0.5, 0, 0.5); m.e.tryTeleport({ ...c, y: pos.y }); m.e.clearVelocity(); m.e.applyImpulse({ x: 0, y: 0.46, z: 0 }); m.obra.fim = agora() + 5; }
  return true;
}

export function larga(m) { if (!m.obra) return; libera(m.obra.pos); m.obra = null; m.parado = 0; obreiros.delete(m.id); acao(m, ACAO.nada); }

export function tocaObras() {
  for (const m of obreiros.values()) {
    if (!m.e.isValid) { libera(m.obra.pos); m.obra = null; obreiros.delete(m.id); continue; }
    tentar(() => {
      const o = m.obra, dim = m.e.dimension, p = m.e.location, t = agora();
      if (o.tipo !== "pilar" && distH(p, mais(o.pos, 0.5, 0, 0.5)) > 3.2) return larga(m);      // foi empurrado pra longe
      if (o.tipo === "quebra" && t >= o.bate) { o.bate = t + 6; som(dim, NS + "picareta", mais(o.pos, 0.5, 0.5, 0.5), 0.7, 0.9 + Math.random() * 0.2); }
      if (t < o.fim) return;
      const b = dim.getBlock(o.pos);
      if (b) {
        if (o.tipo === "quebra") { if (podeQuebrar(b)) { dim.runCommand(`setblock ${o.pos.x} ${o.pos.y} ${o.pos.z} air destroy`); m.blocos = Math.min(64, m.blocos + 1); } }
        else if (m.blocos > 0 && !solido(b)) {
          const poe = () => { b.setType(PEDRA); m.blocos--; som(dim, "dig.stone", o.pos, 0.8, 0.8); };
          if (o.tipo === "pilar") {
            const topo = { x: o.pos.x + 0.5, y: o.pos.y + 1, z: o.pos.z + 0.5 };
            if (p.y >= topo.y - 0.05 || m.e.tryTeleport(topo, { checkForBlocks: true })) { poe(); m.e.tryTeleport(topo); m.e.clearVelocity(); }
          } else { poe(); const v = o.passo; if (v) m.e.applyImpulse({ x: v.x * 0.18, y: o.tipo === "escada" ? 0.3 : 0, z: v.z * 0.18 }); }
        }
      }
      larga(m);
    }, undefined, "obra");
    if (m.obra && agora() > m.obra.fim + 60) larga(m);
  }
}
