// Jujutsu Nyu · expansões de domínio e o Reino: dimensão própria, chão infinito que reflete, céu redondo e sentença de morte
import { world, system, EasingType } from '@minecraft/server';
import { tenta, part, som, fx, depois, repetir, agora, soma, sub, vezes, acima, dist, distXZ, ang, plano, vida, jogador, criativo, tremer, titulo, diz, COR, entre, sorte, um, efeito, jogadores, caixa, erro, lim, roda, linha, solo } from './util.js';
import { S, R, demo, maldito, M, salvarJ, salvarMundo } from './estado.js';
import { gesto } from './animacao.js';
import { alvos, ferir, inimigo, ganchos, golpeSeco, donoDoMob } from './combate.js';
import { lista, prender, puxar, empurrar, invocar, projetil, meus } from './motor.js';
import { impacto, talho, ondaCortante } from './poderes.js';
import { cortar, pedaco, limites, curarTudo } from './corpo.js';
import { CLAS, MEMBROS } from './dados.js';

export const DIM = 'nyu:dominios', REINO = 'nyu:reino', ALT = 100, PE = ALT + 1; // o piso ocupa y=100, pisa-se em 101
const CEUS = ['espelho', 'sakura', 'invertido', 'carmesim', 'reino', 'astral', 'tear', 'mascara', 'carrilhao', 'tinta', 'forja', 'errante', 'lanterna'];
const cadaAlvo = (d, r, fn, max = 14) => { const p = d.dono; for (const e of alvos(p, p.location, r, max)) fn(e); };

