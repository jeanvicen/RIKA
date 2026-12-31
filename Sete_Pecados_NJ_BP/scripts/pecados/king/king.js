// King, o Pecado da Preguiça: cachecol, asas e poderes do Rei das Fadas. O Chastiefol em si mora em chastiefol.js.
import { registrar, N, tentar, cada, agora, est, jogadores, cabeca, recarga, recarregar, segundos, aviso, fala, ef, ativo, treme, ladoDe, cabe, menos, tam, peito } from "../../nucleo/base.js";
import { part, som, peca, gesto, CIRCULO, COR } from "../../nucleo/efeitos.js";
import { fere, hostil, vida, vivo, mira, emVolta, depois } from "../../nucleo/combate.js";
import { impacto } from "../../nucleo/golpes.js";
import { veste } from "../../nucleo/itens.js";
import { daVoo } from "../../nucleo/voo.js";
import { menu } from "../../nucleo/painel.js";
import { ligada, alterna, chance } from "../../nucleo/esquiva.js";
import { CONTROL_ITEM, LANCA_LORE, T, abreMenu, defineJuntas, findMine, formas, hasControlItem, setMode, somaForma, soUma, temForma } from "./chastiefol.js";

const VESTES = [N + "cachecol", N + "cachecol_asas", N + "cachecol_rei"];
const ENERGIA = 180, MINIMO = 60, CANSA = 60;          // segundos: Asas do Rei cheias, o mínimo para despertar e a exaustão depois
const qual = (p) => VESTES.indexOf(cabeca(p)?.typeId);
const energia = (p) => (est(p).energia ??= p.getDynamicProperty(N + "king_energia") ?? ENERGIA);
defineJuntas((p) => (qual(p) === 2 ? 3 : 1));
daVoo((p) => (qual(p) === 2 ? { k: 0.95, corre: 1.9, cor: "ouro" } : qual(p) === 1 ? { k: 0.65, corre: 1.2, cor: "fada" } : undefined));

// ---------- transformações ----------
function asas(p, n) {
  if (qual(p) === n) return;
  if (n === 2) {
    if (recarga(p, "exausto")) return aviso(p, `§cExausto: descanse mais ${segundos(recarga(p, "exausto"))}s`);
    if (energia(p) < MINIMO) return aviso(p, `§cPoder do Rei em ${Math.floor(energia(p))}/${ENERGIA} — precisa de ${MINIMO}`);
  }
  const d = p.dimension, l = p.location, c = { ...l, y: l.y + 1.1 };
  if (n === 0) { veste(p, KING, 0); soUma(p); part(d, "folha", c, "fada", 30, 1.2); som(d, "mob.bat.takeoff", l, 0.7, 0.6); return aviso(p, "§7As asas se recolheram"); }
  const cor = n === 2 ? "ouro" : "fada";
  gesto(p, "desperta"); peca(d, "circulo", l, { escala: n === 2 ? 1.5 : 0.95, vida: 2.6, cor: n === 2 ? CIRCULO.relogio : CIRCULO.flor });
  part(d, "suga", c, cor, 40, 2.4); som(d, "beacon.activate", l, 1, 1.5);
  depois(9, p, () => {
    veste(p, KING, n); if (n === 1) soUma(p);
    part(d, "clarao", c, cor, 1, n === 2 ? 3.4 : 2.2); part(d, "explode", c, cor, n === 2 ? 60 : 34, 2); part(d, "folha", c, "fada", 44, 1.4); part(d, "anel", l, cor, 1, n === 2 ? 5 : 3); part(d, "onda", c, cor, 1, 2.6);
    som(d, "mob.enderdragon.flap", l, 0.8, 1.5); som(d, "random.levelup", l, 0.7, n === 2 ? 0.8 : 1.4); if (n === 2) { som(d, "item.trident.thunder", l, 0.7, 1.4); treme(p, 0.3, 0.4); }
    aviso(p, n === 2 ? "§6Asas do Rei! §7Pulo duplo voa, e até 3 formas juntas" : "§aAsas Nascentes! §7Pulo duplo para voar");
  });
}

