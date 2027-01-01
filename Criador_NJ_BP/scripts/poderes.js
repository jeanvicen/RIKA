// A lista dos quinze poderes. Cada modo: id, nome, recarga em segundos e a função.
// A função devolve: false = não deu (faltou alvo), null = ela mesma explicou o motivo, "livre" = sem recarga, resto = valeu.
import { N, T, tentar, barra, som } from "./base.js";
import { criacao, realidade, espaco, teleporte, materia } from "./cosmos.js";
import { parar, tempoParado, acelerar, desacelerar, voltar } from "./tempo.js";
import { energia, apagar, gravidade, barreira, julgamento, silenciados } from "./forca.js";
import { onisciencia, vida, temLeviata, morte, ilusao } from "./vida.js";

const m = (id, nome, recarga, f, dica) => ({ id, nome, recarga, f, dica });
export const PODERES = [
  { id: "criacao", nome: "Criação Absoluta", modos: [m("planeta", "Criar planeta", 12, criacao.planeta, "Um planeta de blocos nasce no céu"), m("estrela", "Criar estrela", 45, criacao.estrela, "Um sol que ilumina e queima mortos-vivos por 40 s"), m("materia", "Criar matéria", 1, criacao.materia, "Escolha um bloco e receba a pilha"), m("universo", "Criar universo", 10, criacao.universo, "Uma galáxia nasce e leva você pra Gênesis")] },
  { id: "realidade", nome: "Manipulação da Realidade", modos: [m("dia", "Virar dia", 3, realidade.dia, "Sol e céu limpo"), m("noite", "Virar noite", 3, realidade.noite, "Meia-noite agora"), m("tempestade", "Tempestade", 3, realidade.tempestade, "Chuva e trovão"), m("jardim", "Mundo jardim", 5, realidade.jardim, "O chão em volta floresce"), m("inverno", "Mundo inverno", 5, realidade.inverno, "Neve e gelo"), m("inferno", "Mundo inferno", 5, realidade.inferno, "Nether em volta de você"), m("cosmos", "Mundo cosmos", 5, realidade.cosmos, "O chão vira espaço")] },
  { id: "tempo", nome: "Controle do Tempo", modos: [m("parar", "Parar o tempo", 20, parar, "12 s com tudo congelado em 40 blocos"), m("voltar", "Voltar no tempo", 6, voltar, "Volta 10 s e refaz o último cenário destruído"), m("acelerar", "Acelerar", 25, acelerar, "O dia corre, a plantação cresce e você voa baixo"), m("desacelerar", "Desacelerar", 20, desacelerar, "Inimigos e flechas em câmera lenta")] },
  { id: "espaco", nome: "Manipulação Espacial", modos: [m("portal", "Abrir portal", 1, espaco.portal, "Abra dois e passe de um pro outro"), m("trocar", "Trocar de lugar", 3, espaco.trocar, "Você e o alvo trocam de posição"), m("puxar", "Dobrar o espaço", 6, espaco.puxar, "Todos os inimigos aparecem na sua frente"), m("genesis", "Dimensão Gênesis", 5, espaco.genesis, "Entra na sua dimensão ou volta dela")] },
  { id: "energia", nome: "Energia Divina", modos: [m("montanha", "Destruir montanha", 3, energia.montanha, "Um raio que atravessa a pedra"), m("planeta", "Destruir planeta", 9, energia.planeta, "Uma esfera que abre uma cratera de 24 blocos"), m("universo", "Destruir universo", 30, energia.universo, "Carrega 3 s e abre 42 blocos. Saia de perto!")] },
  { id: "apagar", nome: "Apagamento da Existência", modos: [m("criatura", "Apagar criatura", 3, apagar.criatura, "Ela não morre, deixa de existir"), m("objeto", "Apagar objeto", 2, apagar.objeto, "Some com um cubo de 7 blocos"), m("poderes", "Apagar poderes", 15, apagar.poderes, "Tira efeitos e força de quem está perto"), m("dimensao", "Apagar dimensão", 10, apagar.dimensao, "Fecha portais e buracos negros, expulsa da Gênesis")] },
  { id: "gravidade", nome: "Controle Gravitacional", modos: [m("esmagar", "Gravidade infinita", 10, gravidade.esmagar, "Esmaga quem está onde você olha"), m("flutuar", "Tirar a gravidade", 14, gravidade.flutuar, "Inimigos e planetas flutuam"), m("buraco", "Buraco negro", 25, gravidade.buraco, "Engole tudo por 7 s. Até você")] },
  { id: "onisciencia", nome: "Onisciência", modos: [m("ver", "Ver tudo", 30, onisciencia.ver, "Seres e minérios através das paredes"), m("prever", "Prever o futuro", 30, onisciencia.prever, "Desvia dos próximos 3 golpes")] },
  { id: "teleporte", nome: "Teletransporte Absoluto", modos: [m("olhar", "Onde eu olho", .5, teleporte.olhar, "Até 160 blocos"), m("lugar", "Ir a um lugar", 1, teleporte.lugar, "Lugares guardados, cama, onde morreu"), m("pessoa", "Ir até alguém", 1, teleporte.pessoa, "Qualquer jogador, em qualquer dimensão")] },
  { id: "materia", nome: "Manipulação da Matéria", modos: [m("ouro", "Virar ouro", 2, materia.ouro, "Até 96 blocos iguais ligados"), m("diamante", "Virar diamante", 2, materia.diamante, "Até 96 blocos iguais ligados"), m("vidro", "Virar vidro", 2, materia.vidro, "Até 96 blocos iguais ligados"), m("obsidiana", "Virar obsidiana", 2, materia.obsidiana, "Até 96 blocos iguais ligados"), m("agua", "Virar água", 2, materia.agua, "Até 96 blocos iguais ligados"), m("bicho", "Virar bicho", 3, materia.bicho, "O monstro vira uma galinha, um coelho...")] },
  { id: "vida", nome: "Criação de Vida", modos: [m("guardiao", "Guardião Estelar", 15, vida.guardiao, "Luta do seu lado. Até 4"), m("leviata", "Leviatã Cósmico", 30, vida.leviata, "Dragão do espaço que atira por 2 minutos"), m("animais", "Animais", 5, vida.animais, "Seis bichos sortidos"), m("gente", "Pessoas", 5, vida.gente, "Dois aldeões")] },
  { id: "morte", nome: "Controle da Morte", modos: [m("tirar", "Tirar a vida", 3, morte.tirar, "Um olhar basta"), m("ceifar", "Ceifar todos", 20, morte.ceifar, "Todos os monstros em 20 blocos"), m("devolver", "Devolver a vida", 15, morte.devolver, "Revive quem morreu perto e cura os amigos")] },
  { id: "barreira", nome: "Barreira Divina", modos: [m("cupula", "Cúpula", 35, barreira.cupula, "Aguenta 200 de dano, protege os amigos"), m("pessoal", "Escudo que anda", 25, barreira.pessoal, "Aguenta 90 de dano e segue você")] },
  { id: "ilusao", nome: "Ilusões Absolutas", modos: [m("ecos", "Seis ecos", 20, ilusao.ecos, "Cópias suas distraem os monstros"), m("fim", "Fim do mundo falso", 30, ilusao.fim, "Planetas caem e os monstros brigam entre si")] },
  { id: "julgamento", nome: "Julgamento Divino", modos: [m("julgar", "Julgar", 60, julgamento, "O céu se parte e a luz cobre 56 blocos")] }
];
export const poder = (id) => PODERES.find((q) => q.id === id);
export function ativo(p) { const q = poder(p.getDynamicProperty(N + "poder")) ?? poder("energia"); return [q, q.modos.find((x) => x.id === p.getDynamicProperty(N + "modo_" + q.id)) ?? q.modos[0]]; }
export function escolhe(p, id, modo) { const q = poder(id); if (!q || (modo && !q.modos.some((x) => x.id === modo))) return false; p.setDynamicProperty(N + "poder", id); if (modo) p.setDynamicProperty(N + "modo_" + id, modo); const [a, b] = ativo(p); barra(p, `§6${a.nome} §8| §f${b.nome}`); return true; }

