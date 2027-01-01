// Cenários rodados no servidor oficial do Bedrock, com jogador simulado. Não vai no pacote. Veja rodar.py.
import { world, system, ItemStack } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";
import { CENARIO } from "./cenario.js";
import { cfg, dif } from "./config.js";
import { vivos, vidaDe } from "./corpo.js";
import { esquadroes, frota, nasceEsquadrao, limpa, adota, salvaFrota, carregaFrota, comecaHorda, hordaResta, situacao, conta } from "./cerebro.js";
import { barulho } from "./ruido.js";
import { jogadores } from "./util.js";
import { comecaTeste, relatorio } from "./medidor.js";

const Y = -60, D = () => world.getDimension("overworld"), espera = (n) => system.waitTicks(n);
const diz = (...a) => console.warn("[T] " + CENARIO + ": " + a.join(" "));
const caixa = (x0, y0, z0, x1, y1, z1, b) => D().runCommand(`fill ${x0} ${y0} ${z0} ${x1} ${y1} ${z1} ${b}`);
const estados = () => [...esquadroes.values()].map((s) => s.estado + s.membros.size).join(",");
const nasce = async (x, z, papeis, y = Y, alvo = null) => { const s = nasceEsquadrao("minecraft:overworld", { x: x + 0.5, y, z: z + 0.5 }, papeis.map((papel) => ({ papel, era: 1 })), alvo); await espera(papeis.length * 2 + 4); return s; };
const ate = async (cond, max, passo = 5) => { const i = system.currentTick; while (system.currentTick - i < max) { if (cond()) return system.currentTick - i; await espera(passo); } return -1; };
const jogador = async (x, y, z, modo = "Survival") => { const p = spawnSimulatedPlayer({ dimension: D(), x: x + 0.5, y, z: z + 0.5 }, "Cobaia", /** @type {any} */ (modo)); await espera(20); p.teleport({ x: x + 0.5, y, z: z + 0.5 }); return p; };
const perto = (p) => Math.min(99, ...[...vivos.values()].filter((m) => m.e.isValid).map((m) => Math.hypot(m.e.location.x - p.location.x, m.e.location.y - p.location.y, m.e.location.z - p.location.z)));
const resultado = (ok, ...t) => diz(ok ? "PASSOU" : "FALHOU", ...t);
const forte = (p) => p.addEffect("resistance", 20000, { amplifier: 255 });