export const DOM = {
  espelho: { n: 'Céu Espelho', f: 'Aqui em cima também é embaixo', piso: 'espelho', marco: 'lotus', mz: -16, my: .2, cor: COR.branco, raio: 50, t: 90, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 4 === 0) { efeito(p, 'regeneration', 60, 2); cadaAlvo(d, 60, e => { if (jogador(e)) R(e).pesado = agora() + 50; }); } if (i % 8 === 0) { const a = um(alvos(p, p.location, 40)); if (a) { const l = { ...a.location }; part(d.dim, 'clarao', acima(l, 1), { tam: 2 }); talho(p, l, COR.branco, 1.6); ferir(a, 5, { por: p, tipo: 'luz' }); } } } },
  sakura: { n: 'Sakura Eterna', f: 'A natureza ajoelha diante do Rei', piso: 'piso_claro', marco: 'arvore', mz: 0, ilha: 11, cor: COR.rosa, raio: 50, longe: 1100, t: 180, amb: 'chuva_petala', tique(d, i) { const p = d.dono; if (i % 2 === 0) cadaAlvo(d, 60, e => { if (sorte(.45)) { part(d.dim, 'petala_jato', acima(e.location, 2), { n: 12, dir: { x: entre(-1, 1), y: -.4, z: entre(-1, 1) } }); part(d.dim, 'corte_ar', acima(e.location, 1), { cor: COR.rosa }); ferir(e, 1.6, { por: p, tipo: 'corte', leve: true }); } }); if (i % 10 === 0) { const a = um(alvos(p, p.location, 50)); if (a) raizes(p, a, 46); efeito(p, 'regeneration', 110, 3); for (const q of d.dim.getPlayers({ location: p.location, maxDistance: 60 })) if (q.id !== p.id && !inimigo(p, q)) efeito(q, 'regeneration', 110, 1); } } },
  invertido: { n: 'Santuário Invertido', f: 'O chão esqueceu para que lado fica', piso: 'piso_escuro', marco: 'santuario', mz: -14, my: 24, cor: COR.roxo, raio: 50, t: 100, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 14 === 0) { som(d.dim, 'mob.warden.sonic_charge', p.location, 1.4, .5); cadaAlvo(d, 60, e => { efeito(e, 'levitation', 34, 5); part(d.dim, 'anel', acima(e.location, .2), { cor: COR.roxo, tam: 2 }); depois(36, () => { if (!e.isValid) return; tenta(() => e.applyKnockback({ x: 0, z: 0 }, -2.2)); depois(6, () => e.isValid && impacto(p, e.location, 2.6, 8, { cor: COR.roxo, sobe: .1, kb: .1 })); }); }); } } },
  carmesim: { n: 'Coração Carmesim', f: 'Tudo que sangra me pertence', piso: 'piso_rubro', marco: 'coracao', mz: -12, ilha: 6, ilhaB: 'carne', cor: COR.sangue, raio: 50, t: 100, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 4 === 0) { som(d.dim, 'mob.warden.heartbeat', p.location, 2, .6); const c = soma(d.c, { x: 0, y: 1.2, z: -12 }); part(d.dim, 'anel', c, { cor: COR.sangue, tam: 26, vida: 1 }); let q = 0; cadaAlvo(d, 60, e => { q += ferir(e, 2.6, { por: p, tipo: 'sangue', leve: true }); part(d.dim, 'sangue', acima(e.location, 1), { n: 12, dir: vezes(sub(p.location, e.location), .1), vel: 8 }); }); const h = vida(p); if (h && q) tenta(() => h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + q * .6))); } } },
  astral: { n: 'Observatório Sem Fim', f: 'Cada estrela aqui tem o seu nome', piso: 'espelho', marco: 'armila', mz: -22, cor: COR.astral, raio: 50, t: 75, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 3 === 0) cadaAlvo(d, 60, e => { efeito(e, 'slowness', 40, 2); part(d.dim, 'estrela', acima(e.location, 2), { cor: COR.astral, n: 3 }); }); if (i % 5 === 0) { const a = um(alvos(p, p.location, 50)); if (a) { const l = { ...a.location }; part(d.dim, 'anel', acima(l, .1), { cor: COR.astral, tam: 3 }); depois(12, () => { fx(d.dim, 'pilar', l, { cor: COR.astral, esc: .9 }); impacto(p, l, 3, 7, { cor: COR.astral, tipo: 'astral', kb: .4 }); }); } } } },
  tear: { n: 'Tear das Mil Lâminas', f: 'Mil fios, um só nó', piso: 'piso_rubro', marco: 'tear', mz: -20, cor: COR.rubro, raio: 64, t: 75, amb: 'ambiente', rapido: true, tique(d, i) { const p = d.dono, l = alvos(p, p.location, 80, 16); for (const e of l) { if (sorte(.6)) { talho(p, acima(e.location, entre(-.6, .6)), i % 2 ? COR.rubro : COR.branco, entre(.8, 1.7), entre(-180, 180)); ferir(e, 1.5, { por: p, tipo: 'corte', leve: true, membro: sorte(.012) }); } } const c = soma(p.location, { x: entre(-18, 18), y: entre(0, 6), z: entre(-18, 18) }); part(d.dim, 'corte_ar', c, { cor: COR.rubro, tam: entre(2, 5) }); if (i % 6 === 0) som(d.dim, 'item.trident.throw', c, .7, entre(.9, 1.6)); } },
  mascara: { n: 'Teatro das Máscaras', f: 'A plateia está com fome', piso: 'piso_escuro', marco: 'mascarao', mz: -22, cor: COR.roxo, raio: 50, t: 75, amb: 'ambiente', abre(d) { for (let i = 0; i < 5; i++) depois(20 + i * 5, () => { const e = invocar(d.dono, um(['fiapo', 'pinguelo', 'carpideira']), soma(d.c, ang(i * 1.25, 7, 1)), { nome: '§5Ator do Teatro', dura: 1500 }); if (e) e.addTag('nyu_ator'); }); }, tique(d, i) { const p = d.dono; if (i % 9 === 0) { som(d.dim, 'mob.evocation_illager.cast_spell', p.location, 1.4, .6); cadaAlvo(d, 60, e => { efeito(e, 'darkness', 60); ferir(e, 4, { por: p, tipo: 'mordida' }); part(d.dim, 'fumaca', acima(e.location, 1.6), { cor: COR.roxo, n: 10 }); }); } } },
  carrilhao: { n: 'Catedral dos Sinos', f: 'Quem escuta a décima badalada não escuta mais nada', piso: 'piso_agua', marco: 'sinao', mz: -22, cor: COR.bronze, raio: 50, t: 80, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 9 === 4) { d.b = (d.b ?? 0) + 1; som(d.dim, 'block.bell.hit', p.location, 4, .35 + d.b * .03); part(d.dim, 'anel', soma(d.c, { x: 0, y: 1.3, z: -22 }), { cor: COR.bronze, tam: 40, vida: 1.2 }); cadaAlvo(d, 60, e => { ferir(e, 2 + d.b * 1.1, { por: p, tipo: 'som' }); part(d.dim, 'nota', acima(e.location, 2), { cor: COR.ouro }); }); } } },
  tinta: { n: 'Biblioteca Submersa', f: 'Aqui, o que escrevo já aconteceu', piso: 'piso_agua', marco: 'livro', mz: -18, cor: COR.tinta, raio: 50, t: 75, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 10 === 3) { const o = um(['PARE', 'CAIA', 'SANGRE', 'CALE-SE']); for (const q of d.dim.getPlayers({ location: p.location, maxDistance: 70 })) titulo(q, `§b§l${o}`, '', [0, 12, 6]); cadaAlvo(d, 60, e => { part(d.dim, 'tinta', acima(e.location, 1.6), { n: 14 }); if (o === 'PARE') prender(e, 34); else if (o === 'CAIA') { tenta(() => e.applyKnockback({ x: 0, z: 0 }, .8)); depois(12, () => tenta(() => e.applyKnockback({ x: 0, z: 0 }, -1.6))); ferir(e, 5, { por: p, tipo: 'tinta' }); } else if (o === 'SANGRE') ferir(e, 6, { por: p, tipo: 'corte' }); else { if (jogador(e)) R(e).silencio = agora() + 60; ferir(e, 3, { por: p, tipo: 'tinta' }); } }); } } },
  forja: { n: 'Forja do Sol', f: 'O metal lembra da mão que o bateu', piso: 'piso_quente', marco: 'forja', mz: -20, cor: COR.fogo, raio: 50, t: 75, amb: 'ambiente', tique(d, i) { const p = d.dono; if (i % 4 === 0) cadaAlvo(d, 60, e => ferir(e, 1.4, { por: p, tipo: 'fogo', leve: true })); if (i % 5 === 0) { const a = um(alvos(p, p.location, 50)); const l = a ? { ...a.location } : soma(p.location, ang(entre(0, 6), entre(6, 18))); part(d.dim, 'selo', acima(l, .1), { cor: COR.fogo, tam: 3, vida: .6 }); depois(12, () => { fx(d.dim, 'pilar', l, { cor: COR.fogo, esc: 1.1 }); part(d.dim, 'chama', acima(l, .6), { cor: COR.fogo, n: 24, tam: .5, vel: 3 }); for (const e of alvos(p, l, 3.2)) ferir(e, 6, { por: p, tipo: 'fogo', sobe: .7 }); }); } } },
  errante: { n: 'Bosque da Lua', f: 'Dois entram, uma lâmina sai', piso: 'espelho', marco: 'bambu', mz: 0, cor: COR.lua, raio: 50, t: 75, amb: 'ambiente', tique(d, i) { const p = d.dono, r = R(p); r.bonus.instinto = agora() + 20; r.bonus.dano = agora() + 20; if (i % 4 === 0) efeito(p, 'speed', 60, 3); part(d.dim, 'folha', soma(p.location, { x: entre(-10, 10), y: 5, z: entre(-10, 10) }), { cor: COR.verde, n: 5 }); if (i % 12 === 0) { const a = um(alvos(p, p.location, 40)); if (a) for (let k = 0; k < 3; k++) depois(1 + k * 3, () => { if (a.isValid) { talho(p, a.location, COR.lua, 1.6, k * 60); ferir(a, 3, { por: p, tipo: 'corte', leve: true }); } }); } } },
  lanterna: { n: 'Festival das Lanternas', f: 'Toda luz acesa hoje tem dentes', piso: 'espelho', marco: 'lanternas', mz: 0, cor: COR.ouro, raio: 50, t: 75, amb: 'ambiente', abre(d) { for (let i = 0; i < 4; i++) depois(20 + i * 4, () => invocar(d.dono, 'lobo', soma(d.c, ang(i * 1.57, 5, 1)), { nome: '§6Lobo do Festival', dura: 1500 })); }, tique(d, i) { const p = d.dono; if (i % 3 === 0) { const a = um(alvos(p, p.location, 50)); if (a) projetil(p, { de: soma(a.location, { x: entre(-7, 7), y: entre(6, 9), z: entre(-7, 7) }), dir: { x: 0, y: -1, z: 0 }, guia: a, curva: .4, vel: 1, alc: 24, raio: 1.3, rastro: (dm, l) => part(dm, 'brilho', l, { cor: COR.ouro, n: 4, tam: .2 }), acerta: e => ferir(e, 2.6, { por: p, tipo: 'luz', leve: true }) }); } } },
};
export function raizes(p, a, t) { // raízes de sakura prendem e apertam
  prender(a, t); const dim = a.dimension; som(dim, 'dig.wood', a.location, 1.6, .6); repetir(Math.ceil(t / 8), 8, i => { if (!a.isValid) return false; part(dim, 'folha', a.location, { cor: [.45, .3, .22], n: 9, vel: .8 }); part(dim, 'petala', acima(a.location, 1), { n: 6 }); if (i === 0) fx(dim, 'pilar', a.location, { cor: COR.rosa, esc: .35 }); if (i % 2 === 0) ferir(a, 1.6, { por: p, tipo: 'petala', leve: true }); });
}

