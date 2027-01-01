// A cabeça do povo: cada morador tem necessidades, memória, amigos, opinião e personalidade, e a vila tem fama, fé, notícias e futuro.
import { world, system } from "@minecraft/server";
import { N, est, tentar, cada, depois, fx, som, dist, acima, chao, soma, sorte, escolha, aviso, jogadores, proprio, vida, curar, mao, inv, peito, norm, sub, empurrar, subida, bloco, vazio, roda, ef, DIMENSOES, cfg, tremer } from "./nucleo.js";
import { tela } from "./tela.js";
import { poder } from "./registro.js";
import { comArea, terreno } from "./construir.js";
import { OBRAS } from "./dados.js";
import { ID, K, oficioDe, vilaDe, listaVilas, salvarVilas, minhasVilas, planta, raioDe, nomeVila, lugar, temObra, ir, fazer, dizer, olhar, ocupado, papear, parar, segurar, armazem, produzir, noticia, fundar, nascer, vaga, luta, batizar, rotina, OFICIO, FALAR, FRASES, FALAS_POVO } from "./vila.js";
import { JEITOS, jeitoDe, gestoDe, executar, tecnicando, tecnicasDe, nomeTecnica, hostilExtra, ocupadoLutando, elementoDe, TECNICAS, alvoDe } from "./tecnicas.js";
import { negocio } from "./negocio.js";
import { duelo } from "./escola.js";
const P = (e, k, v) => (v === undefined ? e.getDynamicProperty(N + k) : e.setDynamicProperty(N + k, v)), nomeDe = (e) => String(P(e, "nome") ?? "Morador");
const lerJ = (e, k) => tentar(() => JSON.parse(String(P(e, k) ?? "{}")), k) ?? {}, porJ = (e, k, o) => { const c = Object.entries(o); while (c.length > 10) c.shift(); e.setDynamicProperty(N + k, JSON.stringify(Object.fromEntries(c))); };
const diaria = (e, k) => { const d = world.getDay(); if (P(e, k) === d) return false; P(e, k, d); return true; };
/** um número fixo de 0 a 1 para cada pessoa: gosto, fé, horário */
export const sina = (e, sal = "") => { let h = 7; for (const c of e.id + sal) h = (h * 31 + c.charCodeAt(0)) % 9973; return h / 9973; };

// ---------- fama: o que a vila acha de cada pessoa ----------
export const fama = (v, p) => Math.max(-100, Math.min(100, v?.fama?.[p.id] ?? 0));
export function mexerFama(v, p, n) { if (!v) return; (v.fama ??= {})[p.id] = Math.max(-100, Math.min(100, fama(v, p) + n)); salvarVilas(); }
/** a opinião dele sobre a pessoa, separada da fama na vila */
const opiniao = (e, p) => lerJ(e, "gosta")[p.id] ?? 0;
function gostar(e, p, n) { const o = lerJ(e, "gosta"), a = o[p.id] ?? 0; delete o[p.id]; o[p.id] = Math.max(-10, Math.min(10, a + n)); porJ(e, "gosta", o); return o[p.id]; }

