// EXPANSÃO DE DOMÍNIO: ARSENAL INFINITO — dimensão própria, 20 camadas × 50 = 1.000 armas.
import { world, system, BlockVolume, EasingType, InputPermissionCategory, GameMode } from "@minecraft/server";
import { cfg } from "./config.js";
import { NS, DOMINIO, soma, dist, sorteia, espalha, limita, part, som, somPara, tremor, barra, gesto, vivo, vida, perto, centro, ferir, explode } from "./util.js";
import { minhas, apaga, atualizaMira, mostraMira, nomeAlvo, poeMira, daGatilho, tiraGatilho, temGatilho, dispensa } from "./formacao.js";
import { desce } from "./travesseiro.js";

export const CAMADAS = 20, POR_CAMADA = 50, ARMAS_TOTAL = CAMADAS * POR_CAMADA, DANO_TIRO = 10;
const PISO = 64, BORDA = 31, VAGAS = 4, VOLTA = "njarsenal:volta", OURO = [1, 0.78, 0.35], ROXO = [0.68, 0.35, 1];
const TIQUES_SALVA = 20, ATRASO_SALVA = 5, RECARGA = 50;
/** id do dono → sessão */
export const sessoes = new Map();
const espera = new Map();
const dim = () => { try { return world.getDimension(DOMINIO); } catch { return undefined; } };
export const noDominio = (e) => { try { return e.dimension.id === DOMINIO; } catch { return false; } };
export const sessaoDe = (p) => sessoes.get(p.id);
export const participa = (id) => [...sessoes.values()].some((s) => s.gente.has(id));

// ---------- preparo ----------
async function area(nome, dimension, from, to) {
  const m = world.tickingAreaManager;
  try {
    if (m.hasTickingArea(nome)) m.removeTickingArea(nome);
    if (!m.hasCapacity({ dimension, from, to })) return false;
    await Promise.race([m.createTickingArea(nome, { dimension, from, to }), system.waitTicks(100)]);
    return true;
  } catch { return false; }
}
function soltaArea(nome) { try { if (world.tickingAreaManager.hasTickingArea(nome)) world.tickingAreaManager.removeTickingArea(nome); } catch { /* ok */ } }
/** Piso preto, parede invisível e luz. Só constrói na primeira vez. */
function constroi(d, c) {
  const X = Math.floor(c.x), Z = Math.floor(c.z), Y = PISO, R = BORDA + 3, cx = (a, b, t) => d.fillBlocks(new BlockVolume(a, b), t, { ignoreChunkBoundErrors: true });
  if (d.getBlock({ x: X, y: Y - 1, z: Z })?.typeId === "minecraft:black_concrete" && d.getBlock({ x: X + BORDA + 1, y: Y + 1, z: Z })?.typeId === "minecraft:barrier") return;
  cx({ x: X - R, y: Y - 1, z: Z - R }, { x: X + R, y: Y - 1, z: Z + R }, "minecraft:black_concrete");
  const B = BORDA + 1;
  for (const [a, b] of [[[-B, -B], [B, -B]], [[-B, B], [B, B]], [[-B, -B], [-B, B]], [[B, -B], [B, B]]]) cx({ x: X + a[0], y: Y, z: Z + a[1] }, { x: X + b[0], y: Y + 24, z: Z + b[1] }, "minecraft:barrier");
  for (let i = -24; i <= 24; i += 8) for (let j = -24; j <= 24; j += 8) d.getBlock({ x: X + i, y: Y + 7, z: Z + j })?.setType("minecraft:light_block_15");
}

