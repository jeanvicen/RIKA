// Diane, a Serpente da Inveja: gigante de verdade, Creation (a terra obedece) e o martelo Gideon.
import { N, tentar, cada, agora, est, aviso, ef, norma, menos, peito, chao, ladoDe, treme, jogadores } from "../../nucleo/base.js";
import { part, som, peca, mexe, apaga, gesto, COR } from "../../nucleo/efeitos.js";
import { mira, emVolta, empurra, prende, solta, atira, depois, vivo, portao, miravel } from "../../nucleo/combate.js";
import { criaKit } from "../../nucleo/kit.js";
import { cratera, destrocos } from "../../nucleo/estrago.js";
import { impacto, corre, noChao, estoura } from "../../nucleo/golpes.js";
import { muda, normal, degrau, gigante, escala, senta, sentado, trocaCamera, cameraLigada, COLOSSO, CHEIO, MEDIO } from "../../nucleo/gigante.js";

const T = COR.terra[0], I = (n) => "textures/nj7p/itens/" + n, g = (p) => Math.min(2.4, Math.sqrt(escala(p)));         // golpe cresce com o corpo
const mao_ = (p) => { const L = ladoDe(p), l = p.location, e = escala(p); return { x: l.x + (L.fx * 0.7 + L.dx * 0.4) * e, y: l.y + 1.25 * e, z: l.z + (L.fz * 0.7 + L.dz * 0.4) * e }; };
const D = criaKit({
  id: "diane", nome: "Diane", cor: "terra", circulo: "terra", vestes: [N + "diane", N + "diane_danca"], vesteNome: "§6Laços da Diane", titulo: "§6Diane", subtitulo: "§7Serpente da Inveja — a raça dos gigantes",
  ensina: ["§6[Diane] §fOs laços e o martelo Gideon agora são teus e não se perdem.", "§7Agachar 2x sem o Gideon: ficar gigante, sentar, dança e poderes.", "§7Gideon na mão: agachar 2x escolhe o poder, usar solta."],
  arma: { id: N + "gideon", nome: "§6Martelo Gideon" }, roupas: [["diane", "Traje de Gigante"], ["diane_taverna", "Uniforme do Chapéu de Javali"]], energia: { nome: "Força da terra", max: 100, regen: 6, cor: "§6" },
  forca: (p) => (gigante(p) ? 1.35 + degrau(p) * 0.03 : 1) * (D.qual(p) === 1 ? 1.5 : 1),
  formas: [{ id: "danca", nome: "Dança do Drole", desc: "Poder da terra ×1,5 por 40s", qual: 1, dura: 40, cd: 60, gesto: "danca_drole", espera: 34, entra(p) { ef(p, "regeneration", 200, 1); for (let i = 0; i < 6; i++) { const a = i * 1.047, l = p.location, q = chao(p.dimension, { x: l.x + Math.cos(a) * 4, y: l.y, z: l.z + Math.sin(a) * 4 }, 6, 4); if (q) peca(p.dimension, "espinhos", q, { escala: 0.5, vida: 2, cor: T }); } } }],
  topo: (p) => `Tamanho: §6${escala(p).toFixed(2).replace(/\.?0+$/, "")}x§r`,
  extras: (p) => [
    ...(degrau(p) !== COLOSSO ? [{ t: "§lFicar colossal (8x)§r\n§814 blocos de altura", i: I("diane_colosso"), f: () => { muda(p, COLOSSO); } }] : []),
    ...(degrau(p) !== CHEIO ? [{ t: "§lFicar gigante (5x)§r\n§89 blocos de altura", i: I("diane_gigante"), f: () => { muda(p, CHEIO); } }] : []),
    ...(degrau(p) !== MEDIO ? [{ t: "§lTamanho médio (3x)§r\n§85 blocos e meio de altura", i: I("diane_medio"), f: () => { muda(p, MEDIO); } }] : []),
    ...(degrau(p) ? [{ t: "§lVoltar ao tamanho normal§r\n§8Encolhe com a magia da Merlin", i: I("diane_normal"), f: () => { muda(p, 0, "roxo"); } }, { t: `§lCâmera de gigante: ${cameraLigada(p) ? "§2ligada" : "§4desligada"}§r\n§8Afasta a visão para caber o corpo`, i: I("m_telepatia"), f: () => { aviso(p, trocaCamera(p) ? "§aCâmera de gigante ligada" : "§7Câmera normal"); } }] : []),
    { t: `§l${sentado(p) ? "Levantar" : "Sentar"}§r\n§8Andar ou pular também levanta`, i: I("diane_senta"), f: () => senta(p) },
  ],
  passivo(p) { if (est(p).metal > agora()) { ef(p, "resistance", 20, 3); ef(p, "strength", 20, 2); ef(p, "slowness", 20, 0); part(p.dimension, "explode", peito(p), "luz", 3, 0.5 * escala(p)); } },
  aoTirar(p) { normal(p); larga(p, false); },
  poderes: {
    pisao: { nome: "Pisão de Gigante", desc: "Afunda o chão em volta", custo: 15, cd: 3, gesto: "pisao", f(p) { const k = g(p); depois(9, p, () => impacto(p, p.location, { raio: 3.5 * k, dano: D.dano(p, 5), cor: "terra", cratera: 2 * k, achata: 0.4, forca: 1.2 * k, sobe: 0.8 })); } },
    gladius: { nome: "Ground Gladius", desc: "Lâminas de pedra correm e empalam", custo: 22, cd: 5, gesto: "soco_baixo", f(p) {
      const k = g(p), d = p.dimension, ja = new Set(); som(d, "mob.warden.dig", p.location, 1.2, 0.7);
      depois(7, p, () => corre(p, { passos: 9, de: 2 * k, salto: 1.9 * k, ritmo: 2 }, (q, i) => { peca(d, "espinhos", q, { escala: (0.45 + i * 0.05) * k, vida: 2.6, cor: T, yaw: Math.random() * 360 }); part(d, "fumaca", q, "terra", 8, 1); part(d, "caco", q, "terra", 14, 1.8); som(d, "dig.stone", q, 1.3, 0.6); if (i % 2 === 0) cratera(d, q, 1.2 * k, { achata: 0.7, borda: ["minecraft:cobblestone"], poupa: p }); treme(p, 0.12, 0.12); for (const e of emVolta(p, q, 2.1 * k)) if (!ja.has(e.id)) { ja.add(e.id); D.fere(p, e, 8); empurra(e, 0, 0.01, 0.1, 0.95); } }));
    } },
    rush: { nome: "Rush Rock", desc: "Metralha de rochas arrancadas do chão", custo: 25, cd: 6, gesto: "ergue", f(p) {
      const k = g(p), d = p.dimension, m = mira(p, 40); som(d, "mob.warden.dig", p.location, 1.2, 1);
      for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283, l = p.location, de = { x: l.x + Math.cos(a) * 2.4 * k, y: l.y + (2 + Math.sin(i * 2) * 0.8) * k, z: l.z + Math.sin(a) * 2.4 * k }; part(d, "fumaca", { ...de, y: l.y }, "terra", 4, 0.6);
        atira(p, { tipo: "rocha", cor: "terra", corIdx: T, escala: 0.8 * k, de, dir: norma(menos(m.ponto, de)), vel: 1.3, alvo: m.alvo, gira: 0.14, vida: 50, espera: 9 + i * 3, raio: 0.8 * k, bate(e) { D.fere(p, e, 4); }, fim(q) { destrocos(d, q, 0.4 * k); cratera(d, q, 1.5 * k, { achata: 1, poupa: p }); estoura(d, q, "terra", 14, 1); som(d, "random.explode", q, 0.5, 1.3); } }); }
    } },
    whirl: { nome: "Sand Whirl", desc: "Redemoinho de areia que puxa e soterra", custo: 30, cd: 12, gesto: "danca", f(p) {
      const k = g(p), d = p.dimension, l = noChao(p, mira(p, 26)), t3 = peca(d, "tornado", l, { escala: 1.7 * k, vida: 6, cor: T }); peca(d, "rachadura", l, { escala: 2 * k, vida: 6, cor: 2 }); som(d, "mob.breeze.shoot", l, 1.3, 0.4);
      for (let t = 0; t < 24; t++) depois(1 + t * 5, p, () => { mexe(t3, l); part(d, "fumaca", { ...l, y: l.y + 1.5 }, "terra", 10, 2.4 * k); part(d, "caco", l, "terra", 8, 3); if (t % 4 === 0) { cratera(d, l, (1 + t * 0.12) * k, { achata: 0.4, borda: ["minecraft:sand"], poupa: p }); som(d, "dig.sand", l, 1.5, 0.5); } for (const e of emVolta(p, l, 7 * k)) { const w = menos(l, e.location); empurra(e, w.x - w.z * 0.7, w.z + w.x * 0.7, 0.5, 0.16); if (t % 3 === 0 && Math.hypot(w.x, w.z) < 3.5 * k) { D.fere(p, e, 2.5); ef(e, "blindness", 40); } } });
    } },
    double: { nome: "Double Hammer", desc: "Dois punhos de pedra esmagam o alvo", custo: 32, cd: 10, gesto: "aperta", f(p) {
      const k = g(p), d = p.dimension, m = mira(p, 30), l = noChao(p, m), y = p.getRotation().y, a = y * Math.PI / 180, dx = -Math.cos(a), dz = -Math.sin(a); som(d, "mob.warden.dig", l, 1.4, 0.6); part(d, "fumaca", l, "terra", 20, 2.5 * k); if (m.alvo) prende(m.alvo, 16);
      const ps = [1, -1].map((s) => ({ s, e: peca(d, "punho", { x: l.x + dx * s * 6 * k, y: l.y, z: l.z + dz * s * 6 * k }, { escala: 1.5 * k, vida: 1.5, cor: T, yaw: y + s * 90 }) }));
      for (let t = 0; t < 9; t++) depois(5 + t, p, () => { const r = (6 - t * t * 0.055 * 1.05) * k; for (const { s, e } of ps) { const q = { x: l.x + dx * s * r, y: l.y, z: l.z + dz * s * r }; mexe(e, q); part(d, "fumaca", q, "terra", 4, 0.8); } });
      depois(14, p, () => impacto(p, l, { raio: 5 * k, dano: D.dano(p, 13), cor: "terra", cratera: 3 * k, sobe: 0.9 }));
    } },
    catastrofe: { nome: "Mother Earth Catastrophe", desc: "Arranca uma montanha e deixa cair", custo: 60, cd: 28, gesto: "ergue_peso", f(p) {
      const k = g(p), d = p.dimension, l = noChao(p, mira(p, 38)), r = peca(d, "rocha", { ...l, y: l.y + 2 }, { escala: 6 * k, vida: 4, cor: T }); peca(d, "circulo", { ...l, y: l.y + 0.1 }, { escala: 3.4 * k, vida: 2.6, cor: 8 }); som(d, "mob.warden.dig", l, 2, 0.4); som(d, "ambient.weather.thunder", l, 1, 0.5);
      const topo = 16 + 3 * k; for (let t = 0; t < 44; t++) depois(1 + t, p, () => { const y = t < 32 ? 2 + topo * (1 - (1 - t / 32) ** 2) : 2 + topo * (1 - ((t - 32) / 12) ** 2); mexe(r, { ...l, y: l.y + y }, t * 4); if (t % 3 === 0) { part(d, "caco", { ...l, y: l.y + y }, "terra", 10, 3); part(d, "fumaca", { ...l, y: l.y + y - 1 }, "terra", 6, 2.4 * k); } if (t % 8 === 0) treme(p, 0.15, 0.4); if (t === 32) gesto(p, "soco_baixo"); });
      depois(45, p, () => { apaga(r); impacto(p, l, { raio: 8.5 * k, dano: D.dano(p, 24), cor: "terra", cratera: 6 * k, forca: 2, sobe: 0.9 }); destrocos(d, { ...l, y: l.y + 2 }, 2.6 * k); for (let i = 0; i < 5; i++) { const a = i * 1.257, q = { x: l.x + Math.cos(a) * 5 * k, y: l.y, z: l.z + Math.sin(a) * 5 * k }; destrocos(d, q, 1.2 * k); } });
    } },
    metal: { nome: "Heavy Metal", desc: "O corpo vira aço por 15 s", custo: 30, cd: 25, gesto: "guarda", f(p) { est(p).metal = agora() + 300; const d = p.dimension, c = peito(p); part(d, "clarao", c, "luz", 1, 3 * g(p)); part(d, "explode", c, "luz", 50, 1.5 * g(p)); som(d, "random.anvil_land", p.location, 1.2, 0.6); som(d, "item.trident.hit_ground", p.location, 1, 0.5); aviso(p, "§fHeavy Metal! §7Golpe quase não entra e nada te empurra"); est(p).quieto = agora() + 40; } },
    muralha: { nome: "Muralha de Creation", desc: "Ergue um paredão e joga pra frente", custo: 20, cd: 7, gesto: "ergue", f(p) {
      const k = g(p), d = p.dimension, L = ladoDe(p), y = p.getRotation().y, ps = [-1, 0, 1].map((o) => { const q = chao(d, { x: p.location.x + L.fx * 3 * k + L.dx * o * 2.6 * k, y: p.location.y, z: p.location.z + L.fz * 3 * k + L.dz * o * 2.6 * k }, 6, 4) ?? p.location; part(d, "fumaca", q, "terra", 10, 1.2); return { o, e: peca(d, "muro", q, { escala: 1.3 * k, vida: 3, cor: T, yaw: y }) }; }); som(d, "mob.warden.dig", p.location, 1.4, 0.6); est(p).muro = agora() + 24; const ja = new Set();
      for (let t = 0; t < 16; t++) depois(22 + t, p, () => { if (t === 0) { gesto(p, "soco_d"); som(d, "mace.smash_air", p.location, 1.2, 0.6); } for (const { o, e } of ps) { const r = (3 + t * 0.95) * k, q = { x: p.location.x + L.fx * r + L.dx * o * 2.6 * k, y: p.location.y, z: p.location.z + L.fz * r + L.dz * o * 2.6 * k }; mexe(e, q); part(d, "caco", q, "terra", 4, 1.4); if (t % 4 === 3) cratera(d, { ...q, y: q.y + 1.6 * k }, 1.8 * k, { achata: 1, poupa: p }); for (const v of emVolta(p, q, 2.2 * k)) if (!ja.has(v.id)) { ja.add(v.id); D.fere(p, v, 7); empurra(v, L.fx, L.fz, 2.2, 0.45); } if (t === 15) { destrocos(d, q, 1.1 * k); estoura(d, q, "terra", 20, 1.4); apaga(e); } } });
    } },
    agarra: { nome: "Agarrar e arremessar", desc: "Pega o alvo na mão; de novo, arremessa", custo: 8, cd: 1, gesto: null, f(p) {
      if (est(p).presa) { larga(p, true); return; } const m = mira(p, 5 + escala(p) * 2.4); if (!m.alvo || !miravel(p, m.alvo)) return "Mire em alguém por perto"; if (/dragon|wither$|warden/.test(m.alvo.typeId)) return "Esse não cabe na mão"; gesto(p, "agarra", 0.2, "nj7p_agarra"); est(p).presa = { e: m.alvo, ate: agora() + 160 }; som(p.dimension, "mob.irongolem.throw", p.location, 1, 0.7);
    } },
  },
});
function larga(p, joga) {
  const s = est(p), a = s.presa; if (!a) return; s.presa = undefined; gesto(p, joga ? "arremessa" : "conjura", 0.15, "nj7p_agarra"); if (!vivo(a.e)) return; solta(a.e);
  if (!joga) return; const v = p.getViewDirection(), d = p.dimension; som(d, "mob.irongolem.throw", p.location, 1.3, 0.5); let foi = false;
  depois(4, p, () => { if (!vivo(a.e)) return; tentar(() => a.e.applyKnockback({ x: v.x * 4.5, z: v.z * 4.5 }, 0.5 + v.y * 1.6)); for (let t = 4; t < 40; t++) depois(t, p, () => { if (foi || !vivo(a.e)) return; part(d, "fumaca", a.e.location, "terra", 3, 0.4); if (a.e.isOnGround || t === 39) { foi = true; impacto(p, a.e.location, { raio: 3.4, dano: D.dano(p, 9), cor: "terra", cratera: 2.2 }); } }); });
}
cada(1, () => { for (const p of jogadores()) { const a = est(p).presa; if (!a) continue; if (!vivo(a.e) || !vivo(p) || a.e.dimension.id !== p.dimension.id || agora() > a.ate || !D.ativo(p)) { larga(p, false); continue; } tentar(() => { a.e.teleport(mao_(p), { keepVelocity: false }); a.e.clearVelocity(); }); ef(a.e, "weakness", 10, 250); } });
// muralha em pé segura golpe de frente; agarrado não bate em quem segura
portao(({ vitima: p, agressor: a }) => p.typeId === "minecraft:player" && !!a && ((est(p).muro ?? 0) > agora() || est(p).presa?.e.id === a.id), 3);
export const poderes = D;