// ---------- treta: quem foi ofendido parte para cima, mas ninguém mata ninguém ----------
/** @type {Map<string, { e: any, p: any, ate: number, toques: number, prox: number }>} */
const tretas = new Map();
hostilExtra.push((e, x) => { const t = tretas.get(e.id); return !!t && t.p.id === x.id; });
export const emTreta = (e) => tretas.has(e.id);
export function brigar(e, p, grito = "Agora você vai ver!") {
  if (tretas.has(e.id) || !p.isValid || P(e, "dono") === p.id || oficioDe(e) === K.crianca) return; parar(e.id); dizer(e, grito); gestoDe(e, "vitoria"); som(e.dimension, "mob.villager.no", e.location, 0.7, 1); tretas.set(e.id, { e, p, ate: system.currentTick + 500, toques: 0, prox: system.currentTick + 16 }); gostar(e, p, -3); mexerFama(vilaDe(e), p, -4);
  // quem é guerreiro e está por perto ajuda o vizinho se a pessoa já tem má fama
  if (fama(vilaDe(e), p) < -15) for (const o of e.dimension.getEntities({ type: ID, location: e.location, maxDistance: 16 })) if (luta(oficioDe(o)) && o.id !== e.id && tretas.size < 5) depois(20, () => o.isValid && p.isValid && brigar(o, p, "Ninguém mexe com o meu povo!"));
}
function acalmar(t, frase, pose) { tretas.delete(t.e.id); if (!t.e.isValid) return; parar(t.e.id); dizer(t.e, frase); if (pose) fazer(t.e, pose, 70); }
cada(6, () => { const n = system.currentTick; for (const t of tretas.values()) { const { e, p } = t; if (!e.isValid || !p.isValid || p.dimension.id !== e.dimension.id) { tretas.delete(e.id); continue; } const h = vida(p)?.currentValue ?? 0, d = dist(e.location, p.location);
  if (h <= 5) { acalmar(t, escolha(["Chega. Aprendeu?", "Vá se tratar. E não volte com essa boca."]), 2); continue; } if (d > 32 || n > t.ate) { acalmar(t, "Isso não acabou..."); continue; } if (tecnicando.has(e.id) || n < t.prox) continue;
  if (d > 2.4) { t.prox = n + 12; ir(e, p.location, () => {}, 2, true); if (Math.random() < 0.3 && d < 14) { const l = tecnicasDe(e, 2).filter((k) => d >= TECNICAS[k].min && d <= TECNICAS[k].max); if (l.length) { parar(e.id); executar(e, p, escolha(l), { dano: luta(oficioDe(e)) ? 4 : 2 }); t.prox = n + 50; } } continue; }
  parar(e.id); olhar(e, p.location); gestoDe(e, escolha(["garra", "corte1", "corte2"])); t.prox = n + 18; depois(5, () => { if (!e.isValid || !p.isValid || dist(e.location, p.location) > 3) return; tentar(() => p.applyDamage(luta(oficioDe(e)) ? 4 : 2, { cause: /** @type {any} */ ("entityAttack"), damagingEntity: e }), "soco"); empurrar(p, norm(sub(p.location, e.location)), 0.5, 0.2); }); } }, "treta");
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => tentar(() => {
  if (p?.typeId !== "minecraft:player" || e?.typeId !== ID || !e.isValid) return; const dono = P(e, "dono") === p.id, t = tretas.get(e.id); if (e.hasTag("njs_duelo")) return; gestoDe(e, "dor"); fx(e.dimension, "petalas", peito(e));
  if (dono) return void dizer(e, escolha(["Sensei?! O que eu fiz?", "É um teste, Sensei?", "Ai! Entendi a lição."])); if (t) { empurrar(e, norm(sub(e.location, p.location)), 0.4, 0.25); if (++t.toques >= (luta(oficioDe(e)) ? 14 : 7)) { gestoDe(e, "queda"); acalmar(t, escolha(["Chega, chega! Você ganhou.", "Tá bom! Parei, parei!"]), 14); gostar(e, p, 1); } return; }
  mexerFama(vilaDe(e), p, -6); if (Math.random() < jeitoDe(e).foge + 0.2 && !luta(oficioDe(e))) { dizer(e, "Socorro! Me bateram!"); const g = e.dimension.getEntities({ type: ID, location: e.location, maxDistance: 30 }).find((o) => luta(oficioDe(o))); if (g) { ir(e, g.location, () => {}, 3, true); depois(30, () => g.isValid && p.isValid && brigar(g, p, "Largue quem é mais fraco!")); } } else brigar(e, p);
}, "bateram no povo"));