// ---------- câmera ----------
function cam(p, location, facingLocation, seg, easeType = EasingType.InOutSine) {
  try { p.camera.setCamera("minecraft:free", seg ? { location, facingLocation, easeOptions: { easeTime: seg, easeType } } : { location, facingLocation }); } catch { /* saiu */ }
}
function trava(p, sim) {
  try { for (const k of [InputPermissionCategory.Movement, InputPermissionCategory.Camera]) p.inputPermissions.setPermissionCategory(k, !sim); } catch { /* saiu */ }
}
function fade(p, cor, entra, segura, sai) { try { p.camera.fade({ fadeColor: { red: cor[0], green: cor[1], blue: cor[2] }, fadeTime: { fadeInTime: entra, holdTime: segura, fadeOutTime: sai } }); } catch { /* saiu */ } }
function neblina(p, liga) { try { p.runCommand(liga ? `fog @s push ${NS}:dominio dominio` : "fog @s remove dominio"); } catch { /* ok */ } }
const gira = (c, r, y, graus) => ({ x: c.x + Math.sin(graus * Math.PI / 180) * r, y: c.y + y, z: c.z + Math.cos(graus * Math.PI / 180) * r });

// ---------- ida e volta ----------
function anotaVolta(e) { const l = e.location; e.setDynamicProperty(VOLTA, JSON.stringify({ d: e.dimension.id, x: l.x, y: l.y, z: l.z })); }
/** Leva de volta pro lugar de origem. Serve também pra quem ficou preso (queda do jogo no meio do domínio). */
export function devolve(e) {
  let v;
  try { v = JSON.parse(String(e.getDynamicProperty(VOLTA) ?? "null")); } catch { /* sem registro */ }
  try {
    if (noDominio(e)) {
      if (v) e.teleport({ x: v.x, y: v.y + 0.1, z: v.z }, { dimension: world.getDimension(v.d), rotation: { x: 0, y: e.getRotation().y } });
      else if (e.typeId === "minecraft:player") {
        const s = e.getSpawnPoint(), w = world.getDefaultSpawnLocation(), sobre = world.getDimension("overworld");
        e.teleport(s ? { x: s.x + 0.5, y: s.y + 1, z: s.z + 0.5 } : { x: w.x, y: w.y > 300 ? 120 : w.y, z: w.z }, { dimension: s?.dimension ?? sobre });
        e.addEffect("slow_falling", 400, { showParticles: false });
      }
    }
    e.setDynamicProperty(VOLTA, undefined);
  } catch { /* chunk ainda carregando: tenta de novo no próximo spawn */ }
}
export function limpaJogador(p) {
  trava(p, false); neblina(p, false);
  try { p.camera.clear(); } catch { /* ok */ }
  if (p.getDynamicProperty("njarsenal:visao")) { try { p.removeEffect("night_vision"); } catch { /* ok */ } p.setDynamicProperty("njarsenal:visao", undefined); }
}
function preparaJogador(p) {
  neblina(p, true);
  if (!p.getEffect("night_vision")) { p.addEffect("night_vision", 20 * 400, { showParticles: false }); p.setDynamicProperty("njarsenal:visao", true); }
}