// ---------------------------------------------------------------- golpes extras que só existem lá dentro
const X = (n, d, cd, fn) => [n, d, cd, fn]; const golpes = {
  espelho: [X('Reflexo Partido', 'O reflexo de cada inimigo o ataca por baixo.', 6, p => cadaAlvo({ dono: p }, 60, e => { talho(p, e.location, COR.branco, 2); ferir(e, 8, { por: p, tipo: 'luz', sobe: .7 }); })), X('Queda para o Céu', 'Joga todos para cima, para dentro do céu do chão.', 10, p => cadaAlvo({ dono: p }, 60, e => { efeito(e, 'levitation', 30, 12); depois(34, () => e.isValid && ferir(e, 11, { por: p })); }))],
  sakura: [X('Mil Pétalas', 'A copa inteira cai sobre os inimigos.', 7, p => repetir(20, 2, () => { const a = um(alvos(p, p.location, 60)); if (a) { part(p.dimension, 'petala_jato', acima(a.location, 3), { n: 20, dir: { x: entre(-.6, .6), y: -1, z: entre(-.6, .6) } }); talho(p, a.location, COR.rosa, 1.3); ferir(a, 2.2, { por: p, tipo: 'corte', leve: true }); } })), X('Floresta de Joelhos', 'Raízes prendem todo mundo ao mesmo tempo.', 12, p => cadaAlvo({ dono: p }, 60, e => raizes(p, e, 90)))],
  invertido: [X('Virar o Mundo', 'Gravidade ao contrário por 3 segundos.', 10, p => cadaAlvo({ dono: p }, 60, e => { efeito(e, 'levitation', 60, 6); depois(62, () => { tenta(() => e.applyKnockback({ x: 0, z: 0 }, -3)); depois(8, () => e.isValid && impacto(p, e.location, 3, 14, { cor: COR.roxo, kb: .1, sobe: .1 })); }); })), X('Oração Quebrada', 'Pilares descem do santuário pendurado.', 7, p => repetir(8, 4, () => { const a = um(alvos(p, p.location, 60)); if (a) { fx(p.dimension, 'pilar', a.location, { cor: COR.roxo, esc: 1.2 }); ferir(a, 4.5, { por: p, tipo: 'astral' }); } }))],
  carmesim: [X('Maré de Sangue', 'Uma onda vermelha cobre tudo.', 8, p => { for (let k = 1; k < 7; k++) depois(k * 4, () => { roda(p.dimension, 'sangue_nevoa', acima(p.location, .5), k * 5, 10 + k * 3, { tam: 1.6, n: 4 }); }); cadaAlvo({ dono: p }, 60, e => { ferir(e, 9, { por: p, tipo: 'sangue' }); empurrar(e, p.location, 2, .6); }); }), X('Parada Cardíaca', 'O coração escolhe um alvo e para o dele por um instante.', 14, p => { const a = alvos(p, p.location, 60)[0]; if (!a) return false; prender(a, 60); som(p.dimension, 'mob.warden.heartbeat', a.location, 3, .4); depois(40, () => a.isValid && ferir(a, 20, { por: p, tipo: 'sangue', membro: true })); })],
  astral: [X('Alinhamento', 'Todos são puxados para o mesmo ponto e esmagados.', 10, p => { const c = soma(p.location, vezes(plano(p.getViewDirection()), 8)); repetir(14, 3, () => { part(p.dimension, 'suga', acima(c, 1), { cor: COR.astral, raio: 9, n: 20 }); cadaAlvo({ dono: p }, 60, e => puxar(e, c, 1.2)); }, () => impacto(p, c, 6, 14, { cor: COR.astral, tipo: 'astral' })); }), X('Eclipse', 'Escurece os olhos e pesa o corpo de todos.', 12, p => cadaAlvo({ dono: p }, 60, e => { efeito(e, 'blindness', 100); prender(e, 40); ferir(e, 6, { por: p, tipo: 'astral' }); }))],
  tear: [X('Nó Final', 'Todos os fios apertam ao mesmo tempo.', 12, p => cadaAlvo({ dono: p }, 80, e => { prender(e, 40); repetir(8, 4, i => { if (!e.isValid) return false; talho(p, e.location, COR.rubro, 1.8, i * 45); ferir(e, i === 7 ? 9 : 2, { por: p, tipo: 'corte', leve: i < 7, membro: i === 7 }); }); })), X('Tesoura', 'Um corte do tamanho do horizonte.', 7, p => ondaCortante(p, 12, { esc: 5, raio: 5, alc: 60, vel: 2.4 }))],
  mascara: [X('Bis!', 'Mais quatro atores sobem no palco.', 14, p => { for (let i = 0; i < 4; i++) invocar(p, um(['fiapo', 'garganta', 'pinguelo']), soma(p.location, ang(i * 1.57, 4)), { nome: '§5Ator do Teatro', dura: 900 }); }), X('Vaia', 'A plateia inteira grita.', 9, p => cadaAlvo({ dono: p }, 60, e => { ferir(e, 9, { por: p, tipo: 'som' }); if (jogador(e)) R(e).silencio = agora() + 80; }))],
  carrilhao: [X('Décima Badalada', 'Uma batida que soma todas as anteriores.', 14, p => { const d = R(p).dominio, b = 4 + (d?.b ?? 0) * 1.6; som(p.dimension, 'block.bell.hit', p.location, 4, .25); tremer(p.dimension, p.location, 60, 1.2, 1); cadaAlvo({ dono: p }, 60, e => { ferir(e, b, { por: p, tipo: 'som' }); fx(p.dimension, 'onda', e.location, { cor: COR.bronze, esc: 1 }); }); if (d) d.b = 0; }), X('Adaptação Total', 'Fica quase imune a tudo que já te acertou.', 16, p => { const a = R(p).adapt; for (const k in a) a[k] = .8; efeito(p, 'regeneration', 160, 3); })],
  tinta: [X('Reescrever', 'Cura você e devolve a dor para o alvo mais perto.', 12, p => { const h = vida(p), falta = h.effectiveMax - h.currentValue; tenta(() => h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + falta * .6))); const a = alvos(p, p.location, 60)[0]; if (a) ferir(a, 5 + falta * .5, { por: p, tipo: 'tinta' }); }), X('Ponto Final', 'Todas as ordens de uma vez.', 14, p => cadaAlvo({ dono: p }, 60, e => { prender(e, 50); part(p.dimension, 'tinta', acima(e.location, 2), { n: 30 }); depois(30, () => e.isValid && ferir(e, 13, { por: p, tipo: 'tinta' })); }))],
  forja: [X('Bigorna Celeste', 'Uma bigorna de sol cai no centro.', 11, p => { const a = alvos(p, p.location, 60)[0], c = a ? { ...a.location } : p.location; depois(12, () => { for (let i = 0; i < 6; i++) fx(p.dimension, 'pilar', soma(c, ang(i, 3)), { cor: COR.fogo, esc: 1.3 }); impacto(p, c, 9, 16, { cor: COR.fogo, tipo: 'fogo' }); }); }), X('Têmpera', 'Seu corpo endurece como aço por 10s.', 16, p => { R(p).bonus.escudo = agora() + 200; R(p).bonus.dano = agora() + 200; part(p.dimension, 'faisca', acima(p.location, 1), { cor: COR.ouro, n: 40 }); })],
  errante: [X('Corte da Lua Cheia', 'Um único saque. Todos no bosque são cortados.', 12, p => { gesto(p, 'saque', { t: 24 }); depois(11, () => cadaAlvo({ dono: p }, 60, e => { talho(p, e.location, COR.lua, 2.4); ferir(e, 12, { por: p, tipo: 'corte', membro: sorte(.4) }); })); }), X('Sombra do Bambu', 'Aparece nas costas do alvo mais próximo.', 3, p => { const a = alvos(p, p.location, 60)[0]; if (!a) return false; const v = plano(a.getViewDirection()); p.teleport(soma(a.location, vezes(v, -1.8)), { facingLocation: acima(a.location, 1) }); ferir(a, 7, { por: p, tipo: 'corte' }); gesto(p, 'espada1', { t: 9 }); })],
  lanterna: [X('Procissão', 'Mais quatro lobos saem das lanternas.', 14, p => { for (let i = 0; i < 4; i++) invocar(p, 'lobo', soma(p.location, ang(i * 1.57, 4)), { nome: '§6Lobo do Festival', dura: 900 }); }), X('Apagar as Luzes', 'Tudo escurece e só os inimigos queimam.', 11, p => cadaAlvo({ dono: p }, 60, e => { efeito(e, 'blindness', 90); ferir(e, 9, { por: p, tipo: 'luz' }); part(p.dimension, 'clarao', acima(e.location, 1), { cor: COR.ouro, tam: 3 }); }))],
};
for (const k in golpes) lista('dom_' + k, golpes[k].map(([n, d, cd, fn], i) => [`x${i}`, n, 1, 0, cd, d, fn]));