// ---------- conversar com quem não é o dono: depende do jeito, da fama e do dia ----------
const CUMPRIMENTO = { valente: "Aperto de mão forte! Gostei.", calmo: "Seja em paz.", orgulhoso: "Hm. Pode falar.", brincalhao: "Opa! Caiu do céu ou da árvore?", timido: "O-oi...", sabio: "Todo viajante traz uma lição.", feroz: "Diga logo.", leal: "Quem respeita a vila é bem-vindo.", curioso: "De onde você vem? Conta tudo!", sonhador: "Acho que já te vi num sonho." };
const jeitoNome = (e) => { jeitoDe(e); return String(P(e, "jeito")); };
function reagir(p, e, acao) {
  const j = jeitoNome(e), v = vilaDe(e), f = fama(v, p); olhar(e, p.location);
  if (acao === "oi") { dizer(e, f < -30 ? "Já ouvi falar de você. Coisa boa não foi." : CUMPRIMENTO[j]); if (diaria(e, "oi_" + p.name.slice(0, 12))) { gostar(e, p, 1); mexerFama(v, p, 1); } return fazer(e, 12, 30); }
  if (acao === "elogio") { const n = { orgulhoso: 2, timido: 2, feroz: -1, sabio: 0 }[j] ?? 1; gostar(e, p, n); mexerFama(v, p, Math.max(0, n)); return dizer(e, n > 1 ? (j === "timido" ? "A-ah... obrigado." : "Até que enfim alguém nota!") : n < 0 ? "Elogio não enche barriga." : "Gentileza sua."); }
  if (acao === "piada") { const boa = Math.random() < ({ brincalhao: 0.9, feroz: 0.25, orgulhoso: 0.35, sabio: 0.5 }[j] ?? 0.6); gostar(e, p, boa ? 2 : -1); if (boa) { dizer(e, escolha(["HAHAHA! Essa foi boa!", "Vou contar essa para o ferreiro!"])); return fazer(e, 7, 50); } dizer(e, escolha(["Não entendi.", "Essa até minha avó já contou."])); if (j === "feroz" && Math.random() < 0.4) brigar(e, p, "Está rindo de mim?"); return; }
  if (acao === "insulto") { const r = gostar(e, p, -4); mexerFama(v, p, -5); const pavio = { feroz: 1, orgulhoso: 0.85, valente: 0.7, leal: 0.5, brincalhao: 0.35, curioso: 0.3, sonhador: 0.25, calmo: 0.12, sabio: 0.08, timido: 0.05 }[j] ?? 0.4; if (Math.random() < pavio + (r < -6 ? 0.35 : 0)) return brigar(e, p, escolha(["Repete na minha cara!", "Agora você vai ver!", "Foi a última vez!"])); dizer(e, { calmo: "Suas palavras passam como vento.", sabio: "Quem ofende mostra a própria ferida.", timido: "..." }[j] ?? "Saia da minha frente."); return fazer(e, 13, 40); }
  if (acao === "novidades") { const q = v?.jornal?.[Math.floor(Math.random() * Math.min(4, v.jornal?.length ?? 0))]; return dizer(e, f < -30 ? "Não converso com você." : q ? `${world.getDay() - q.dia ? `Faz ${world.getDay() - q.dia} dias que` : "Hoje"} ${q.t}.` : "Dia calmo por aqui."); }
  if (acao === "presente") { const c = inv(p), it = mao(p); if (!it) return aviso(p, "§7Segure o presente na mão"); const bom = /diamond|emerald|gold|netherite|cake|flower|cristal|apple|petal/.test(it.typeId); if (it.amount > 1) { it.amount--; c.setItem(p.selectedSlotIndex, it); } else c.setItem(p.selectedSlotIndex); gostar(e, p, bom ? 4 : 1); mexerFama(v, p, bom ? 5 : 1); segurar(e, it.typeId); dizer(e, bom ? "Para mim?! Nunca vou esquecer." : "Obrigado. Vou guardar."); return fazer(e, 7, 50, () => e.isValid && segurar(e)); }
  if (acao === "desculpa") { const o = opiniao(e, p); if (j === "orgulhoso" && Math.random() < 0.5) return dizer(e, "Vai ter que fazer melhor que isso."); gostar(e, p, o < 0 ? 3 : 0); mexerFama(v, p, 2); return dizer(e, "Passado é passado."); }
}
FALAR.estranho = (p, e) => {
  const v = vilaDe(e), f = fama(v, p), g = opiniao(e, p), k = oficioDe(e), novo = diaria(e, "viu_" + p.name.slice(0, 12)), j = jeitoDe(e), o = []; if (tretas.has(e.id)) return dizer(e, "Conversa acabou!"); const famoso = proprio(p);
  const faz = (a) => () => e.isValid && reagir(p, e, a); if (k !== K.crianca) o.push(["Trocar\nEsmeraldas e mercadoria", () => { if (!e.isValid) return; if (f < -40 || g <= -7) { dizer(e, "Com você eu não faço negócio."); return fazer(e, 13, 40); } negocio(p, e, f + g * 3); }]);
  o.push(["Cumprimentar", faz("oi")], ["Perguntar as novidades", faz("novidades")], ["Elogiar", faz("elogio")], ["Contar uma piada", faz("piada")], ["Dar o item da mão de presente", faz("presente")]); if (g < 0 || f < 0) o.push(["Pedir desculpa", faz("desculpa")]);
  if (luta(k)) o.push([`Desafiar para um duelo\n${elementoDe(e).de.replace(/^d\w+ /, "")}: ${tecnicasDe(e).map((q) => TECNICAS[q].nome).slice(0, 2).join(", ")}`, () => e.isValid && duelo(e, p, { aposta: true })]); if (k !== K.crianca) o.push(["Provocar\nPode dar briga", faz("insulto")]);
  const quem = famoso ? `${p.name}! O Samurai das Mil Pétalas em pessoa!` : g >= 5 ? `Meu amigo ${p.name}! Entre, entre.` : g <= -4 ? "Você de novo..." : f < -30 ? "Cuidado com esse aí." : novo ? "Bom dia, viajante. Não me lembro do seu rosto." : `Olá de novo, ${p.name}.`;
  tela(p, `${nomeDe(e)}, ${e.nameTag.split("\n")[1]?.replace(/§./g, "") ?? ""}`, `${quem}\n§7Jeito ${j.nome}. Fama na vila: ${f > 40 ? "querido" : f > 5 ? "bem visto" : f < -40 ? "odiado" : f < -5 ? "mal visto" : "desconhecido"}.`, o);
};
/** o dono também quer saber quem é a pessoa */
FALAR.todos = (p, e) => { const am = Object.entries(lerJ(e, "amigos")).sort((a, b) => b[1] - a[1])[0], par = P(e, "par_nome"); return [[`Quem é você?\nJeito ${jeitoDe(e).nome}`, () => { const v = vilaDe(e); tela(p, nomeDe(e), `§dJeito:§r ${jeitoDe(e).nome}\n§dElemento:§r ${elementoDe(e).de.replace(/^d\w+ /, "")}\n§dTécnicas:§r ${oficioDe(e) === K.crianca ? "ainda está na escola" : tecnicasDe(e, luta(oficioDe(e)) ? 3 : 1).map((k) => TECNICAS[k].nome).join(", ")}\n§dMelhor amigo:§r ${am ? am[0] : "ainda procurando"}\n§dCasado com:§r ${par ?? "ninguém"}\n§dFé:§r ${temFe(e, v) ? v.fe.nome : "nenhuma"}\n§dVila:§r ${v ? nomeVila(v) : "nenhuma"}`, [["Bom saber", () => dizer(e, escolha(jeitoDe(e).fala))]]); }]]; };