// ---------- abertura ----------
export async function abre(p) {
  const agora = system.currentTick, falta = (espera.get(p.id) ?? 0) - agora, d = dim();
  if (sessoes.has(p.id)) return;
  if (!d) { p.sendMessage("§cO domínio precisa do Minecraft 1.26.70 ou mais novo (dimensões customizadas)."); return; }
  if (noDominio(p)) { barra(p, "§cVocê já está dentro de um domínio"); return; }
  if (falta > 0) { barra(p, `§cDomínio recarregando: ${Math.ceil(falta / 20)}s`); return; }
  const usadas = new Set([...sessoes.values()].map((s) => s.vaga)); let vaga = 0;
  while (usadas.has(vaga)) vaga++;
  if (vaga >= VAGAS) { barra(p, "§cJá tem domínios demais abertos"); return; }

  dispensa(p, true); desce(p);
  const origem = { ...p.location }, dOrig = p.dimension, c = { x: vaga * 1024 + 0.5, y: PISO, z: 0.5 };
  const s = { p, idDono: p.id, vaga, c, origem, dOrig, fase: "abrindo", gente: new Map(), frota: [], ents: [], alvo: undefined, ponto: { ...origem }, contador: 0, resta: 0, prox: 0, fim: 0, nArena: `nj_arena_${vaga}`, nOrigem: `nj_origem_${vaga}` };
  sessoes.set(p.id, s);
  try {
    p.addEffect("resistance", 220, { amplifier: 255, showParticles: false }); trava(p, true);
    const pronto = Promise.all([
      area(s.nArena, d, { x: c.x - 40, y: PISO, z: c.z - 40 }, { x: c.x + 40, y: PISO, z: c.z + 40 }),
      area(s.nOrigem, dOrig, { x: origem.x - 24, y: origem.y, z: origem.z - 24 }, { x: origem.x + 24, y: origem.y, z: origem.z + 24 }),
    ]);
    // 1) selo de mãos com câmera girando
    const olho = soma(origem, { x: 0, y: 1.35, z: 0 }), giro = -p.getRotation().y;
    gesto(p, "selo"); som(dOrig, "dominio_abre", origem, 2);
    cam(p, gira(origem, 2.6, 1.5, giro + 25), olho); await system.waitTicks(1);
    cam(p, gira(origem, 3.4, 1.0, giro - 30), olho, 1.5);
    for (let k = 0; k < 6; k++) { part(dOrig, "implosao", soma(origem, { x: 0, y: 1.3, z: 0 }), k % 2 ? OURO : ROXO, 3); part(dOrig, "runas", soma(origem, { x: 0, y: 1, z: 0 }), ROXO, 3); await system.waitTicks(5); if (!segue(s)) return; }
    // 2) a semente estoura e engole tudo
    const sem = dOrig.spawnEntity(`${NS}:semente`, origem); minhas.add(sem.id); s.ents.push(sem);
    cam(p, gira(origem, 9, 3.4, giro + 15), olho, 1.1, EasingType.OutCubic);
    p.onScreenDisplay.setTitle("§5§lEXPANSÃO DE DOMÍNIO", { subtitle: "§6§lARSENAL INFINITO", fadeInDuration: 6, stayDuration: 46, fadeOutDuration: 12 });
    await system.waitTicks(18); if (!segue(s)) return;
    part(dOrig, "ruptura", soma(origem, { x: 0, y: 1, z: 0 }), OURO, 1); part(dOrig, "onda", soma(origem, { x: 0, y: 0.2, z: 0 }), ROXO, 14); tremor(dOrig, origem, 40, 1.6, 1.2);
    // 3) quem estiver por perto entra junto
    const levados = perto(dOrig, origem, 24, p).filter((e) => e.typeId !== "minecraft:ender_dragon" && !(e.typeId === "minecraft:player" && (e.getGameMode() === GameMode.Spectator || noDominio(e)))).slice(0, 28);
    const jogs = [p, ...levados.filter((e) => e.typeId === "minecraft:player")];
    for (const q of jogs) fade(q, [0.02, 0.0, 0.06], 0.45, 1.5, 0.9);
    const okArea = (await pronto)[0]; await system.waitTicks(10); if (!segue(s)) return;
    if (!okArea) throw new Error("sem área de carregamento livre");
    constroi(d, c);
    if (d.getBlock({ x: c.x, y: PISO - 1, z: c.z })?.typeId !== "minecraft:black_concrete") throw new Error("arena não carregou");
    for (const e of perto(d, c, 46)) if (e.typeId !== "minecraft:player") devolve(e);        // sobras de uma queda antiga
    anotaVolta(p); s.gente.set(p.id, p);
    desce(p); p.teleport(c, { dimension: d, rotation: { x: 0, y: 0 } });
    levados.forEach((e, i) => {
      try {
        if (!vivo(e)) return;
        const v = { x: e.location.x - origem.x, z: e.location.z - origem.z }, r = limita(Math.hypot(v.x, v.z), 9, 22), a = (i / Math.max(1, levados.length) - 0.5) * 2.4;   // abre em leque na frente do dono
        if (e.typeId === "minecraft:player") desce(e);
        anotaVolta(e);
        e.teleport({ x: c.x + Math.sin(a) * r, y: PISO + 0.1, z: c.z + Math.cos(a) * r }, { dimension: d, facingLocation: soma(c, { x: 0, y: 1, z: 0 }) });
        s.gente.set(e.id, e);
      } catch { /* esse aí escapou */ }
    });
    await system.waitTicks(8); if (!segue(s)) return;
    for (const q of jogs) if (q.isValid) preparaJogador(q);
    const cen = d.spawnEntity(`${NS}:cenario`, c, { initialRotation: 0 }); minhas.add(cen.id); s.ents.push(cen);
    await system.waitTicks(14); if (!segue(s)) return;
    // 4) revelação: câmera sobe pelas costas enquanto as 1.000 armas nascem em ondas
    const face = soma(c, { x: 0, y: 7, z: 14 });
    cam(p, soma(c, { x: 2.2, y: 0.7, z: -3.6 }), face); som(d, "dominio_ambiente", c, 1.4);
    for (let k = 0; k < CAMADAS; k++) {
      const f = d.spawnEntity(`${NS}:frota`, c, { initialRotation: 0 }); minhas.add(f.id); f.setProperty(`${NS}:camada`, k); s.frota.push(f);
      if (k === 1) cam(p, soma(c, { x: -4, y: 7.5, z: -15 }), soma(c, { x: 0, y: 8, z: 12 }), 3, EasingType.InOutCubic);
      if (k % 4 === 0) { somPara(p, "invoca", 0.7, 0.7 + k * 0.03); part(d, "onda", soma(c, { x: 0, y: 0.25, z: 0 }), k % 8 ? ROXO : OURO, 10 + k); }
      await system.waitTicks(3); if (!segue(s)) return;
    }
    p.onScreenDisplay.setTitle("§6§l1.000 ARMAS", { subtitle: "§7todas apontadas pra quem você mirar", fadeInDuration: 4, stayDuration: 34, fadeOutDuration: 10 });
    cam(p, soma(c, { x: 0, y: 1.7, z: -0.6 }), soma(c, { x: 0, y: 2.2, z: 12 }), 0.8, EasingType.InOutCubic);
    await system.waitTicks(17); if (!segue(s)) return;
    p.camera.clear(); trava(p, false); daGatilho(p);
    s.fase = "aberto"; s.fim = system.currentTick + cfg.dominioSegundos * 20; s.prox = system.currentTick + 5;
  } catch (e) {
    if (p.isValid) p.sendMessage(`§cO domínio falhou ao abrir: ${e?.message ?? e}`);
    encerraJa(s);
  }
}
const segue = (s) => sessoes.get(s.idDono) === s && s.p.isValid && s.fase === "abrindo" && vivo(s.p);

