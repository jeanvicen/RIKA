// O que cada mob ensina pra espada. Pra incluir um mob: uma linha em MOBS com os poderes dele (os ids estão em PODERES).

/* quando: "sempre" (efeito com a espada na mão), "golpe" (em quem a espada acerta) ou "usar" (botão de usar; o código fica em poderes.js) */
export const PODERES = {
  // sempre: [efeito, nível do efeito, sobe um nível quando a espada passa do 60?]
  couro: { nome: "Couro Duro", quando: "sempre", efeito: ["resistance", 0, true] },
  folego: { nome: "Fôlego do Mar", quando: "sempre", efeito: ["water_breathing", 0] },
  brasa: { nome: "Sangue de Lava", quando: "sempre", efeito: ["fire_resistance", 0] },
  olhos: { nome: "Olhos da Noite", quando: "sempre", efeito: ["night_vision", 0] },
  galope: { nome: "Galope", quando: "sempre", efeito: ["speed", 0, true] },
  salto: { nome: "Salto", quando: "sempre", efeito: ["jump_boost", 1, true] },
  forca: { nome: "Força Bruta", quando: "sempre", efeito: ["strength", 0, true] },
  pressa: { nome: "Garras Rápidas", quando: "sempre", efeito: ["haste", 1] },
  cura: { nome: "Coração Vivo", quando: "sempre", efeito: ["regeneration", 0, true] },
  fartura: { nome: "Fartura", quando: "sempre" },
  pluma: { nome: "Queda de Pluma", quando: "sempre" },
  // golpe: [efeito, segundos, nível]
  gelo: { nome: "Toque Gelado", quando: "golpe", efeito: ["slowness", 4, 1] },
  veneno: { nome: "Veneno", quando: "golpe", efeito: ["poison", 5, 1] },
  definhar: { nome: "Definhar", quando: "golpe", efeito: ["wither", 5, 1] },
  fome: { nome: "Fome do Deserto", quando: "golpe", efeito: ["weakness", 6, 0] },
  teia: { nome: "Teia", quando: "golpe", efeito: ["slowness", 2, 4] },
  chamas: { nome: "Lâmina em Chamas", quando: "golpe", fogo: 5 },
  // usar: recarga em segundos
  bolafogo: { nome: "Bolas de Fogo", quando: "usar", recarga: 4 },
  meteoro: { nome: "Bola do Ghast", quando: "usar", recarga: 8 },
  explosao: { nome: "Explosão do Creeper", quando: "usar", recarga: 8 },
  teleporte: { nome: "Passo do Enderman", quando: "usar", recarga: 2 },
  flechas: { nome: "Rajada de Flechas", quando: "usar", recarga: 4 },
  presas: { nome: "Presas da Terra", quando: "usar", recarga: 6 },
  sonico: { nome: "Grito do Warden", quando: "usar", recarga: 12 },
  cranio: { nome: "Crânios do Wither", quando: "usar", recarga: 8 },
  sopro: { nome: "Sopro do Dragão", quando: "usar", recarga: 14 },
  vento: { nome: "Salto do Breeze", quando: "usar", recarga: 4 },
  levitar: { nome: "Levitar", quando: "usar", recarga: 9 },
  raio: { nome: "Olhar do Guardião", quando: "usar", recarga: 6 },
  pocao: { nome: "Caldeirão da Bruxa", quando: "usar", recarga: 12 },
  investida: { nome: "Investida", quando: "usar", recarga: 5 }
};