// ---------- necessidades: a mais forte decide o que ela faz agora ----------
/** @type {Map<string, { fome: number, social: number, tedio: number, saber: number, t: number, tonto: number }>} */
const falta = new Map();
const COMIDA = ["bread", "cooked_salmon", "baked_potato", "cooked_beef", "apple", "carrot", "golden_carrot"];
export const precisa = (e) => { let f = falta.get(e.id); if (!f) { f = { fome: sorte(10, 60), social: sorte(10, 60), tedio: sorte(10, 70), saber: sorte(0, 50), t: system.currentTick, tonto: 0 }; falta.set(e.id, f); } const d = (system.currentTick - f.t) / 1200, j = jeitoNome(e); f.t = system.currentTick; f.fome += d * 7; f.social += d * (j === "timido" ? 4 : j === "brincalhao" ? 14 : 9); f.tedio += d * (j === "sonhador" || j === "brincalhao" ? 11 : 7); f.saber += d * (j === "curioso" || j === "sabio" ? 9 : 3); return f; };
cada(1200, () => { for (const k of falta.keys()) if (!world.getEntity(k)) falta.delete(k); }, "esquecer faltas");
/** @returns {boolean} decidiu algo por conta própria? */
OFICIO.vontade = (e, v, todos, hora, lar, rei, dono) => {
  const f = precisa(e), noite = hora > 13000 && hora < 23000, d = e.dimension; if (emTreta(e)) return true;
  if (f.tonto > system.currentTick) return cambalear(e, v, todos);
  if (temFe(e, v) && hora > 11600 && hora < 12700 && P(e, "rezou") !== world.getDay()) return rezar(e, v, rei);
  // quem gosta de farra sai à noite; o resto dorme
  if (noite && hora < 17500 && temObra(v, "taverna") && sina(e, "farra") > 0.55 && f.tedio > 30 && oficioDe(e) !== K.professor) return farra(e, v, todos, f);
  if (noite) return false;
  if (f.fome > 70) { const a = armazem(dono), c = COMIDA.find((k) => (a[k] ?? 0) > 0); if (c) { f.fome = 0; produzir(dono, c, -1); ir(e, lugar(v, "casa_cha", "mercado", "taverna"), () => { segurar(e, c); fazer(e, 4, 90, () => { segurar(e); curar(e, 6); if (Math.random() < 0.3) dizer(e, "Que delícia."); }); }, 5); return true; } v.comida = 0; if (diaria(e, "reclamou")) dizer(e, "A despensa está vazia... vou para a roça."); f.fome = 45; return ajudar(e, v, dono); }
  if (hora < 900 && arrumarCasa(e, lar)) return true;
  if (f.social > 75) { f.social = 0; if (papear(e, todos)) { amizade(e, todos); return true; } }
  if (f.saber > 80 && temObra(v, "biblioteca")) { f.saber = 0; ir(e, lugar(v, "biblioteca"), () => { segurar(e, "book"); fazer(e, 17, 160, () => { segurar(e); P(e, "xp", Number(P(e, "xp") ?? 0) + 2); dizer(e, escolha(["Li sobre ilhas que voam.", "Então é assim que se faz vidro!", "Este livro fala do Sensei."])); }); }, 6); return true; }
  if (f.tedio > 95) { f.tedio = 0; const b = temObra(v, "banho"); if (b && Math.random() < 0.5) { ir(e, lugar(v, "banho"), () => { fazer(e, 3, 180); fx(d, "nevoa", acima(e.location, 1)); dizer(e, "Ahh... água quentinha."); }, 8); return true; } const m = todos.find((x) => oficioDe(x) === K.musico && x.id !== e.id); if (m) { ir(e, m.location, () => { m.isValid && olhar(e, m.location); fazer(e, 7, 120); }, 4); return true; } }
  // despensa baixa? quem não faz comida larga o que está fazendo e ajuda
  if (Math.random() < 0.3 && !["agricultor", "cozinheiro", "pescador", "construtor", "professor"].some((k) => oficioDe(e) === K[k]) && comidaDe(dono) < 40) return ajudar(e, v, dono);
  return false;
};
const comidaDe = (dono) => { const a = armazem(dono); return COMIDA.reduce((n, k) => n + (a[k] ?? 0), 0); };
function ajudar(e, v, dono) { const f = lugar(v, "fazenda"); ir(e, soma(f, { x: sorte(-5, 5), y: 0, z: sorte(-5, 5) }), () => { segurar(e, "iron_hoe"); fazer(e, 5, 120, () => { segurar(e); produzir(dono, escolha(["carrot", "apple", "bread"]), 3); }); }, 4); return true; }
/** varre, e de vez em quando deixa a casa mais bonita */
const ENFEITE = ["minecraft:flower_pot", "minecraft:lantern", "minecraft:decorated_pot", "minecraft:pink_carpet", "minecraft:bookshelf", "minecraft:crafting_table", "minecraft:white_candle"];
function arrumarCasa(e, lar) { if (!diaria(e, "varreu")) return false; ir(e, lar, () => { fazer(e, 13, 120, () => { const n = Number(P(e, "enfeites") ?? 0); if (n >= 3) return; const d = e.dimension, c = chao(e.location); for (let r = 0; r < 12; r++) { const q = { x: c.x + Math.floor(sorte(-3, 4)), y: c.y, z: c.z + Math.floor(sorte(-3, 4)) }, b = bloco(d, q), k = b?.below(); if (!b?.isAir || !k || vazio(k) || ![b.north(), b.south(), b.east(), b.west()].some((w) => w && !vazio(w)) || !bloco(d, acima(q, 1))?.isAir || dist(q, e.location) < 1.2) continue; tentar(() => b.setType(escolha(ENFEITE)), "enfeitar"); fx(d, "petala", b.center()); som(d, "random.pop", q); P(e, "enfeites", n + 1); return dizer(e, "Agora sim, ficou a minha cara."); } }); }, 2.4); return true; }