// ---------- disparo ----------
export function salva(p) {
  const s = sessoes.get(p.id), agora = system.currentTick;
  if (!s || s.fase !== "aberto" || agora < s.prox) return;
  s.prox = agora + RECARGA; s.contador++; s.resta = ARMAS_TOTAL; s.comeca = agora + ATRASO_SALVA; s.feito = 0; s.acertos = 0;
  for (const f of s.frota) if (f.isValid) f.setProperty(`${NS}:disparo`, s.contador);
  const d = p.dimension;
  som(d, "carrega", p.location, 1.4); som(d, "mil_tiros", s.c, 3, sorteia(0.96, 1.04)); gesto(p, "comando"); tremor(d, s.c, 60, 0.9, 1.2);
}
function chove(p, s) {
  const d = p.dimension, agora = system.currentTick, n = Math.min(s.resta, ARMAS_TOTAL / TIQUES_SALVA), alvo = s.alvo && vivo(s.alvo) ? s.alvo : undefined, pos = alvo ? centro(alvo) : s.ponto;
  s.resta -= n;
  if (alvo) { const f = ferir(alvo, n * DANO_TIRO, p); s.feito += f; if (f > 0) s.acertos += n; }
  part(d, "rajada", espalha(pos, 0.5), Math.random() < 0.5 ? OURO : [0.3, 0.9, 1], 1);
  part(d, "clarao", espalha(pos, 0.8), Math.random() < 0.5 ? OURO : ROXO, sorteia(1.2, 2.6));
  if (cfg.efeitosCompletos) { part(d, "faiscas", espalha(pos, 0.6), [1, 0.85, 0.5], 1.2); part(d, "energia", espalha(pos, 0.8), ROXO, 1.5); }
  if (agora % 5 === 0) explode(d, espalha(pos, 1.2), 2.6, OURO, agora % 10 === 0);
  if (s.resta <= 0) {
    explode(d, pos, 5.5, OURO); part(d, "coluna", pos, OURO, 3); part(d, "onda", { x: pos.x, y: PISO + 0.25, z: pos.z }, ROXO, 14); tremor(d, pos, 60, 2, 0.8);
    barra(p, s.acertos ? `§6§l${s.acertos} acertos §r§7× 10 = §c${Math.round(s.feito)} de dano real` : "§7Salva sem alvo: mire em alguém");
    s.silencio = agora + 30;
  }
}