lista('exp', Object.keys(DOM).map(id => [id, `Expansão: ${DOM[id].n}`, 20, 90, 1, `${DOM[id].f}. Puxa todos em ${DOM[id].longe ?? DOM[id].raio} blocos.`, p => { const r = R(p), t = agora(), f = (r.cd.dominio ?? 0) - t; if (!demo(p) && !r.dominio && f > 0) { diz(p, `§7Sua alma ainda está quente: expansão em ${Math.ceil(f / 20)}s.`); return false; } return expandir(p, id); }]));

// ---------------------------------------------------------------- estado dos domínios
export const ativos = new Map(); // slot -> domínio
const volta = p => { const t = tenta(() => p.getDynamicProperty('nyu:volta')); return typeof t === 'string' ? tenta(() => JSON.parse(t)) : null; };
const guardarVolta = p => { if (p.dimension.id.startsWith('nyu:') && volta(p)) return; const l = p.location; tenta(() => p.setDynamicProperty('nyu:volta', JSON.stringify({ d: p.dimension.id, x: +l.x.toFixed(2), y: +l.y.toFixed(2), z: +l.z.toFixed(2) }))); };
export const dominioEm = p => { for (const d of ativos.values()) if (d.part.has(p.id)) return d; };
export function mandarVoltar(p) {
  const v = volta(p); let alvo = v, dim = v && tenta(() => world.getDimension(v.d)); if (!v || !dim) { const s = world.getDefaultSpawnLocation(); dim = world.getDimension('overworld'); alvo = { x: s.x + .5, y: s.y > 300 ? 100 : s.y, z: s.z + .5 }; }
  tenta(() => p.teleport({ x: alvo.x, y: alvo.y + .1, z: alvo.z }, { dimension: dim })); tenta(() => p.setDynamicProperty('nyu:volta')); limparNevoa(p); efeito(p, 'slow_falling', 60); if (!v) depois(20, () => { if (!p.isValid) return; const t = tenta(() => p.dimension.getTopmostBlock({ x: Math.floor(p.location.x), z: Math.floor(p.location.z) })); if (t) p.teleport({ x: p.location.x, y: t.y + 1.1, z: p.location.z }); });
}
const limparNevoa = p => { tenta(() => p.runCommand('fog @s remove nyu')); };