// ---------- amigos, casais e famílias ----------
function amizade(e, todos) { const o = todos.filter((x) => x.id !== e.id && dist(x.location, e.location) < 10 && oficioDe(x) !== K.crianca).sort((a, b) => dist(a.location, e.location) - dist(b.location, e.location))[0]; if (!o || oficioDe(e) === K.crianca) return; for (const [a, b] of [[e, o], [o, e]]) { const l = lerJ(a, "amigos"); l[nomeDe(b)] = (l[nomeDe(b)] ?? 0) + 1; porJ(a, "amigos", l); }
  if ((lerJ(e, "amigos")[nomeDe(o)] ?? 0) >= 5 && !P(e, "par") && !P(o, "par") && e.getProperty(N + "mulher") !== o.getProperty(N + "mulher")) casar(e, o); }
export function casar(a, b) { const v = vilaDe(a), d = a.dimension; P(a, "par", b.id); P(b, "par", a.id); P(a, "par_nome", nomeDe(b)); P(b, "par_nome", nomeDe(a)); P(b, "lar", String(P(a, "lar") ?? "")); noticia(v, `${nomeDe(a)} e ${nomeDe(b)} se casaram`); const c = v ? lugar(v, "templo", "jardim", "torii") : soma(a.location, { x: 0, y: 0, z: -8 }); for (const [e, k] of [[a, -1], [b, 1]]) ir(e, soma(c, { x: k, y: 0, z: 8 }), () => { olhar(e, soma(c, { x: -k, y: 0, z: 8 })); dizer(e, "Para sempre."); fazer(e, 7, 80); fx(d, "chuva_farta", acima(e.location, 5)); }, 3); for (const p of jogadores()) if (p.dimension.id === d.id && dist(p.location, a.location) < 160) aviso(p, `§d${nomeDe(a)} e ${nomeDe(b)} estão se casando`); }
/** de tempos em tempos nasce uma criança: de um casal, ou de quem mora ali */
cada(900, () => { for (const d of DIMENSOES) tentar(() => { const l = world.getDimension(d).getEntities({ type: ID }); for (const v of listaVilas()) { if (v.d !== world.getDimension(d).id || (v.berco ?? -1) >= world.getDay()) continue; const g = l.filter((e) => P(e, "vila") === v.i), m = g.find((e) => P(e, "par") && e.getProperty(N + "mulher")); if (!g.length || g.length > 56 || g.filter((e) => oficioDe(e) === K.crianca).length >= 7 || (!m && Math.random() < 0.6)) continue; v.berco = world.getDay() + 1; v.hab = (v.hab ?? 0) + 1; const q = m ?? escolha(g), b = nascer(q.dimension, vaga(q.dimension, q.location), "crianca", v.dono, v.i, q.location); noticia(v, m ? `nasceu ${nomeDe(b)}, de ${nomeDe(m)}` : `chegou uma criança nova, ${nomeDe(b)}`); dizer(q, `Bem-vinda ao mundo, ${nomeDe(b)}!`); } }, "berço"); }, "nascimentos");

