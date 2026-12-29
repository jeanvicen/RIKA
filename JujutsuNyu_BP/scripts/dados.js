// Jujutsu Nyu · tabelas do universo
import { COR } from './util.js';

export const CLAS = {
  astral: { nome: 'Véu Astral', cor: COR.astral, c: '§9', tema: 'gravidade e constelações', forte: 'Puxa, esmaga e para golpes no ar com o próprio peso do céu.', fraco: 'O casulo bebe energia; a Adaga Fura-Véu passa por ele.', dom: 'astral', vida: 0, ener: 1.2 },
  tear: { nome: 'Tear Carmesim', cor: COR.rubro, c: '§4', tema: 'fios que cortam tudo', forte: 'O clã que mais decepa membros. Cortes à distância e costura de feridas.', fraco: 'Pouca defesa: vive de acertar primeiro.', dom: 'tear', vida: 0, ener: 1 },
  mascara: { nome: 'Domador de Máscaras', cor: COR.roxo, c: '§5', tema: 'captura e invoca maldições', forte: 'Sela maldições derrotadas em máscaras, invoca e veste o poder delas.', fraco: 'Sem maldições seladas, luta quase de mão vazia.', dom: 'mascara', vida: 1, ener: 1 },
  carrilhao: { nome: 'Guardião do Carrilhão', cor: COR.bronze, c: '§6', tema: 'adaptação pelos sinos', forte: 'Cada tipo de golpe que recebe machuca menos. Vira o Colosso.', fraco: 'Lento, e a adaptação zera ao trocar muito de inimigo.', dom: 'carrilhao', vida: 3, ener: .9 },
  tinta: { nome: 'Escriba de Tinta', cor: COR.tinta, c: '§8', tema: 'ordens que o mundo obedece', forte: 'PARE. CAIA. DURMA. A palavra escrita vira lei.', fraco: 'Ordens pesadas rasgam a garganta do próprio escriba.', dom: 'tinta', vida: 0, ener: 1.1 },
  forja: { nome: 'Ferreiro Solar', cor: COR.fogo, c: '§6', tema: 'fogo do meio-dia', forte: 'Dano em área absurdo e chamas que não largam.', fraco: 'Fraco dentro d’água e na chuva.', dom: 'forja', vida: 1, ener: 1 },
  errante: { nome: 'Lâmina Errante', cor: COR.lua, c: '§7', tema: 'corpo sobre-humano, zero energia', forte: 'Fôlego que recarrega sozinho, velocidade e todas as armas batem mais forte.', fraco: 'Não usa energia amaldiçoada: nada de barreira.', dom: 'errante', vida: 3, ener: .8 },
  lanterna: { nome: 'Lanterneiro', cor: COR.ouro, c: '§e', tema: 'lobos de luz e lanternas', forte: 'Matilha, teleporte entre lanternas e luz que cega.', fraco: 'Depende dos lobos; sozinho apanha.', dom: 'lanterna', vida: 1, ener: 1 },
  livre: { nome: 'Sem Clã', cor: COR.branco, c: '§f', tema: 'o básico bem feito', forte: 'Quantos jogadores quiserem podem ser Sem Clã.', fraco: 'Não tem expansão de domínio.', dom: null, vida: 1, ener: 1 },
  demo: { nome: 'Demo', cor: COR.rosa, c: '§d', tema: 'Rei Nyu, maldição classe Z da natureza', forte: 'Tudo.', fraco: 'Nada.', dom: 'sakura', vida: 5, ener: 99 },
};
export const ESCOLHA = ['astral', 'tear', 'mascara', 'carrilhao', 'tinta', 'forja', 'errante', 'lanterna', 'livre'];
export const MEMBROS = { bd: 'braço direito', be: 'braço esquerdo', pd: 'perna direita', pe: 'perna esquerda' };
export const MEMBRO_ANIM = { bd: 'bracoD', be: 'bracoE', pd: 'pernaD', pe: 'pernaE' };
export const RANKS = ['Verme', 'Servo', 'Presa', 'Garra', 'Colmilho', 'Cauda', 'Mão do Rei'];
export const FASES = [
  { n: 'Calmo', d: 'Só o Nyu enrolado no pescoço.', forca: 0, vel: 0 }, { n: 'Raiva', d: 'Uma aura vermelha começa a vazar.', forca: 1, vel: 1 }, { n: 'Primeira Cauda', d: 'Uma cauda de chama balança atrás de você.', forca: 2, vel: 2 },
  { n: 'Cinco Caudas', d: 'A aura cobre a cabeça.', forca: 3, vel: 3 }, { n: 'Dez Caudas', d: 'Garras de aura. Você corre de quatro.', forca: 4, vel: 5 }, { n: 'Raposa das Cem Caudas', d: 'A forma final, gigantesca.', forca: 6, vel: 0 }];
export const MALD = {
  pinguelo: { nome: 'Pinguelo', cl: 'C', xp: 15 }, larva: { nome: 'Larva', cl: 'C', xp: 8 }, fiapo: { nome: 'Fiapo', cl: 'B', xp: 40 }, carpideira: { nome: 'Carpideira', cl: 'A', xp: 130 }, garganta: { nome: 'Garganta', cl: 'A', xp: 140 },
  carrilhao: { nome: 'Carrilhão Maldito', cl: 'S', xp: 520 }, afogado: { nome: 'Afogado Coroado', cl: 'S', xp: 500 }, rainha: { nome: 'Rainha Oca', cl: 'Z', xp: 2200 },
};
export const corClasse = { C: '§7', B: '§a', A: '§b', S: '§6', Z: '§c' };
/** teto de dano por golpe, em fração da vida máxima do alvo */
export const TETO = { C: 1, B: .6, A: .3, S: .1, Z: .05 };
export const classeDe = e => MALD[e.typeId.replace('nyu:', '')]?.cl;
export const classeJogador = s => s.cla === 'demo' ? 'Z' : s.nivel >= 45 ? 'S' : s.nivel >= 28 ? 'A' : s.nivel >= 12 ? 'B' : 'C';