// ---------------------------------------------------------------- céu e chão que acompanham cada jogador
const ceus = new Map(), feitos = new Set();
function ceu(p, tipo) {
  const i = CEUS.indexOf(tipo) + 1; let c = ceus.get(p.id); const l = { x: p.location.x, y: PE, z: p.location.z };
  if (c && (!c.e.isValid || c.dim !== p.dimension.id)) { tenta(() => c.e.isValid && c.e.remove()); c = null; }
  if (!c) { const e = tenta(() => p.dimension.spawnEntity('nyu:ceu', l)); if (!e) return; tenta(() => e.setDynamicProperty('nyu:ceu', 1)); ceus.set(p.id, c = { e, dim: p.dimension.id, i: 0 }); }
  if (c.i !== i) { c.i = i; c.t = 0; } if ((c.t = (c.t ?? 0) + 1) < 4 || c.t % 60 === 0) tenta(() => p.setPropertyOverrideForEntity(c.e, 'nyu:tipo', i));
  if (distXZ(c.e.location, l) > .4) tenta(() => c.e.teleport(l));
}
function tirarCeu(id) { const c = ceus.get(id); if (c) { tenta(() => c.e.isValid && c.e.remove()); ceus.delete(id); } }
/** Ladrilha 16x16 em volta do jogador, do mais perto para o mais longe. Devolve true se há piso sob os pés. */
function chaoInfinito(p, piso, chave, raio = 3, porTick = 5) {
  const dim = p.dimension, cx = Math.floor(p.location.x / 16), cz = Math.floor(p.location.z / 16); let n = 0;
  for (let r = 0; r <= raio && n < porTick; r++) for (let x = -r; x <= r && n < porTick; x++) for (let z = -r; z <= r && n < porTick; z++) {
    if (Math.max(Math.abs(x), Math.abs(z)) !== r) continue; const k = `${chave}:${cx + x}:${cz + z}`; if (feitos.has(k)) continue; const a = { x: (cx + x) * 16, y: ALT, z: (cz + z) * 16 };
    try { const b = dim.getBlock(a); if (!b) continue; if (!b.typeId.startsWith('nyu:')) dim.fillBlocks(caixa(a, { x: a.x + 15, y: ALT, z: a.z + 15 }), 'nyu:' + piso); feitos.add(k); n++; } catch { /* chunk ainda carregando */ }
  }
  return feitos.has(`${chave}:${cx}:${cz}`);
}
// ---- arena: carrega os chunks e monta chão e cenário ANTES de puxar as pessoas (o filtro do fillBlocks pula blocos, por isso a ordem importa)
const TA = { get m() { return world.tickingAreaManager; } };
async function arena(dim, c, piso, chave, r = 40) {
  const o = { dimension: dim, from: { x: c.x - r, y: ALT, z: c.z - r }, to: { x: c.x + r, y: ALT, z: c.z + r } }, nome = 'nyu_' + chave; let carregou = false;
  try { if (!TA.m.hasTickingArea(nome)) { if (!TA.m.hasCapacity(o)) return false; TA.m.createTickingArea(nome, o).then(() => { carregou = true; }).catch(e => erro(e, 'arena')); } else carregou = true; } catch (e) { erro(e, 'arena'); return false; }
  for (let i = 0; i < 120 && !carregou; i++) await system.waitTicks(2); if (!carregou) return false; let n = 0;
  for (let x = Math.floor((c.x - r) / 16); x <= Math.floor((c.x + r) / 16); x++) for (let z = Math.floor((c.z - r) / 16); z <= Math.floor((c.z + r) / 16); z++) { const k = `${chave}:${x}:${z}`, a = { x: x * 16, y: ALT, z: z * 16 }; if (feitos.has(k)) continue; try { if (!dim.getBlock(a)?.typeId.startsWith('nyu:')) dim.fillBlocks(caixa(a, { x: a.x + 15, y: ALT, z: a.z + 15 }), 'nyu:' + piso); feitos.add(k); } catch (e) { erro(e, 'piso'); } if (++n % 6 === 0) await system.waitTicks(1); }
  return true;
}
const soltarArena = chave => { try { if (TA.m.hasTickingArea('nyu_' + chave)) TA.m.removeTickingArea('nyu_' + chave); } catch (e) { erro(e, 'arena'); } };
function ilha(dim, c, r, bloco) { for (let x = -r; x <= r; x++) { const m = Math.floor(Math.sqrt(r * r - x * x)); tenta(() => dim.fillBlocks(caixa({ x: c.x + x, y: ALT, z: c.z - m }, { x: c.x + x, y: ALT, z: c.z + m }), 'nyu:' + bloco)); } }