// ---------- laço ----------
export function tiqueDominio(s) {
  const p = s.p, agora = system.currentTick;
  if (!p.isValid) { encerraJa(s); return; }
  if (!vivo(p)) { encerraJa(s); return; }
  if (s.fase !== "aberto") return;
  if (!noDominio(p)) { encerraJa(s); return; }
  if (agora >= s.fim) { fecha(p); return; }
  atualizaMira(p, s); mostraMira(p, s, OURO);
  const mudou = !s.ultimo || dist(s.ultimo, s.ponto) > 0.04 || s.ultAlvo !== s.alvo?.id;
  if (mudou && agora % 2 === 0) { s.ultimo = { ...s.ponto }; s.ultAlvo = s.alvo?.id; for (const f of s.frota) if (f.isValid) poeMira(f, s, s.c); }
  if (s.resta > 0 && agora >= s.comeca) chove(p, s);
  if (s.segura) { if (temGatilho(p)) salva(p); else s.segura = false; }
  if (agora % 20 === 0) { part(p.dimension, "cinza", soma(p.location, { x: 0, y: 5, z: 0 }), agora % 40 ? ROXO : OURO, 1); part(p.dimension, "aura", soma(p.location, { x: 0, y: 1, z: 0 }), OURO, 1); }
  if (agora % 112 === 0) som(p.dimension, "dominio_ambiente", s.c, 1.2);
  if (agora % 5 === 0 && agora > (s.silencio ?? 0)) {
    const t = Math.ceil((s.fim - agora) / 20), h = s.alvo && vida(s.alvo), pronto = agora >= s.prox ? "§a§lPRONTO" : "§e§lRECARREGANDO";
    barra(p, { rawtext: [{ text: `${pronto} §r§8| ` }, ...(h ? [{ text: "§c" }, nomeAlvo(s.alvo), { text: ` §7${Math.ceil(h.currentValue)}` }] : [{ text: "§7mire em alguém" }]), { text: ` §8| §f${t}s §8| §7agache 3x: menu` }] });
  }
  // ninguém sai da arena (nem voando no Criativo)
  if (agora % 10 === 0) for (const [id, e] of s.gente) {
    if (!e.isValid) { s.gente.delete(id); continue; }
    const l = e.location;
    if (noDominio(e) && (Math.hypot(l.x - s.c.x, l.z - s.c.z) > BORDA + 14 || l.y < PISO - 6 || l.y > PISO + 40)) e.teleport(soma(s.c, { x: sorteia(-6, 6), y: 0.2, z: 6 }));
  }
}