const recargas = new Map(), ocupado = new Set();
export const falta = (p, q, x) => Math.max(0, (recargas.get(`${p.id}/${q.id}/${x.id}`) ?? 0) - T());
/* estes ficam ligados: usar de novo solta ou manda embora, mesmo recarregando */
const LIGADO = { "tempo/parar": tempoParado, "vida/leviata": temLeviata };
export function solta(p) {
  const [q, x] = ativo(p), k = `${p.id}/${q.id}/${x.id}`; if (ocupado.has(k)) return;
  if ((silenciados.get(p.id) ?? 0) > T()) return barra(p, `§8Seus poderes estão apagados: ${Math.ceil((silenciados.get(p.id) - T()) / 20)} s`);
  const t = falta(p, q, x), solto = LIGADO[`${q.id}/${x.id}`]?.(p.id); if (t > 0 && !solto) return barra(p, `§6${x.nome}§7 volta em §f${Math.ceil(t / 20)} s`);
  const fim = (r) => { ocupado.delete(k); if (r === null) return; if (r === false) { if (p.isValid && !["materia", "lugar", "pessoa"].includes(x.id)) barra(p, `§6${x.nome}§7: mire em alguma coisa`); return; } if (r !== "livre") recargas.set(k, T() + x.recarga * 20); };
  const r = tentar(() => x.f(p), false); if (r instanceof Promise) { ocupado.add(k); r.then(fim, (e) => { ocupado.delete(k); console.warn("[Criador] " + e); }); } else fim(r);
}