cada(20, () => {
  for (const p of jogadores()) {
    const x = ativo(p); if (x?.id !== "king") { if (est(p).energia !== undefined && est(p).energia < ENERGIA) est(p).energia++; continue; }
    const s = est(p), rei = qual(p) === 2; let e = energia(p);
    if (rei) { e -= 1; ef(p, "strength", 50, 1); ef(p, "resistance", 50, 0); part(p.dimension, "sobe", p.location, "ouro", 3, 0.6); if (e === 30) aviso(p, "§eAs Asas do Rei apagam em 30s"); } else e = Math.min(ENERGIA, e + 1);
    if (rei && e <= 0) { e = 0; recarregar(p, "exausto", CANSA); veste(p, KING, 0); soUma(p); ef(p, "weakness", CANSA * 20, 0); ef(p, "slowness", CANSA * 20, 0); ef(p, "slow_falling", 120); som(p.dimension, "beacon.deactivate", p.location, 1, 0.8); part(p.dimension, "folha", { ...p.location, y: p.location.y + 1 }, "fada", 40, 1.2); fala(p, `§7As Asas do Rei se apagaram. O corpo cobra a conta por ${CANSA}s.`); }
    if (rei !== s.eraRei || agora() % 100 < 20) p.setDynamicProperty(N + "king_energia", e); s.energia = e; s.eraRei = rei;
  }
});