const C = {
  async visao() {
    const p = await jogador(0, Y, 0); forte(p); caixa(-12, Y, 6, 12, Y + 5, 6, "stone"); p.isSneaking = true;
    const s = await nasce(0, 12, ["soldado", "soldado"]); let viu = false;
    for (let i = 0; i < 40; i++) { if (s.estado === "caca") viu = true; await espera(5); }
    resultado(!viu, "parede de pedra no meio por 10 s, estado", s.estado);
    caixa(-12, Y, 6, 12, Y + 5, 6, "glass"); p.isSneaking = false; const t = await ate(() => s.estado === "caca", 400);
    resultado(t >= 0, "parede virou vidro, viu em", t, "ticks"); caixa(-12, Y, 6, 12, Y + 5, 6, "air");
  },
  async ruido() {
    const p = await jogador(0, Y, 0); forte(p); p.isSneaking = true; caixa(-14, Y, 9, 14, Y + 6, 9, "stone");
    const s = await nasce(0, 18, ["soldado"]); await espera(40);
    barulho(p, 60, { x: 0.5, y: Y + 1, z: 0.5 }); await espera(3); resultado(s.estado === "patrulha", "nível 36 (agachado) a 18 blocos atrás da parede:", s.estado);
    p.isSneaking = false; await espera(5); barulho(p, 70); await espera(3); resultado(s.estado === "patrulha", "nível 70 com parede:", s.estado);
    barulho(p, 100); await espera(3); resultado(s.estado === "investiga", "nível 100 com parede:", s.estado, "situação", situacao(p.id));
  },
  async muro() {
    const p = await jogador(0, Y, 0); forte(p); caixa(-3, Y, -3, 3, Y + 3, 3, "cobblestone"); caixa(-2, Y, -2, 2, Y + 2, 2, "air");
    caixa(-1, Y, 3, 1, Y + 1, 3, "chest"); const bau = D().getBlock({ x: 0, y: Y, z: 3 }); bau.getComponent("minecraft:inventory").container.addItem(new ItemStack("minecraft:diamond", 7));
    const s = await nasce(0, 14, ["engenheiro", "engenheiro", "soldado", "bruto"], Y, { x: 0.5, y: Y, z: 0.5 });
    const t = await ate(() => perto(p) < 2 && [...vivos.values()].some((m) => Math.abs(m.e.location.x - 0.5) < 2.6 && Math.abs(m.e.location.z - 0.5) < 2.6), 1000); let ok = 0;
    for (let x = -1; x <= 1; x++) for (let y = 0; y <= 1; y++) if (D().getBlock({ x, y: Y + y, z: 3 }).typeId === "minecraft:chest") ok++;
    resultado(t >= 0, "entraram na casa em", t, "ticks, obras", conta.obras, estados()); resultado(ok === 6 && bau.getComponent("minecraft:inventory").container.getItem(0)?.amount === 7, "baús intactos", ok, "de 6, com os 7 diamantes");
  },
  async pilar() {
    const h = 7, p = await jogador(0, Y + h, 0); forte(p); caixa(0, Y, 0, 0, Y + h - 1, 0, "stone"); p.teleport({ x: 0.5, y: Y + h, z: 0.5 });
    const s = await nasce(0, 8, ["engenheiro", "engenheiro", "soldado"], Y, { x: 0.5, y: Y, z: 2.5 }); let alto = -99;
    const t = await ate(() => { for (const m of vivos.values()) if (m.e.isValid) alto = Math.max(alto, m.e.location.y - Y); return perto(p) < 2.4; }, 1000);
    resultado(t >= 0, "chegaram a", perto(p).toFixed(1), "do jogador em", t, "ticks; subiram", alto.toFixed(1), "obras", conta.obras, estados());
  },
  async ponte() {
    const a = -40; caixa(-3, a, -3, 3, a, 3, "stone"); caixa(-3, a, 9, 3, a, 18, "stone");
    const p = await jogador(0, a + 1, 0); forte(p); p.teleport({ x: 0.5, y: a + 1, z: 0.5 }); const s = await nasce(0, 13, ["engenheiro", "engenheiro"], a + 1, { x: 0.5, y: a + 1, z: 0.5 });
    const t = await ate(() => perto(p) < 2.4, 1000); resultado(t >= 0, "atravessaram 5 blocos de vazio em", t, "ticks, obras", conta.obras, estados(), "vivos", vivos.size);
  },
  async tunel() {
    const p = await jogador(0, Y - 3, 0); caixa(-1, Y - 3, -1, 1, Y - 2, 1, "air"); forte(p); p.teleport({ x: 0.5, y: Y - 3, z: 0.5 });
    await nasce(0, 7, ["engenheiro", "engenheiro"], Y, { x: 0.5, y: Y - 3, z: 0.5 }); const t = await ate(() => { barulho(p, 60); return perto(p) < 2; }, 1000, 20);
    resultado(t >= 0, "cavaram até o esconderijo em", t, "ticks, obras", conta.obras);
  },
  async dados() {
    const p = await jogador(0, Y, 0, "Creative"); const s = await nasce(20, 0, ["soldado", "bruto", "corredor", "gritador"]); const m = s.membros.values().next().value; m.e.getComponent("health").setCurrentValue(9);
    p.teleport({ x: 90, y: Y, z: 0 }); const t = await ate(() => frota.length === 1, 200); const f = frota[0];
    resultado(t >= 0 && vivos.size === 0 && f.corpos.length === 4 && f.corpos[0].vida === 9, "virou dados em", t, JSON.stringify(f?.corpos)); if (!f) return;
    await espera(100); f.pos = { x: 20, y: Y, z: 0 }; f.alvo = { x: 22, y: Y, z: 0 }; p.teleport({ x: -10, y: Y, z: 0 }); const q = await ate(() => vivos.size === 4, 600);
    const v = [...vivos.values()].find((x) => x.papel === "soldado"); resultado(q >= 0 && Math.round(v.e.getComponent("health").currentValue) === 9, "voltou com corpo em", q, "ticks, 4 mobs, soldado com a vida guardada");
  },
  async fuga() {
    const p = await jogador(0, Y, 0); forte(p); const s = await nasce(0, 6, ["soldado", "soldado"]); const viu = await ate(() => { barulho(p, 60); return s.estado === "caca"; }, 400);
    const m = s.membros.values().next().value; m.e.getComponent("health").setCurrentValue(4); const t = await ate(() => m.modo === "fugir", 60); let d = 0, i = dif().volta - 20;
    for (; i > 0; i -= 10) { await espera(10); if (m.e.isValid && m.modo === "fugir") d = Math.max(d, Math.hypot(m.e.location.x - p.location.x, m.e.location.z - p.location.z)); }
    resultado(t >= 0 && d > 12, "viu em", viu, "; ferido recuou em", t, "e foi até", d.toFixed(1), "blocos"); await espera(60); resultado(m.e.isValid && m.modo !== "fugir" && vidaDe(m) > 0.5, "voltou com vida", vidaDe(m).toFixed(2), m.modo);
  },
  async perde() {
    const p = await jogador(0, Y, 0); forte(p); const s = await nasce(0, 10, ["soldado", "soldado", "corredor", "bruto"]); p.lookAtLocation?.({ x: 0, y: Y + 1, z: 10 }); const a = await ate(() => s.estado === "caca", 400); await espera(20);
    const fl = [...s.membros.values()].filter((m) => m.flanco).length; await espera(20); p.teleport({ x: 0.5, y: Y, z: -38.5 }); caixa(-20, Y, -25, 20, Y + 6, -25, "stone"); p.isSneaking = true;
    const b = await ate(() => s.estado === "investiga", 400); resultado(a >= 0 && b >= 0, "caçou em", a, "flanqueando", fl, "; perdeu de vista e foi investigar em", b); const c = await ate(() => s.estado === "patrulha", 1600, 10); resultado(c >= 0, "desistiu em", c, "ticks");
    resultado(!p.hasTag("reino_visto"), "etiqueta de visto saiu");
  },
  async recarga() {
    const p = await jogador(0, Y, 0, "Creative"); const s = await nasce(8, 0, ["soldado", "bruto", "corredor"]); s.mem = { jid: p.id, pos: { x: 3, y: Y, z: 0 }, tick: system.currentTick };
    barulho(p, 100); await espera(10); const iscas = D().getEntities({ families: ["reinonj_rastro"] }).length; frota.push({ dim: "minecraft:overworld", pos: { x: 300, y: Y, z: 0 }, corpos: [{ papel: "bruto", era: 1, vida: 30 }], alvo: null });
    salvaFrota(); vivos.clear(); esquadroes.clear(); frota.length = 0; carregaFrota(); for (const e of D().getEntities()) if (e.typeId.startsWith("reinonj:")) adota(e);
    await espera(20); resultado(vivos.size === 3 && [...vivos.values()].map((m) => m.papel).sort().join() === "bruto,corredor,soldado" && frota.length === 1 && frota[0].corpos[0].vida === 30, "readotou", vivos.size, estados(), "frota", JSON.stringify(frota));
    resultado(iscas === 1 && D().getEntities({ families: ["reinonj_rastro"] }).length === 0, "isca velha removida, eram", iscas);
  },
  async natural() {
    const p = await jogador(0, Y, 0); forte(p); cfg.natural = true; const t = await ate(() => vivos.size >= 3, 700); const d = perto(p);
    resultado(t >= 0 && d > 12 && vivos.size <= cfg.limite / 2 + 5, "nasceram sozinhos", vivos.size, "a", d.toFixed(0), "blocos em", t); limpa(); world.setTimeOfDay(3000); await espera(540); resultado(vivos.size === 0, "de dia não nasce"); p.isSneaking = true; const s = nasceEsquadrao("minecraft:overworld", { x: 25, y: Y, z: 0.5 }, [{ papel: "soldado", era: 0 }, { papel: "soldado", era: 1 }], null); await espera(20); const q = await ate(() => s.membros.size < 2, 500); resultado(q >= 0 && s.membros.size === 1 && s.membros.values().next().value.era === 1, "sol: sem capacete queimou em", q, "e o de capacete segue vivo");
  },
  async horda() {
    const p = await jogador(0, Y, 0); forte(p); cfg.limite = 16; const j = jogadores().find((x) => x.id === p.id); comecaHorda(j, 30); let max = 0;
    const t = await ate(() => { max = Math.max(max, vivos.size); for (const m of [...vivos.values()]) if (m.e.isValid && Math.hypot(m.e.location.x, m.e.location.z) < 5) m.e.kill(); return hordaResta() === 0 && vivos.size === 0; }, 1900);
    resultado(t >= 0 && max <= 16, "30 mobs em ondas, pico", max, "de 16, fim em", t); resultado(limpa() >= 0 && D().getEntities({ families: ["reinonj_rastro"] }).length === 0, "nenhuma isca sobrou");
  },
  async medidor() {
    const p = await jogador(0, Y, 0); p.getComponent("health"); let fim = false;
    comecaTeste(p, (q, res, lim) => { resultado(res.length === 4 && !D().getEntities({ type: "reinonj:zumbi" }).length, "limite", lim, JSON.stringify(res)); diz(relatorio(res, lim, p).replace(/§./g, "").replace(/\n/g, " | ")); fim = true; }, [0, 24, 48]);
    await ate(() => fim, 2400, 20);
  },
};
world.afterEvents.worldLoad.subscribe(() => system.runTimeout(async () => {
  cfg.natural = false; cfg.limite = 40; world.setTimeOfDay(18000); world.gameRules.doMobSpawning = false; world.gameRules.doDayLightCycle = false;
  D().runCommand("tickingarea add circle 0 0 0 4 t"); await espera(20);
  try { await C[CENARIO](); } catch (e) { diz("FALHOU exceção", e, e.stack); }
  console.warn("FIM_TESTE");
}, 60));