// ---------- encerramento ----------
export async function fecha(p) {
  const s = sessoes.get(p.id);
  if (!s || s.fase !== "aberto") return;
  s.fase = "fechando"; s.resta = 0;
  const d = p.dimension, c = s.c, jogs = [...s.gente.values()].filter((e) => e.isValid && e.typeId === "minecraft:player" && noDominio(e));
  const ainda = () => sessoes.get(s.idDono) === s && p.isValid;
  try {
    tiraGatilho(p); trava(p, true); p.addEffect("resistance", 140, { amplifier: 255, showParticles: false });
    const l = { ...p.location }, meio = soma(l, { x: 0, y: 1.4, z: 0 });
    gesto(p, "chuva"); som(d, "dominio_fecha", c, 3);
    p.onScreenDisplay.setTitle("§5§lDOMÍNIO ENCERRADO", { subtitle: "§7as armas voltam a dormir", fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 10 });
    cam(p, soma(l, { x: 3, y: 1.2, z: 5 }), meio); await system.waitTicks(1); cam(p, soma(l, { x: -6, y: 9, z: 13 }), soma(c, { x: 0, y: 6, z: 0 }), 1.7, EasingType.InCubic);
    for (const f of s.frota) if (f.isValid) f.setProperty(`${NS}:saindo`, true);
    await system.waitTicks(14); if (!ainda()) return;
    for (const e of s.ents) if (e.isValid && e.typeId === `${NS}:cenario`) e.setProperty(`${NS}:saindo`, true);
    const sem = d.spawnEntity(`${NS}:semente`, c); minhas.add(sem.id); sem.setProperty(`${NS}:modo`, true); s.ents.push(sem);
    for (let k = 0; k < 4; k++) { part(d, "implosao", soma(c, { x: 0, y: 2, z: 0 }), k % 2 ? OURO : ROXO, 10); await system.waitTicks(4); if (!ainda()) return; }
    for (const q of jogs) fade(q, [1, 1, 1], 0.3, 0.8, 1.1);
    tremor(d, c, 60, 2, 0.6); await system.waitTicks(8); if (!ainda()) return;
  } catch { /* termina mesmo assim */ }
  encerraJa(s);
}
/** Limpa tudo e devolve todo mundo, aconteça o que acontecer. */
export function encerraJa(s) {
  const id = s.idDono;
  if (sessoes.get(id) !== s) return;
  sessoes.delete(id); s.fase = "fim"; espera.set(id, system.currentTick + 200);
  const d = dim();
  for (const e of [...s.frota, ...s.ents]) apaga(e, 0);
  if (s.p.isValid) { tiraGatilho(s.p); s.gente.set(s.p.id, s.p); }
  try {                                                         // drops caídos na arena voltam junto
    if (d && s.gente.size) for (const t of ["minecraft:item", "minecraft:xp_orb"]) for (const e of d.getEntities({ type: t, location: s.c, maxDistance: 48 })) e.teleport(soma(s.origem, { x: sorteia(-1, 1), y: 0.5, z: sorteia(-1, 1) }), { dimension: s.dOrig });
  } catch { /* sem drops */ }
  for (const e of s.gente.values()) {
    if (!e.isValid) continue;
    if (e.typeId === "minecraft:player") { limpaJogador(e); if (!vivo(e)) continue; }
    devolve(e);
  }
  part(s.dOrig, "ruptura", soma(s.origem, { x: 0, y: 1, z: 0 }), [1, 1, 1], 1); part(s.dOrig, "onda", soma(s.origem, { x: 0, y: 0.2, z: 0 }), OURO, 10);
  system.runTimeout(() => { if (![...sessoes.values()].some((o) => o.vaga === s.vaga)) { soltaArea(s.nArena); soltaArea(s.nOrigem); } }, 60);
}
export function saiuDoJogo(id) { const s = sessoes.get(id); if (s) { s.gente.delete(id); encerraJa(s); } }
