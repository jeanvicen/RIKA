import { world, MemoryTier } from '@minecraft/server';

export const NS = 'kurokami';
export const KATANA = 'kurokami:katana';
export const ABISMO = 'kurokami:abismo';

/** cd em segundos. grande = exclusivo (um por vez). trava = ticks em que nenhum outro poder sai. */
export const PODERES = [
  { id: 'corte', nome: 'Corte da Atmosfera', cd: 12, trava: 18, desc: 'Rasga o céu e dispara uma onda de destruição' },
  { id: 'portal', nome: 'Portal do Abismo', cd: 20, trava: 16, desc: 'Suga os inimigos e joga na dimensão escura' },
  { id: 'mil', nome: 'Mil Cortes do Vazio', cd: 8, trava: 52, desc: 'Tempestade de lâminas ao seu redor' },
  { id: 'nucleo', nome: 'Núcleo da Antimatéria', cd: 18, trava: 24, desc: 'Esfera que puxa tudo e explode' },
  { id: 'passo', nome: 'Passo Entre Mundos', cd: 3, trava: 4, desc: 'Teleporte que corta quem estiver no caminho' },
  { id: 'manto', nome: 'Manto do Infinito', cd: 25, trava: 14, desc: 'Escudo dimensional por 12 segundos' },
  { id: 'chuva', nome: 'Chuva de Fendas', cd: 22, trava: 26, desc: 'Lâminas gigantes caem do céu' },
  { id: 'divisor', nome: 'Divisor de Realidades', cd: 14, trava: 18, desc: 'Corte colossal que percorre o terreno' },
  { id: 'dominio', nome: 'Trono do Vazio Absoluto', cd: 0, trava: 64, desc: 'Expansão de Domínio: sem recarga. Use de novo para fechar', grande: true },
  { id: 'apocalipse', nome: 'Apocalipse das Mil Dimensões', cd: 300, trava: 240, desc: 'O golpe final. Tudo some', grande: true },
  { id: 'muralha', nome: 'Muralha do Vazio', cd: 30, trava: 32, desc: 'Ergue uma muralha colossal com portão em volta de você' },
  { id: 'casa', nome: 'Forma de Casa', cd: 4, trava: 6, desc: 'Vira uma casa: quase não toma dano' },
  { id: 'arvore', nome: 'Forma de Árvore', cd: 4, trava: 6, desc: 'Vira uma árvore: regenera vida' },
];
export const PODER = Object.fromEntries(PODERES.map(p => [p.id, p]));

/** Configurações de mundo (valem para todos). */
const MUNDO = { terreno: 'natural', pvp: false };
/** Configurações de cada jogador. */
const PESSOAL = { qualidade: 'auto', camera: true, tremor: true, alvos: 'inimigos', duploPasso: false, tempoDominio: 0, muralha: 24 };

function ler(alvo, chave, padrao) {
  try { return { ...padrao, ...JSON.parse(String(alvo.getDynamicProperty(chave) ?? '{}')) }; } catch { return { ...padrao }; }
}
/** @type {{terreno:string,pvp:boolean}|undefined} */
let cm;
export function cfgMundo() { return cm ??= ler(world, NS + ':cfg', MUNDO); }
export function salvarMundo(v) { cm = { ...cfgMundo(), ...v }; world.setDynamicProperty(NS + ':cfg', JSON.stringify(cm)); }

const cache = new Map();
/** @returns {typeof PESSOAL} */
export function cfg(p) {
  let c = cache.get(p.id);
  if (!c) cache.set(p.id, c = ler(p, NS + ':cfg', PESSOAL));
  return c;
}
export function salvarCfg(p, v) { const c = { ...cfg(p), ...v }; cache.set(p.id, c); p.setDynamicProperty(NS + ':cfg', JSON.stringify(c)); }
export function esquecerCfg(id) { cache.delete(id); }

/** true = celular modesto: menos entidades, menos partículas. */
export function leve(p) {
  const q = cfg(p).qualidade;
  if (q !== 'auto') return q === 'leve';
  try { return p.clientSystemInfo.memoryTier <= MemoryTier.Mid; } catch { return true; }
}