// ---------- habilidades ----------
/** Disaster: agrava o que já está errado. Quem está inteiro quase não sente; quem está ferido ou envenenado desaba */
function desastre(p) {
  if (recarga(p, "desastre")) return aviso(p, `§7Disaster volta em ${segundos(recarga(p, "desastre"))}s`);
  const d = p.dimension, m = mira(p, 20), centro = m.alvo ? m.alvo.location : p.location, al = emVolta(p, centro, 7); if (m.alvo && !al.some((e) => e.id === m.alvo.id)) al.push(m.alvo);
  if (!al.length) return aviso(p, "§7Ninguém ferido por perto para o Disaster agravar");
  recarregar(p, "desastre", 20); gesto(p, "ergue"); peca(d, "circulo", centro, { escala: 2.3, vida: 1.8, cor: CIRCULO.flor }); som(d, "mob.warden.heartbeat", centro, 1.4, 0.7); som(d, "mob.elderguardian.curse", centro, 0.5, 1.4);
  for (const e of al) {
    const h = vida(e), falta = h ? h.effectiveMax - h.currentValue : 0, ven = tentar(() => e.getEffect("poison"));
    fere(p, e, Math.min(e.typeId === "minecraft:player" ? 7 : 40, 2 + falta * 0.3));
    if (ven) ef(e, "wither", Math.min(200, ven.duration + 60), Math.min(3, ven.amplifier + 1)); else { ef(e, "poison", 120, 1); ef(e, "wither", 60, 0); }
    peca(d, "espinhos", e.location, { escala: 0.55, vida: 2, cor: COR.veneno[0], yaw: Math.random() * 360 }); peca(d, "rachadura", { ...e.location, y: e.location.y + 0.05 }, { escala: 1, vida: 3, cor: 3 }); const c = peito(e); part(d, "suga", c, "sangue", 16, 1.2); part(d, "fumaca", c, "veneno", 6, 0.6); part(d, "explode", c, "sangue", 14, 0.9);
  }
  treme(p, 0.2, 0.25); aviso(p, `§2Disaster §7agravou as feridas de ${al.length}`);
}
/** Telepatia: por 15 s, sente quem está perto e lê quem está na mira */
function telepatia(p) {
  if (recarga(p, "telepatia")) return aviso(p, `§7Telepatia volta em ${segundos(recarga(p, "telepatia"))}s`);
  recarregar(p, "telepatia", 25); est(p).telepatia = agora() + 300; gesto(p, "conjura"); som(p.dimension, "beacon.ambient", p.location, 1, 1.8); part(p.dimension, "onda", { ...p.location, y: p.location.y + 1.6 }, "fada", 1, 4); aviso(p, "§aTelepatia aberta");
}
const nomeDe = (e) => e.nameTag || e.typeId.replace(/^.*:/, "").replace(/_/g, " ");
cada(8, () => {
  for (const p of jogadores()) {
    if ((est(p).telepatia ?? 0) < agora()) continue;
    const d = p.dimension; let n = 0; for (const e of tentar(() => d.getEntities({ location: p.location, maxDistance: 24 }), [])) { if (!hostil(p, e) || ++n > 14) continue; tentar(() => p.spawnParticle("minecraft:endrod", { ...e.getHeadLocation(), y: e.getHeadLocation().y + 0.7 })); }
    const { alvo } = mira(p, 24); if (!alvo) { aviso(p, `§aTelepatia §7— ${n} mente${n === 1 ? "" : "s"} hostil por perto · ${segundos(est(p).telepatia - agora())}s`); continue; }
    const h = vida(alvo), quer = tentar(() => alvo.target); aviso(p, `§a${nomeDe(alvo)} §c${Math.ceil(h.currentValue)}/${h.effectiveMax} §7— ${quer?.id === p.id ? "§cquer te atacar" : quer ? "pensa em " + nomeDe(quer) : "distraído"}`);
  }
});
/** Dança das Fadas: três investidas em volta do alvo, sem levar golpe enquanto dança */
function danca(p) {
  if (recarga(p, "danca")) return aviso(p, `§7Dança das Fadas volta em ${segundos(recarga(p, "danca"))}s`);
  const { alvo } = mira(p, 14); if (!alvo) return aviso(p, "§7Mire em um inimigo a até 14 blocos");
  recarregar(p, "danca", 18); est(p).intocavel = agora() + 44; som(p.dimension, "item.trident.throw", p.location, 1, 1.4);
  for (let i = 0; i < 3; i++) depois(1 + i * 12, p, () => {
    if (!vivo(alvo) || alvo.dimension.id !== p.dimension.id || tam(menos(alvo.location, p.location)) > 24) return;
    const d = p.dimension, a = alvo.location, base = Math.atan2(p.location.z - a.z, p.location.x - a.x); let vai;
    for (const g of [2.1, 1.6, 2.6, 1, 3.1]) { const q = { x: a.x + Math.cos(base + g) * 2, y: a.y + 0.1, z: a.z + Math.sin(base + g) * 2 }; if (cabe(d, q)) { vai = q; break; } }
    const c0 = peito(p); if (vai) tentar(() => p.teleport(vai, { facingLocation: peito(alvo) })); const c1 = peito(p), v = menos(c1, c0);
    for (let k = 0; k <= 6; k++) part(d, "folha", { x: c0.x + v.x * k / 6, y: c0.y + v.y * k / 6, z: c0.z + v.z * k / 6 }, "fada", 3, 0.3);
    gesto(p, "danca", 0.1); if (i === 2) impacto(p, { ...alvo.location }, { raio: 4.5, dano: 3, cor: "ouro", cratera: 2.8, sobe: 0.7 }); fere(p, alvo, i === 2 ? 7 : 4); part(d, "explode", peito(alvo), i === 2 ? "ouro" : "fada", 20, 1.2); part(d, "onda", peito(alvo), "fada", 1, 1.6); som(d, "mace.smash_air", a, 0.8, 1.2 + i * 0.2);
  });
}
/** o travesseiro (Guardian simplificado) vira montaria */
function travesseiro(p) {
  if (p.getComponent("minecraft:riding")) return; if (!temForma(p, "pillow")) { if (qual(p) === 2 && formas(p).length < 3) somaForma(p, "pillow"); else setMode(p, "pillow"); }
  depois(3, p, () => { const e = findMine(p, [T.pillow])[0]; if (!e) return; e.teleport(p.location, { dimension: p.dimension }); e.getComponent("minecraft:rideable")?.addRider(p); aviso(p, "§aTravesseiro voador §7— ande para guiar, pular sobe, agachar desce do travesseiro"); });
}

