import { world, MemoryTier } from '@minecraft/server';

export const NS = 'kurokami';
export const KATANA = 'kurokami:katana';

export const GRUPOS = [{ id: 'feiticaria', nome: 'Feitiçaria' }, { id: 'cosmos', nome: 'Cosmos' }, { id: 'arsenal', nome: 'Arsenal' }];

/**
 * golpes: nome e recarga (s) de cada técnica. estagios: ticks segurando para os níveis 1, 2 e 3.
 * agacha = o poder tem técnica agachado (então agachar + usar não abre o menu).
 */
export const PODERES = [
  { id: 'purple', nome: 'Roxo Vazio', grupo: 'feiticaria', cor: 0, agacha: true, estagios: [14, 30, 52], uso: 'Toque: Azul · Segure: Vermelho · Com o Azul no ar, segure: ROXO · Agachado: Horizonte',
    golpes: { azul: ['Azul', 5], vermelho: ['Vermelho', 6], roxo: ['Roxo Vazio', 25], horizonte: ['Horizonte', 0] } },
  { id: 'shrine', nome: 'Santuário Carmesim', grupo: 'feiticaria', cor: 2, agacha: true, estagios: [14, 26, 40], uso: 'Toque: Rasgo · Segure: Retalhar · Agachado: Santuário · Agachado e segure: Corte do Mundo',
    golpes: { rasgo: ['Rasgo', 1.2], retalhar: ['Retalhar', 8], santuario: ['Santuário', 0], mundo: ['Corte do Mundo', 25] } },
  { id: 'fuga', nome: 'Fuga', grupo: 'feiticaria', cor: 4, estagios: [16, 40, 70], uso: 'Segure para puxar o arco de fogo e solte',
    golpes: { usar: ['Fuga', 12] } },
  { id: 'ice', nome: 'Domínio de Gelo', grupo: 'feiticaria', cor: 3, agacha: true, estagios: [14, 26, 40], uso: 'Toque: Lança · Segure: Aura · Agachado: Corte · Agachado e segure: Domo',
    golpes: { lanca: ['Lança', 2], aura: ['Aura', 10], corte: ['Corte de Gelo', 5], domo: ['Domo', 0] } },
  { id: 'path', nome: 'Caminho Espacial', grupo: 'feiticaria', cor: 1, agacha: true, uso: 'Use mirando a montanha: Caminho · Agachado: Ponte',
    golpes: { caminho: ['Caminho', 10], ponte: ['Ponte', 6] } },
  { id: 'supernova', nome: 'Supernova', grupo: 'cosmos', cor: 5, estagios: [15, 45, 90], auto: 140, uso: 'A mira trava ao apertar. Segure para crescer a estrela (dispara sozinha em 7s)',
    golpes: { usar: ['Supernova', 20] } },
  { id: 'singularity', nome: 'Singularidade', grupo: 'cosmos', cor: 1, estagios: [12, 30, 55], uso: 'Segure para engolir o terreno e solte para lançar',
    golpes: { usar: ['Singularidade', 16] } },
  { id: 'atomic', nome: 'Eu Sou Atômico', grupo: 'cosmos', cor: 0, estagios: [20, 70, 140], uso: 'Segure para juntar energia e solte. Quanto mais, pior (para eles)',
    golpes: { usar: ['Eu Sou Atômico', 45] } },
  { id: 'gate', nome: 'Portão Silencioso', grupo: 'cosmos', cor: 7, estagios: [14, 30, 50], uso: 'Segure e solte: o portão abre onde você mirou',
    golpes: { usar: ['Portão Silencioso', 25] } },
  { id: 'swords', nome: 'Chuva de Espadas', grupo: 'arsenal', cor: 6, estagios: [12, 28, 48], uso: 'Segure para invocar as espadas e solte',
    golpes: { usar: ['Chuva de Espadas', 14] } },
  { id: 'drill', nome: 'Broca de Terra', grupo: 'arsenal', cor: 6, estagios: [16, 38, 62], uso: 'Segure para formar a broca e solte',
    golpes: { usar: ['Broca de Terra', 12] } },
  { id: 'cannon', nome: 'Canhão de Pedra', grupo: 'arsenal', cor: 7, estagios: [16, 40, 68], uso: 'Segure para juntar a rocha e solte',
    golpes: { usar: ['Canhão de Pedra', 9] } },
  { id: 'dominion', nome: 'Domínio dos Blocos', grupo: 'arsenal', cor: 8, agacha: true, uso: 'Use: juntar e atirar blocos · Agachado e segure: rajada · Pule 2x: asas · Agachado + pulo: pilar',
    golpes: { juntar: ['Juntar', 4], atirar: ['Atirar', 0], rajada: ['Rajada', 1], asas: ['Asas', 6], pilar: ['Pilar', 5] } },
];
export const PODER = Object.fromEntries(PODERES.map(p => [p.id, p]));

/** cor -> tom usado nas partículas (a mesma ordem das paletas das texturas) */
export const TOM = [[.62, .24, 1], [.2, .56, 1], [1, .13, .12], [.45, .86, 1], [1, .45, .08], [1, .38, .74], [1, .76, .22], [.86, .94, 1], [.32, .94, .6]];
/** cor da terra por tema de terreno */
export const TOM_TERRA = [[.5, .4, .3], [.84, .76, .55], [.42, .17, .16], [.82, .82, .58], [.86, .92, .98], [.32, .32, .36]];

/** Configurações de mundo (valem para todos). */
const MUNDO = { terreno: 'natural', pvp: false, recargas: true };
/** Configurações de cada jogador. */
const PESSOAL = { qualidade: 'auto', camera: true, tremor: true, alvos: 'inimigos', tempoDominio: 0 };

function ler(alvo, chave, padrao) {
  try { return { ...padrao, ...JSON.parse(String(alvo.getDynamicProperty(chave) ?? '{}')) }; } catch { return { ...padrao }; }
}
/** @type {typeof MUNDO|undefined} */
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