// ---------------------------------------------------------------- abrir
export const forca = p => { const s = S(p); return (demo(p) ? 1000 : 0) + s.nivel + s.brasas * 2 + s.sangue * 3 + s.rank * 4 + (CLAS[s.cla]?.dom ? 5 : 0); };
export function expandir(p, id) {
  const d = DOM[id], r = R(p), s = S(p); if (!d || r.conj > agora()) return false; if (r.dominio) { encerrar(r.dominio, 'fechou'); return true; }
  const dentro = dominioEm(p); if (dentro && forca(dentro.dono) >= forca(p)) { titulo(p, '§8O domínio dele pesa mais', '§7Sua expansão se desfaz', [2, 26, 8]); r.conj = agora() + 20; som(p.dimension, 'random.glass', p.location, 1.4, .6); return false; }
  const slot = slotLivre(id); if (slot === undefined) { diz(p, '§7Já existem expansões demais desse tipo.'); return false; } reservas.add(slot); const cen = []; let pronta = null; arena(world.getDimension(DIM), centro(slot), d.piso, 'd' + slot).then(ok => { if (ok) cenario(d, id, centro(slot), cen); pronta = ok; }).catch(e => { erro(e, 'arena'); pronta = false; });
  r.conj = agora() + 66; r.intocavel = agora() + 70; limites(p); const dim = p.dimension, l = p.location, v = plano(p.getViewDirection()); gesto(p, 'expansao', { t: 64 });
  const plateia = dim.getPlayers({ location: l, maxDistance: 70 }); for (const q of plateia) titulo(q, `§l${CLAS[s.cla]?.c ?? '§f'}EXPANSÃO DE DOMÍNIO`, '§7. . .', [4, 34, 4]);
  if (s.cfg.cinema) { // câmera de cinema para quem conjura
    const cam = (a, alt, dd, t) => tenta(() => p.camera.setCamera('minecraft:free', { location: acima(soma(l, vezes({ x: v.x * Math.cos(a) - v.z * Math.sin(a), y: 0, z: v.x * Math.sin(a) + v.z * Math.cos(a) }, dd)), alt), facingEntity: p, ...(t ? { easeOptions: { easeTime: t, easeType: EasingType.InOutSine } } : {}) }));
    cam(.9, 1, 2.2, 0); depois(2, () => cam(.1, 1.5, 3.2, 1.3)); depois(30, () => cam(-.6, .5, 4.6, 1.2)); depois(64, () => tenta(() => p.camera.clear()));
  }
  som(dim, 'mob.warden.heartbeat', l, 2, .6); repetir(10, 4, i => { part(dim, 'suga', acima(l, 1.2), { cor: d.cor, raio: 5, n: 22 }); part(dim, 'selo', acima(l, .1), { cor: d.cor, tam: 1.5 + i * .5, vida: .4 }); if (i === 4) som(dim, 'beacon.activate', l, 2, .6); });
  depois(40, () => { for (const q of plateia) if (q.isValid) titulo(q, `§l${CLAS[s.cla]?.c ?? '§f'}${d.n}`, `§o§7${d.f}`, [2, 46, 14]); som(dim, 'mob.enderdragon.growl', l, 1, .5); fx(dim, 'onda', acima(l, .2), { cor: d.cor, esc: 5 }); });
  repetir(8, 3, i => { if (i > 0) fx(dim, 'esfera', l, { cor: d.cor, esc: 1 + i * 1.5, dura: 4 }); }, null); depois(46, () => { for (let k = 0; k < 5; k++) depois(1 + k * 3, () => fx(dim, 'esfera', l, { cor: d.cor, esc: 3 + k * 2.2, dura: 4 })); tremer(dim, l, 60, 1, 1); });
  depois(58, () => { for (const q of plateia) if (q.isValid && (q.id === p.id || dist(q.location, l) < d.raio)) tenta(() => q.camera.fade({ fadeColor: { red: d.cor[0], green: d.cor[1], blue: d.cor[2] }, fadeTime: { fadeInTime: .3, holdTime: 1.1, fadeOutTime: 1 } })); });
  const entrar = v => { // espera a arena ficar pronta (quase sempre já está)
    if (pronta === null && v < 40) return depois(5, () => entrar(v + 1)); reservas.delete(slot); if (!p.isValid || !(vida(p)?.currentValue > 0)) { cen.forEach(e => tenta(() => e.isValid && e.remove())); soltarArena('d' + slot); return; }
    if (dentro && ativos.has(dentro.slot)) { reservas.add(slot); encerrar(dentro, 'quebrou'); depois(24, () => { reservas.delete(slot); if (p.isValid) abrir(p, id, slot, cen, pronta); }); } else abrir(p, id, slot, cen, pronta);
  };
  depois(66, () => entrar(0)); return true;
}
const reservas = new Set();
function slotLivre(id) { const b = CEUS.indexOf(id) * 6; for (let i = 0; i < 6; i++) if (!ativos.has(b + i) && !reservas.has(b + i)) return b + i; }
const centro = slot => ({ x: slot * 2000 + 1000, y: ALT, z: 1000 });
function abrir(p, id, slot, cen, pronta) {
  const df = DOM[id], origem = p.dimension, l = { ...p.location }, dim = world.getDimension(DIM), c = centro(slot); const r = R(p);
  const d = { id, slot, df, dono: p, donoId: p.id, dim, c, part: new Map(), mobs: [], ini: agora(), fim: demo(p) ? Infinity : agora() + df.t * 20, n: 0, pronto: false, cen, montado: pronta === true }; ativos.set(slot, d); r.dominio = d;
  const gente = [p, ...tenta(() => origem.getPlayers({ location: l, maxDistance: df.longe && demo(p) ? df.longe : df.raio }), []).filter(q => q.id !== p.id && q.getGameMode() !== 'Spectator' && !dominioEm(q))];
  d.levar = tenta(() => origem.getEntities({ location: l, maxDistance: df.raio, excludeTypes: ['minecraft:player', 'minecraft:item', 'minecraft:xp_orb', 'nyu:coracao', 'nyu:cadeira'], excludeFamilies: ['inanimate', 'nyu_cenario', 'nyu_fx'] }), []).filter(e => vida(e) && !tenta(() => e.getComponent('minecraft:riding'))).slice(0, 24).map(e => ({ e, l: { ...e.location } })); d.origem = origem;
  gente.forEach((q, i) => {
    guardarVolta(q); tenta(() => { const m = q.getComponent('minecraft:riding')?.entityRidingOn; if (m && !R(q).montaria) m.getComponent('minecraft:rideable')?.ejectRider(q); });
    const pos = i === 0 ? soma(c, { x: .5, y: 1.3, z: 9.5 }) : soma(c, { ...ang(1.57 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * .5, 17), y: 1.3 }); d.part.set(q.id, { pos, espera: true }); R(q).dominado = q.id !== p.id;
    const m = R(q).montaria && meusMontado(q); if (m) tenta(() => m.getComponent('minecraft:rideable').ejectRider(q)); q.teleport(pos, { dimension: dim, facingLocation: i === 0 ? soma(c, { x: 0, y: 2, z: -20 }) : soma(c, { x: 0, y: 2, z: 9 }) });
    if (m) depois(30, () => { if (m.isValid && q.isValid) { m.teleport(q.location, { dimension: q.dimension }); depois(4, () => tenta(() => m.getComponent('minecraft:rideable').addRider(q))); } });
    efeito(q, 'slow_falling', 80); tenta(() => q.runCommand(`fog @s push nyu:nevoa_${id} nyu`)); if (q.id !== p.id && !inimigo(q, p)) diz(q, '§7Você está dentro como aliado.');
  });
  som(dim, 'ambient.weather.thunder', c, 1, .6);
}
export const meusMontado = q => tenta(() => q.getComponent('minecraft:riding')?.entityRidingOn);
function cenario(df, id, c, cen) {
  const dim = world.getDimension(DIM); for (const e of tenta(() => dim.getEntities({ location: c, maxDistance: 90 }), [])) if (e.typeId.startsWith('nyu:') && e.typeId !== 'nyu:membro') tenta(() => e.remove()); if (df.ilha) ilha(dim, { x: c.x, z: c.z + (df.mz ?? 0) }, df.ilha, df.ilhaB ?? 'relva_sakura');
  const e = tenta(() => dim.spawnEntity('nyu:' + df.marco, { x: c.x + .5, y: PE + (df.my ?? 0), z: c.z + (df.mz ?? 0) + .5 }, { initialRotation: 0 })); if (e) cen.push(e);
  if (id === 'sakura') for (const [x, z] of [[-30, -26], [32, -20], [-26, 30], [28, 32]]) { const a = tenta(() => dim.spawnEntity('nyu:arvore', { x: c.x + x, y: PE, z: c.z + z }, { initialRotation: x * 7 })); if (a) cen.push(a); }
}
function montarCenario(d) {
  const { dim, c, df } = d; if (!d.montado) cenario(df, d.id, c, d.cen); d.montado = true;
  for (const { e: m, l } of d.levar) { if (!m.isValid) continue; const q = soma(c, { x: entre(-13, 13), y: 1.2, z: entre(-9, 4) }); tenta(() => { m.teleport(q, { dimension: dim }); d.mobs.push({ e: m, l, dim: d.origem }); }); }
  df.abre?.(d); d.pronto = true; roda(dim, 'clarao', soma(c, { x: 0, y: 1.5, z: 0 }), 12, 12, { cor: df.cor, tam: 4 });
}
/** Roda a cada tick: chão, céu, quedas. */
export function baterDominios() {
  const t = agora();
  for (const p of jogadores()) {
    const id = p.dimension.id; if (id !== DIM && id !== REINO) { if (ceus.has(p.id)) tirarCeu(p.id); continue; }
    if (id === REINO) { const ok = chaoInfinito(p, 'piso_claro', 'r'); ceu(p, 'reino'); if (!ok) { if (p.location.y < PE + 2) tenta(() => p.teleport({ x: p.location.x, y: PE + .4, z: p.location.z })); } else { if (p.location.y < ALT - 3) p.teleport({ x: p.location.x, y: PE + .2, z: p.location.z }); if (t % 40 === 0) part(p.dimension, 'chuva_petala', p.location, { raio: 16 }); } continue; }
    const d = dominioEm(p); if (!d) { if (!R(p).resgate || R(p).resgate < t) { R(p).resgate = t + 60; mandarVoltar(p); } continue; }
    const i = d.part.get(p.id), ok = chaoInfinito(p, d.df.piso, 'd' + d.slot); if (i.espera) { if (!ok) { if (t % 2 === 0) p.teleport(i.pos); } else { i.espera = false; p.teleport(i.pos); if (p.id === d.donoId && !d.pronto) montarCenario(d); } }
    else if (p.location.y < ALT - 2) p.teleport({ x: p.location.x, y: PE + .3, z: p.location.z }); ceu(p, d.id);
  }
  if (t % 100 === 0 && TA.m.hasTickingArea('nyu_r')) { reinoVazio = jogadores().some(p => p.dimension.id === REINO) ? 0 : reinoVazio + 1; if (reinoVazio > 5) { reinoVazio = 0; soltarArena('r'); } }
  for (const d of [...ativos.values()]) {
    if (d.acabou) continue; if (!d.dono.isValid || t > d.fim || tenta(() => vida(d.dono)?.currentValue, 1) <= 0) { encerrar(d, 'acabou'); continue; } if (t - d.ini > 200 && !d.pronto) { encerrar(d, 'falhou'); continue; }
    if (d.dono.dimension.id !== DIM && t - d.ini > 60) { encerrar(d, 'saiu'); continue; } if (!d.pronto) continue;
    if (t % (d.df.rapido ? 5 : 10) === 0) tenta(() => d.df.tique(d, d.n++)); if (t % 40 === 0) for (const q of d.dim.getPlayers({ location: soma(d.c, { x: 0, y: 1, z: 0 }), maxDistance: 900 })) part(d.dim, d.df.amb, q.location, { cor: d.df.cor, raio: 15 });
  }
}
/** Alguém deveria ter morrido aqui dentro: segue de pé, em pedaços, até a barreira cair. */
ganchos.condenar = (p, por) => {
  const d = dominioEm(p); if (!d || d.donoId === p.id || d.acabou) return false; const r = R(p); if (r.condenado) return true; r.condenado = true; d.condenou = true; p.addTag('nyu_condenado'); tenta(() => vida(p).setCurrentValue(1)); titulo(p, '§4Você já morreu', '§7Seu corpo só não percebeu ainda', [2, 40, 12]);
  const l = acima(p.location, 1); part(p.dimension, 'sangue_nevoa', l, { n: 30, tam: 1 }); som(p.dimension, 'mob.wither.break_block', l, 1, .6);
  repetir(400, 6, () => { if (!p.isValid || !r.condenado || d.acabou) return false; const q = acima(p.location, entre(.3, 1.7)); part(p.dimension, 'corte_ar', q, { cor: sorte(.5) ? COR.rubro : COR.branco, tam: entre(.8, 2) }); part(p.dimension, 'sangue', q, { n: 9 }); if (sorte(.3)) { gesto(p, 'cortado', { t: 10 }); som(p.dimension, 'item.trident.throw', q, .8, entre(1, 1.6)); } });
  if (![...d.part.keys()].some(id => id !== d.donoId && !R_(id)?.condenado) && d.fim === Infinity) depois(100, () => !d.acabou && !d.mobs.some(m => m.e.isValid) && diz(d.dono, '§7Todos os seus inimigos já estão condenados. Feche a expansão no painel quando quiser.')); return true;
};
const R_ = id => { const p = jogadores().find(x => x.id === id); return p && R(p); };
function sentenca(p) { // a barreira caiu: anda um pouco e desmonta
  const r = R(p); p.removeTag('nyu_condenado'); r.intocavel = agora() + 200;
  if (maldito(p)) { r.condenado = false; tenta(() => vida(p).setCurrentValue(Math.max(2, vida(p).effectiveMax * .15))); Object.keys(MEMBROS).forEach((m, i) => depois(20 + i * 9, () => p.isValid && cortar(p, m, true))); titulo(p, '§4Em pedaços', '§7Mas maldição se junta de novo', [2, 40, 12]); return; }
  repetir(8, 7, i => { if (!p.isValid) return false; part(p.dimension, 'sangue_pinga', acima(p.location, 1), { n: 8 }); linha(p.dimension, 'corte_ar', acima(p.location, .4 + i * .18), acima(p.location, .4 + i * .18), 1, { cor: COR.rubro, tam: .8 }); }, () => {
    if (!p.isValid) return; prender(p, 80); gesto(p, 'desabar', { t: 70 }); Object.keys(MEMBROS).forEach((m, i) => depois(6 + i * 8, () => p.isValid && cortar(p, m, true))); depois(42, () => { if (!p.isValid) return; r.condenado = false; r.intocavel = 0; r.executado = true; pedaco(p.dimension, acima(p.location, 1)); pedaco(p.dimension, acima(p.location, .6)); golpeSeco(p, 9999); });
  });
}
export function encerrar(d, motivo) {
  if (d.acabou) return; d.acabou = true; const dim = d.dim; for (const q of tenta(() => dim.getPlayers(), []).filter(q => d.part.has(q.id))) { som(dim, 'random.glass', q.location, 2, .5); som(dim, 'random.explode', q.location, .7, 1.6); tremer(dim, q.location, 4, 1, .8); part(dim, 'clarao', acima(q.location, 1.5), { cor: d.df.cor, tam: 12 }); tenta(() => q.camera.fade({ fadeColor: { red: 1, green: 1, blue: 1 }, fadeTime: { fadeInTime: .35, holdTime: .5, fadeOutTime: .7 } })); }
  depois(12, () => {
    for (const id of d.part.keys()) { const q = jogadores().find(x => x.id === id); if (!q) continue; const r = R(q); r.dominado = false; if (r.dominio === d) r.dominio = null; tirarCeu(id); const m = r.montaria && meusMontado(q); if (m) tenta(() => m.getComponent('minecraft:rideable').ejectRider(q)); if (q.dimension.id === DIM) mandarVoltar(q); if (m) depois(20, () => { if (m.isValid && q.isValid) { m.teleport(q.location, { dimension: q.dimension }); depois(4, () => tenta(() => m.getComponent('minecraft:rideable').addRider(q))); } }); if (r.condenado) depois(24, () => q.isValid && sentenca(q)); }
    for (const { e, l, dim: o } of d.mobs) if (e.isValid) tenta(() => e.teleport(l, { dimension: o })); if (d.dono.isValid) for (const e of meus(d.dono)) { if (e.hasTag('nyu_ator')) e.remove(); else if (e.dimension.id === DIM) tenta(() => e.teleport(d.dono.location, { dimension: d.dono.dimension })); }
    for (const e of d.cen) tenta(() => e.isValid && e.remove()); ativos.delete(d.slot); soltarArena('d' + d.slot); if (R(d.dono)) { R(d.dono).dominio = null; if (S(d.dono).cla !== 'demo') R(d.dono).cd['dominio'] = agora() + 20 * 120; }
  });
}
export function faxina() { // restos de sessão anterior
  tenta(() => { for (const a of TA.m.getAllTickingAreas()) if (/^nyu_[dr]/.test(a.identifier) && !ativos.size && !reservas.size) TA.m.removeTickingArea(a); });
  for (const id of [DIM, REINO]) for (const e of tenta(() => world.getDimension(id).getEntities({ families: ['inanimate'] }), [])) if (e.typeId === 'nyu:ceu' || (id === DIM && e.typeId.startsWith('nyu:'))) if (![...ceus.values()].some(c => c.e.id === e.id) && ![...ativos.values()].some(d => d.cen.some(x => x.id === e.id))) tenta(() => e.remove());
}