// ---------- registro ----------
const I = (n) => "textures/nj7p/itens/" + n, pronto = (p, k) => (recarga(p, k) ? `§8recarrega em ${segundos(recarga(p, k))}s` : "§2pronto");
const KING = registrar({
  id: "king", nome: "King", cor: "fada", circulo: "flor", vestes: VESTES, vesteNome: "§aCachecol do King", vesteLore: ["§7Item permanente", "§7Agachar 2x sem a lança: transformações"],
  titulo: "§aKing", subtitulo: "§7Pecado da Preguiça — Rei das Fadas", controle: { id: CONTROL_ITEM, nome: "§6Lança do King", lore: LANCA_LORE },
  ensina: ["§a[King] §fO cachecol e a Lança agora são teus e não se perdem.", "§7Lança na mão: usar ou agachar 2x abre as formas do Chastiefol.", "§7Sem a lança na mão: agachar 2x abre asas e poderes."],
  herdou: (p) => hasControlItem(p), painelControle: (p) => abreMenu(p), painelGeral: painel,
  aoDesbloquear(p) { if (!formas(p).length) setMode(p, "spear"); }, aoTirar(p) { soUma(p); },
  aoEsquivar(p, lado) { const L = ladoDe(p), l = peito(p); part(p.dimension, "folha", { x: l.x - L.dx * lado * 0.4, y: l.y, z: l.z - L.dz * lado * 0.4 }, "fada", 16, 0.6); },
});
function painel(p) {
  const q = qual(p), ex = recarga(p, "exausto");
  return menu(p, "§2Poderes do King", `Poder do Rei: §6${Math.floor(energia(p))}/${ENERGIA}§r${ex ? `\n§cExausto por ${segundos(ex)}s` : ""}`, [
    { t: `§lAsas Nascentes${q === 1 ? " §2(ativa)" : ""}§r\n§8Voo leve, sem custo`, i: I("cachecol_asas"), f: () => asas(p, 1) },
    { t: `§lAsas do Rei${q === 2 ? " §2(ativa)" : ""}§r\n§8Voo rápido e 3 formas juntas, por até 3 min`, i: I("cachecol_rei"), f: () => asas(p, 2) },
    ...(q > 0 ? [{ t: "§lRecolher as asas§r\n§8Volta ao cachecol", i: I("cachecol"), f: () => asas(p, 0) }] : []),
    { t: `§lDisaster§r\n§8Agrava feridas e venenos · ${pronto(p, "desastre")}`, i: I("m_desastre"), f: () => desastre(p) },
    { t: `§lDança das Fadas§r\n§8Três investidas intocáveis · ${pronto(p, "danca")}`, i: I("m_danca"), f: () => danca(p) },
    { t: `§lTelepatia§r\n§8Sente e lê os inimigos · ${pronto(p, "telepatia")}`, i: I("m_telepatia"), f: () => telepatia(p) },
    { t: "§lTravesseiro voador§r\n§8Montar no Chastiefol descansando", i: I("m_travesseiro"), f: () => travesseiro(p) },
    { t: `§lEsquiva: ${ligada(p) ? `§2ligada (${chance()}%)` : "§4desligada"}§r\n§8Toque para trocar`, i: I("m_esquiva"), f: () => aviso(p, alterna(p) ? "§aEsquiva ligada" : "§7Esquiva desligada") },
  ]);
}
export const poderes = { asas, desastre, danca, telepatia, travesseiro };