// ---------- farra: a Casa do Saquê de Cerejeira ----------
function farra(e, v, todos, f) { f.tedio = 20; ir(e, soma(lugar(v, "taverna"), { x: sorte(-4, 4), y: 0, z: sorte(-2, 3) }), () => { segurar(e, "honey_bottle"); dizer(e, escolha(["Mais uma rodada!", "À saúde do Sensei!", "Só um golinho..."])); fazer(e, 4, 130, () => { segurar(e); if (Math.random() < 0.55) f.tonto = system.currentTick + 1500; }); }, 5); return true; }
const TONTO = ["Eu amo... hic... esta vila!", "Quem colocou duas luas ali?", "Eu lutava com o dragão... hic!", "Chão, pare de mexer.", "Você é meu melhor amigo! Quem é você?"];
function cambalear(e, v, todos) { const f = precisa(e), d = e.dimension; fx(d, "petala", acima(e.location, 2)); const r = Math.random();
  if (r < 0.2) { const o = todos.find((x) => x.id !== e.id && !ocupadoLutando(x) && oficioDe(x) !== K.crianca && dist(x.location, e.location) < 9); if (o && precisa(o).tonto > system.currentTick) { noticia(v, `${nomeDe(e)} e ${nomeDe(o)} brigaram na Casa do Saquê`); dizer(e, "Você pisou no meu chinelo!"); duelo(e, o, { briga: true }); for (const x of todos.filter((q) => dist(q.location, e.location) < 12 && q.id !== e.id && q.id !== o.id && !ocupado(q))) { olhar(x, e.location); fazer(x, 7, 120); } return true; } }
  if (r < 0.34) { gestoDe(e, "queda"); dizer(e, "Opa."); fazer(e, 0, 40); return true; } if (r < 0.6) dizer(e, escolha(TONTO)); const a = sorte(0, 6.28); ir(e, roda(e.location, sorte(2, 5), a), () => fazer(e, 19, 70), 1.4); if (f.tonto - system.currentTick < 200) dizer(e, "Acho que... vou para casa."); return true; }