export const MOBS = {
  // mortos-vivos
  zombie: ["couro"], zombie_villager: ["couro"], zombie_villager_v2: ["couro"], husk: ["fome"], drowned: ["folego"], zombie_pigman: ["brasa"],
  zombie_horse: ["galope"], zombie_nautilus: ["folego"], skeleton: ["flechas"], stray: ["gelo", "flechas"], bogged: ["veneno", "flechas"], parched: ["fome", "flechas"],
  wither_skeleton: ["definhar"], skeleton_horse: ["galope"], camel_husk: ["investida"], phantom: ["olhos", "pluma"], frostbite: ["gelo"],
  // monstros
  creeper: ["explosao"], spider: ["teia", "olhos"], cave_spider: ["veneno"], enderman: ["teleporte"], endermite: ["pressa"], silverfish: ["pressa"],
  slime: ["salto"], magma_cube: ["brasa", "salto"], sulfur_cube: ["salto"], blaze: ["bolafogo", "chamas"], ghast: ["meteoro"], breeze: ["vento"], creaking: ["forca"],
  witch: ["pocao"], evocation_illager: ["presas"], vindicator: ["forca"], pillager: ["flechas"], ravager: ["investida"], vex: ["pressa"],
  guardian: ["raio"], elder_guardian: ["raio", "folego"], shulker: ["levitar", "couro"], piglin: ["brasa"], piglin_brute: ["forca"], hoglin: ["investida"], zoglin: ["investida"],
  // chefes
  warden: ["sonico"], wither: ["cranio", "definhar"], ender_dragon: ["sopro"],
  // bichos
  cow: ["fartura"], pig: ["fartura"], sheep: ["fartura"], mooshroom: ["fartura"], sniffer: ["fartura"], chicken: ["pluma"], parrot: ["pluma"], allay: ["pluma"], happy_ghast: ["pluma"],
  bee: ["veneno"], rabbit: ["salto"], frog: ["salto"], goat: ["investida"], horse: ["galope"], donkey: ["galope"], mule: ["galope"], camel: ["galope"], llama: ["galope"], trader_llama: ["galope"],
  wolf: ["galope"], fox: ["olhos"], cat: ["olhos"], ocelot: ["olhos"], bat: ["olhos"], panda: ["forca"], polar_bear: ["forca"], armadillo: ["couro"], turtle: ["couro", "folego"], strider: ["brasa"],
  cod: ["folego"], salmon: ["folego"], tropicalfish: ["folego"], pufferfish: ["veneno"], tadpole: ["folego"], squid: ["folego"], glow_squid: ["folego", "olhos"], dolphin: ["folego"], nautilus: ["folego"], axolotl: ["cura", "folego"],
  iron_golem: ["forca"], snow_golem: ["gelo"], copper_golem: ["couro"],
  // gente
  villager: ["cura"], villager_v2: ["cura"], wandering_trader: ["cura"], player: ["cura"]
};

/* mob de outro mod: a família dele decide o poder; sem nada parecido, vira Força Bruta */
const FAMILIAS = [["zombie", "couro"], ["skeleton", "flechas"], ["creeper", "explosao"], ["arthropod", "veneno"], ["undead", "definhar"], ["illager", "forca"], ["fish", "folego"], ["aquatic", "folego"], ["villager", "cura"], ["animal", "fartura"]];
export function poderesDe(tipo, familias = []) {
  const v = tipo.startsWith("minecraft:") ? MOBS[tipo.slice(10)] : undefined;
  return v ?? [FAMILIAS.find(([f]) => familias.includes(f))?.[1] ?? "forca"];
}

// ---- crescimento: começa em 1 de dano e chega a 30 no nível 100
export const NIVEL_MAX = 100;
export const almasPara = (n) => Math.round(1.5 * (n - 1) + 0.05 * (n - 1) ** 2);   // nível 2 = 2 almas, nível 100 = 639
export function nivelDe(almas) { let n = 1; while (n < NIVEL_MAX && almas >= almasPara(n + 1)) n++; return n; }
export const danoDe = (nivel) => 1 + Math.floor(((nivel - 1) * 29) / (NIVEL_MAX - 1));
export const almasDoMob = (vidaMax) => Math.min(60, Math.max(1, Math.ceil(vidaMax / 10)));   // galinha 1, zumbi 2, golem 10, warden 50
export const rouboDe = (nivel) => 0.2 + (0.3 * (nivel - 1)) / (NIVEL_MAX - 1);   // suga de 20% a 50% do dano