// ---------------------------------------------------------------- o Reino (universo próprio)
let reinoVazio = 0;
function montarReino(dim) {
  if (M.reino === 1) return; M.reino = 1; salvarMundo();
  ilha(dim, { x: 0, z: -14 }, 20, 'relva_sakura'); [[11, 0], [9, 1], [7, 2]].forEach(([r, y]) => { for (let x = -r; x <= r; x++) { const m = Math.floor(Math.sqrt(r * r - x * x)); tenta(() => dim.fillBlocks(caixa({ x, y: PE + y, z: -18 - m }, { x, y: PE + y, z: -18 + m }), y === 2 ? 'nyu:telha_noite' : 'nyu:osso_velho')); } });
  const poe = (t, x, y, z, rot = 0) => tenta(() => dim.spawnEntity('nyu:' + t, { x: x + .5, y: PE + y, z: z + .5 }, { initialRotation: rot })); poe('trono', 0, 3, -20, 0); poe('arvore', 0, 0, -44); poe('arvore', -30, 0, -22, 60); poe('arvore', 31, 0, -20, 200); poe('arvore', -34, 0, 20, 120); poe('arvore', 36, 0, 22, 300); poe('lanternas', 0, 1, 14); poe('lotus', -16, .1, 6); poe('lotus', 17, .1, 4, 90); poe('santuario', 0, 34, -34);
}
export function irReino(p) { if (p.dimension.id === REINO) { mandarVoltar(p); return; } const d = dominioEm(p); if (d) return diz(p, '§7Feche a expansão primeiro.'); guardarVolta(p); tenta(() => p.camera.fade({ fadeColor: { red: 1, green: .8, blue: .9 }, fadeTime: { fadeInTime: .3, holdTime: .8, fadeOutTime: 1 } })); const R0 = world.getDimension(REINO); arena(R0, { x: 0, z: 0 }, 'piso_claro', 'r', 48).then(async ok => { if (ok) montarReino(R0); await system.waitTicks(4); if (!p.isValid) return; p.teleport({ x: .5, y: PE + .4, z: 9.5 }, { dimension: R0, facingLocation: { x: 0, y: PE + 4, z: -20 } }); efeito(p, 'slow_falling', 60); tenta(() => p.runCommand('fog @s push nyu:nevoa_reino nyu')); titulo(p, '§d§lReino de Nyu', '§7onde a primavera não acaba', [10, 50, 20]); }).catch(e => erro(e, 'reino')); }
export function saiu(id) { tirarCeu(id); for (const d of ativos.values()) { d.part.delete(id); if (d.donoId === id) encerrar(d, 'saiu'); } }
// lá dentro nada é construído nem quebrado (o Rei em criativo pode)
world.beforeEvents.playerInteractWithBlock.subscribe(ev => { if (ev.player.dimension.id === DIM && ev.itemStack && !ev.itemStack.typeId.startsWith('nyu:') && !criativo(ev.player)) ev.cancel = true; });
world.beforeEvents.playerBreakBlock.subscribe(ev => { if (ev.dimension.id === DIM && !criativo(ev.player)) ev.cancel = true; });