// ---------- fé: a vila inventa a própria religião ----------
const A = ["Caminho", "Ordem", "Jardim", "Casa", "Canto"], B = ["das Mil Pétalas", "da Lua Rosa", "da Raiz Antiga", "do Primeiro Vento", "da Chama Quieta", "do Rio que Volta", "da Grande Cerejeira", "dos Nove Sinos"], DOGMA = ["toda queda de pétala é uma promessa", "quem planta nunca está só", "a lua escuta quem cala", "a raiz lembra de todos", "o vento leva o que pesa", "nenhum rio tem pressa"];
export const temFe = (e, v) => !!v?.fe && oficioDe(e) !== K.crianca && sina(e, "fe") < Math.min(0.85, 0.3 + (v.fe.n ?? 0) / 40);
export function fundarFe(v, e) { const doSensei = Math.random() < 0.3; v.fe = { nome: doSensei ? "Caminho do Sensei" : `${escolha(A)} ${escolha(B)}`, lema: escolha(DOGMA), n: 1, dia: world.getDay(), profeta: nomeDe(e) }; salvarVilas(); noticia(v, `${nomeDe(e)} fundou uma religião: ${v.fe.nome}`); dizer(e, `Eu vi! ${v.fe.lema}!`); gestoDe(e, "conjura"); subida(e.dimension, e.location, 1.4, { qtd: 40, tempo: 1.6, alto: 5, luz: true }); }
function rezar(e, v, rei) { P(e, "rezou", world.getDay()); const c = lugar(v, "templo", "jardim", "torii"), q = soma(c, { x: sorte(-6, 6), y: 0, z: sorte(6, 12) }); ir(e, q, () => { olhar(e, c); fazer(e, 15, 260, () => { v.fe.n = Math.min(60, v.fe.n + 0.25); salvarVilas(); }); if (Math.random() < 0.35) dizer(e, `${v.fe.lema[0].toUpperCase()}${v.fe.lema.slice(1)}.`); if (Math.random() < 0.4) subida(e.dimension, e.location, 0.8, { qtd: 14, tempo: 2, alto: 3, luz: true }); if (rei && dist(rei.location, e.location) < 20) ef(rei, "regeneration", 8, 1); }, 4); return true; }

// ---------- o futuro da vila: eras, aldeias filhas, fé ----------
const ERAS = [[0, "Aldeia"], [10, "Vila"], [24, "Vila Grande"], [40, "Cidade"], [65, "Cidade Grande"], [100, "Capital"], [150, "Metrópole"], [220, "Império"]];
export function eraDe(v) { const n = planta(v).obras.length + (v.feitas?.length ?? 0); let i = 0; while (i + 1 < ERAS.length && n >= ERAS[i + 1][0]) i++; const alem = n >= 220 ? Math.floor((n - 220) / 80) : 0; return { i: i + alem, n, nome: ERAS[i][1] + (alem ? ` de ${alem + 1} gerações` : "") }; }
export const habitantes = (v) => planta(v).obras.reduce((n, o) => n + o[4].length, 0) + (v.hab ?? 0);
cada(600, () => { for (const v of listaVilas()) tentar(() => { const p = jogadores().find((q) => q.id === v.dono && q.dimension.id === v.d); if (!p || cfg(p, "vila_cresce", true) === false) return; const era = eraDe(v), perto = dist(p.location, v) < raioDe(v) + 60;
  if (v.era === undefined) v.era = era.i; else if (era.i > v.era) { v.era = era.i; noticia(v, `viramos ${era.nome}`); p.onScreenDisplay.setTitle("§d" + nomeVila(v), { subtitle: `§fagora é ${era.nome}, com ${habitantes(v)} habitantes`, fadeInDuration: 8, stayDuration: 60, fadeOutDuration: 14 }); som(p.dimension, "random.levelup", p.location); }
  if (!v.fe && perto && world.getDay() > (v.nasceu ?? 0) && Math.random() < 0.12) { const g = p.dimension.getEntities({ type: ID }).filter((e) => P(e, "vila") === v.i && oficioDe(e) !== K.crianca && !ocupado(e)); const e = g.find((x) => /sabio|sonhador/.test(jeitoNome(x))) ?? g[0]; if (e && g.length > 7) fundarFe(v, e); }
  // cidade grande manda gente fundar outra aldeia
  const filhas = listaVilas().filter((w) => w.pai === v.i).length, dias = world.getDay() - (v.partiu ?? v.nasceu ?? 0); if (era.i >= 2 && filhas < era.i - 1 && dias >= 3 && minhasVilas(p).length < 14 && !est(p).fundando) expedicao(p, v); }, "futuro"); }, "futuro das vilas");
