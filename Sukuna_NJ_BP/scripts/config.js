// SUKUNA NJ, por @0neajx. Tudo que dá para regular fica aqui.
export const NS = 'njsukuna', MAX = 20, INSTA = '@0neajx';
// dedos: quantos precisa | custo: energia | espera: segundos | segura: carrega enquanto aperta
export const PODERES = {
  desmantelar: { nome: 'Desmantelar', cor: 'f', dedos: 1, custo: 20, espera: 1, segura: true, desc: 'Segure: lâminas voam e cortam o que estiver na frente.' },
  fatiar: { nome: 'Fatiar', cor: 'c', dedos: 2, custo: 12, espera: 0.5, desc: 'Toque: o corte se ajusta à vida do alvo.' },
  chute: { nome: 'Chute do Abismo', cor: '6', dedos: 3, custo: 12, espera: 0.9, desc: 'Toque: joga o alvo pro alto e corta lá em cima.' },
  eclipse: { nome: 'Soco do Eclipse', cor: '4', dedos: 4, custo: 18, espera: 0.6, desc: 'Toque: em sequência fica até 2x mais forte.' },
  teia: { nome: 'Teia da Ruína', cor: 'd', dedos: 6, custo: 45, espera: 6, segura: true, desc: 'Segure: o chão racha em teia e desaba.' },
  sangue: { nome: 'Sangue Renascido', cor: 'a', dedos: 8, custo: 50, espera: 12, desc: 'Toque: recupera um terço da vida em 5 segundos.' },
  flecha: { nome: 'Flecha Infernal', cor: '6', dedos: 10, custo: 90, espera: 14, segura: true, desc: 'Segure: a mais forte de todas. Abre uma cratera.' },
  trovao: { nome: 'Ira do Trovão', cor: 'b', dedos: 12, custo: 45, espera: 5, segura: true, desc: 'Segure: raios caem e pulam de um alvo pro outro.' },
  trono: { nome: 'Trono de Ossos', cor: '4', dedos: 15, custo: 100, espera: 45, segura: true, desc: 'Segure: abre o seu domínio. Ninguém sai.' },
  corte: { nome: 'Corte do Fim', cor: '5', dedos: 18, custo: 110, espera: 16, segura: true, desc: 'Segure: corta tudo até o horizonte.' },
};
export const IDS = Object.keys(PODERES);
export const LIBERA = Object.fromEntries(IDS.map((k) => [k, PODERES[k].dedos]));
export const CARGA = [0, 10, 22, 42];  // ticks segurando para cada nível
export const DANO = {
  desmantelar: [11, 17, 27, 42], fatiar: [38, 26], chute: 58, eclipse: 100, teia: [24, 40, 68, 116],
  flecha: [220, 440, 880, 1760], trovao: [26, 40, 62, 96], trono: 8, corte: [75, 150, 300, 560], sentenca: 42,
};
export const CRATERA = [10, 20, 34, 50];
