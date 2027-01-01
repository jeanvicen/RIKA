// Comandos de admin (/frutasnj:...) e o painel com os mesmos botões.
import { system, CommandPermissionLevel as L, CustomCommandParamType as T, CustomCommandStatus as S, ItemStack } from "@minecraft/server";
import { NS, J, roda, salva, entrega, conta } from "./base.js";
import { come, perde, cuidaOrbe } from "./orbe.js";
import { arvore } from "./mundo.js";
import { solta } from "./golpes.js";
import { extras, lista, menuDiario } from "./menu.js";
import { FRUTAS } from "../dados/golpes.js";
import { chefe, CHEFES } from "../piratas/chefes.js";
const IDS = Object.keys(FRUTAS);
export const ACOES = {
  dar: (p, f) => { if (J(p).d.f) perde(p); come(p, f); }, tirar: (p) => { perde(p); conta(p, "Sua fruta foi removida."); }, nivel: (p, n) => { const d = J(p).d; d.n = Math.max(1, Math.min(100, n)); d.xp = 0; J(p).cd = {}; salva(p); }, item: (p, f) => entrega(p, new ItemStack(NS + "fruta_" + f, 1)),
  haki: (p, n) => { const x = Math.max(0, Math.min(50, n)) ** 2 * 10, d = J(p).d; d.h = { a: x, o: x, r: x }; J(p).gas = 100; salva(p); }, berries: (p, n) => { for (let k = Math.min(2304, n); k > 0; k -= 64) entrega(p, new ItemStack(NS + "berry", Math.min(64, k))); }, recarga: (p) => { J(p).cd = {}; J(p).gas = 100; },
  golpe: (p, id) => { const m = solta(p, id, true); if (m.trim()) conta(p, "§c" + m); return m; },
  chefe: (p, c) => chefe(p.dimension, { x: p.location.x + 6, y: p.location.y + 1, z: p.location.z }, c), arvore: (p) => { for (let k = 0; k < 30; k++) { const a = arvore(p.dimension, Math.floor(p.location.x) + 5 + Math.floor(Math.random() * 8), Math.floor(p.location.z) - 6 + Math.floor(Math.random() * 12)); if (a) return conta(p, `Árvore em ${a.pos.x} ${a.pos.y} ${a.pos.z}`); } conta(p, "Não achei chão natural por aqui."); },
};
system.beforeEvents.startup.subscribe(({ customCommandRegistry: R }) => {
  R.registerEnum(NS + "fruta", IDS); R.registerEnum(NS + "chefes", ["rubra", "ferrugem", "abissal"]);
  const J1 = { name: "jogador", type: T.PlayerSelector }, F = { name: NS + "fruta", type: T.Enum }, N = { name: "valor", type: T.Integer };
  const cmd = (name, description, par, f) => R.registerCommand({ name: NS + name, description, permissionLevel: L.GameDirectors, cheatsRequired: false, mandatoryParameters: par }, (o, ...a) => { system.run(() => roda("comando " + name, () => f(o, ...a))); return { status: S.Success, message: "Feito." }; });
  cmd("dar", "Dá uma Fruta do Diabo pronta (troca a atual)", [J1, F], (o, l, f) => l.forEach((p) => ACOES.dar(p, f))); cmd("tirar", "Remove a fruta do jogador", [J1], (o, l) => l.forEach((p) => ACOES.tirar(p))); cmd("item", "Dá a fruta como item, para comer", [J1, F], (o, l, f) => l.forEach((p) => ACOES.item(p, f)));
  cmd("nivel", "Muda a maestria (1 a 100)", [J1, N], (o, l, n) => l.forEach((p) => ACOES.nivel(p, n))); cmd("haki", "Muda os três Hakis (0 a 50)", [J1, N], (o, l, n) => l.forEach((p) => ACOES.haki(p, n))); cmd("berries", "Dá Berries", [J1, N], (o, l, n) => l.forEach((p) => ACOES.berries(p, n))); cmd("golpe", "Solta um golpe sem recarga nem maestria (para testar)", [J1, { name: "golpe", type: T.String }], (o, l, g) => l.forEach((p) => ACOES.golpe(p, g))); cmd("recarga", "Zera recargas", [J1], (o, l) => l.forEach((p) => ACOES.recarga(p)));
  const eu = (o, f) => { const p = o.sourceEntity ?? o.initiator; if (p?.typeId === "minecraft:player") f(p); }; cmd("chefe", "Chama um chefe pirata", [{ name: NS + "chefes", type: T.Enum }], (o, c) => eu(o, (p) => ACOES.chefe(p, c))); cmd("arvore", "Planta uma árvore de fruta por perto", [], (o) => eu(o, (p) => ACOES.arvore(p))); cmd("painel", "Abre o painel de admin", [], (o) => eu(o, painel));
});
const escolhe = (p, f) => lista(p, "Qual fruta?", "", IDS.map((i) => [FRUTAS[i].nome, `textures/frutasnj/item/fruta_${i}`, () => f(i)]), () => painel(p));
export function painel(p) {
  const d = J(p).d; lista(p, "Admin", "§7Atua em você. Para outros jogadores, use os comandos /frutasnj:", [["Ganhar fruta", "g_flor", () => escolhe(p, (i) => ACOES.dar(p, i))], ["Pegar fruta (item)", "g_flor", () => escolhe(p, (i) => ACOES.item(p, i))], ["Remover minha fruta", "g_troca", () => ACOES.tirar(p)], ["Maestria 50", "g_estrela", () => ACOES.nivel(p, 50)], ["Maestria 100", "g_estrela", () => ACOES.nivel(p, 100)], ["Haki 20", "g_olho", () => ACOES.haki(p, 20)], ["Zerar recargas", "g_troca", () => ACOES.recarga(p)], ["Árvore de fruta aqui", "g_flor", () => ACOES.arvore(p)], ...CHEFES.map(([id, n]) => ["Chefe: " + n, "g_caveira", () => ACOES.chefe(p, id)]), ["512 Berries", "g_moeda", () => ACOES.berries(p, 512)]], () => menuDiario(p));
}
extras.admin = painel;