/** o grupo procura até oito rumos diferentes: rio, mar e serra não prestam para morar */
export function expedicao(p, v, n = 0, rumo = sorte(0, 6.28)) {
  const outro = () => { if (n < 7) depois(10, () => { if (p.isValid) expedicao(p, v, n + 1, rumo); }); }, a = rumo + n * 2.4, r = raioDe(v) + 130 + n * 12, tipo = escolha(["aldeia", "aldeia", "mercado"]), c = { x: Math.round(v.x + Math.cos(a) * r), y: v.y, z: Math.round(v.z + Math.sin(a) * r) }, d = p.dimension; v.partiu = world.getDay(); salvarVilas(); if (listaVilas().some((w) => w.d === v.d && Math.hypot(w.x - c.x, w.z - c.z) < raioDe(w) + 90)) return outro();
  comArea(d, { x: c.x - 24, y: 0, z: c.z - 24 }, { x: c.x + 24, y: 0, z: c.z + 24 }, () => { const l = [[0, 0], [-20, -20], [20, 20], [-20, 20], [20, -20]].map(([x, z]) => terreno(d, c.x + x, c.z + z, 100, 150, 90)), b = l[0] === undefined ? undefined : bloco(d, { x: c.x, y: l[0] - 1, z: c.z }); if (!p.isValid) return; if (l.some((y) => y === undefined) || Math.max(...l) - Math.min(...l) > 14 || Math.max(...l) > 140 || b?.isLiquid) return outro();
    /** @type {any} */ const w = fundar(p, tipo, { onde: { ...c, y: l.sort((m, n) => m - n)[2] }, calado: true, pai: v.i }); if (!w) return; if (v.fe) w.fe = { ...v.fe, n: 1 }; noticia(v, `um grupo partiu e fundou ${nomeVila(w)}`); noticia(w, `viemos de ${nomeVila(v)} recomeçar aqui`); aviso(p, `§d${nomeVila(v)} mandou gente fundar ${nomeVila(w)}§7, em ${c.x}, ${c.z}`); }, 400);
}

// ---------- assunto: nunca a mesma conversa ----------
FALAS_POVO.f = (e, o) => { const v = vilaDe(e), j = jeitoDe(e), r = Math.random(), q = v?.jornal?.length ? escolha(v.jornal) : undefined, h = world.getTimeOfDay(), dono = jogadores().find((p) => p.id === P(e, "dono")); if (q && r < 0.3) return `Soube? ${q.t[0].toUpperCase()}${q.t.slice(1)}.`; if (o && r < 0.42) return escolha([`E aí, ${nomeDe(o)}, dormiu bem?`, `${nomeDe(o)}, você trabalha demais.`, `Senti sua falta na praça, ${nomeDe(o)}.`]); if (dono && r < 0.5) return escolha([`O Sensei ${dono.name} passou por aqui hoje.`, `Um dia quero lutar como o Sensei.`, `Dizem que o Sensei vira pétala e some.`]); if (r < 0.58) return h < 3000 ? "Manhã boa para trabalhar." : h > 10500 ? "O sol já vai embora." : "Que calor hoje."; if (v?.fe && r < 0.64) return `${v.fe.lema[0].toUpperCase()}${v.fe.lema.slice(1)}.`; return r < 0.86 ? escolha(j.fala) : escolha(FRASES); };

// ---------- quem é odiado não entra de graça ----------
cada(60, () => { for (const p of jogadores()) for (const v of listaVilas()) { if (v.dono === p.id || v.d !== p.dimension.id || fama(v, p) > -60 || dist(p.location, v) > raioDe(v)) continue; const g = p.dimension.getEntities({ type: ID, location: p.location, maxDistance: 14 }).find((e) => luta(oficioDe(e)) && P(e, "vila") === v.i && !tretas.has(e.id)); if (g && p.matches({ families: ["player"] }) && !["Creative", "Spectator"].includes(String(p.getGameMode())) && (est(p).expulso ?? 0) < system.currentTick) { est(p).expulso = system.currentTick + 900; brigar(g, p, "Você não é bem-vindo aqui!"); } } }, "expulsar");
// explosão ou Oni que quebra casa: o construtor fica sabendo e conserta
export function danificar(dimId, c) { const v = listaVilas().find((q) => q.d === dimId && Math.hypot(q.x - c.x, q.z - c.z) < raioDe(q) + 10); if (!v) return; const o = [...planta(v).obras, ...(v.feitas ?? [])].find(([k, x, z, r]) => { const t = OBRAS[k].tam, w = (r % 2 ? t[2] : t[0]) / 2, h = (r % 2 ? t[0] : t[2]) / 2; return Math.abs(v.x + x - c.x) <= w && Math.abs(v.z + z - c.z) <= h; }); if (!o || v.danos?.some((d) => d[1] === o[1] && d[2] === o[2])) return; (v.danos ??= []).push(o.slice(0, 4)); noticia(v, `quebraram ${OBRAS[o[0]].nome}, o construtor vai consertar`); salvarVilas(); }
world.afterEvents.blockExplode.subscribe(({ block: b }) => tentar(() => { if (listaVilas().length) danificar(b.dimension.id, b.location); }, "explosão na vila"));
export { nomeTecnica, rotina, batizar, tremer, alvoDe };
