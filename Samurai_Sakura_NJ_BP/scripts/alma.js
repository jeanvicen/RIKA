// O painel da alma: tudo o que ele sabe fazer, pelo corpo de quem carrega a Lâmina Viva, e a mochila dessa pessoa.
import { est, tentar, inv, mao, veste, vestir, aviso, dar, comoAlma, acima, fx, som, frente, soma, bloco, vazio, N } from "./nucleo.js";
import { tela } from "./tela.js";
import { lancar, PODERES } from "./registro.js";
import { portador, pactuar, sairDaEspada, AJUDAS, ajudar, tecnicaDaAlma } from "./viva.js";
import { painel, virar, espada } from "./menu.js";
import { diferente, voltarCorpo } from "./volta.js";
import { habilidade } from "./formas.js";
import { poderDoDeus } from "./deuses.js";
import { poderDaSerpente } from "./serpente.js";
import { sopro } from "./servos.js";

const IC = "textures/njsakura/icones/";
/** quem está com ele agora; se o pacto ainda não fechou, fecha */
function com(p) { const h = portador(p); if (!h) return; if (est(h.q).alma !== p.id) pactuar(p, h.q); return h; }
export function pacto(p) {
  const s = est(p), h = com(p); if (!h) return tela(p, "Lâmina Viva", "Esperando alguém pegar você.", [["Voltar ao normal", () => sairDaEspada(p)]]);
  const q = h.q, i = s.viva.arma ?? -1, nele = (f) => () => { const k = com(p); if (k) comoAlma(p, k.q, () => f(k.q)); else aviso(p, "§7Ninguém está com você agora"); };
  tela(p, "Lâmina Viva", `Com ${q.name}, ${h.segura ? "na mão" : "na mochila"}. Quem decide bater é essa pessoa; os poderes são seus e saem do corpo dela.\nO cristal solta: ${i >= 0 ? AJUDAS[i][0] : PODERES.get(s.viva.poder)?.nome ?? "a próxima técnica"}.`, [["Voltar ao normal\nSair da espada", () => sairDaEspada(p), IC + "petala"],
    ["Todos os meus poderes\nO painel inteiro, pelo corpo dessa pessoa", nele(painel), IC + "orbe"], [`Mochila de ${q.name}\nVer e mexer em tudo`, () => mochila(p), IC + "m_casulo"],
    ...(diferente(q) ? [[`${q.name} volta ao normal\nDesfazer a transformação`, nele(voltarCorpo), IC + "petala"]] : []), [`Transformar ${q.name}\nBicho, bloco, deus`, nele(virar), IC + "m_dragao"], ["Respirações\nEscolher e soltar as técnicas", nele(espada), IC + "espada_viva"],
    ["Próxima técnica\nO cristal também solta", () => { s.viva.arma = -1; s.viva.poder = undefined; tecnicaDaAlma(p, false); }], ["Suprema\nA técnica mais forte", () => tecnicaDaAlma(p, true)], ...AJUDAS.map(([n], k) => [`${k === i ? "» " : ""}${n}`, () => { s.viva.arma = k; ajudar(p, k); }])]);
}
/** usar o cristal: a habilidade do corpo em que a pessoa está, ou o último poder escolhido, ou a próxima técnica */
export function armada(p) {
  const h = com(p); if (!h) return pacto(p); const q = h.q, s = est(p), e = est(q), i = s.viva.arma ?? -1;
  comoAlma(p, q, () => { if (e.forma) return void habilidade(q); if (e.gigante) return void poderDoDeus(q); if (poderDaSerpente(q) || sopro(q)) return; if (i >= 0) ajudar(p, i); else if (PODERES.has(s.viva.poder)) lancar(q, s.viva.poder, false); else tecnicaDaAlma(p, false); });
}

// ---------- a mochila de quem carrega ----------
const CORPO = [["Head", "Cabeça"], ["Chest", "Peito"], ["Legs", "Pernas"], ["Feet", "Pés"], ["Offhand", "Outra mão"]], DISFARCE = /^njsakura:(forma_|deus_|furia_|kagune_|cobras_|avatar|asas)/;
const ondeVeste = (id) => (/helmet$|skull$|_head$|carved_pumpkin$|chapeu/.test(id) ? "Head" : /chestplate$|elytra$|roupa_|cristal_peito/.test(id) ? "Chest" : /leggings$|hakama_|cristal_pernas/.test(id) ? "Legs" : /boots$|tabi_|cristal_pes/.test(id) ? "Feet" : /shield$|totem_of_undying$|arrow$|map$/.test(id) ? "Offhand" : undefined);
const lugar = (i, q) => (i < 9 ? `Mão ${i + 1}${i === q.selectedSlotIndex ? " (segurando)" : ""}` : `Mochila ${i - 8}`), alma = (it) => it?.typeId === N + "espada_viva";
const nome = (antes, it, depois = "") => ({ rawtext: [{ text: antes }, it.nameTag ? { text: it.nameTag.replace(/§./g, "") } : { translate: it.localizationKey }, { text: (it.amount > 1 ? ` x${it.amount}` : "") + depois }] });
const igual = (a, b) => a?.typeId === b?.typeId && a?.amount === b?.amount;
export function mochila(p) {
  const h = com(p); if (!h) return pacto(p); const q = h.q, c = inv(q), o = [];
  for (const [k, n] of CORPO) { const it = veste(q, k); if (it && !DISFARCE.test(it.typeId)) o.push([nome(`${n}: `, it), () => vestido(p, k, it)]); }
  for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it) o.push([nome(`${lugar(i, q)}: `, it), () => peca(p, i, it)]); }
  tela(p, `Mochila de ${q.name}`, `Toque em um item para mexer. ${c.emptySlotsCount} lugares vazios.`, [["Dar algo meu\nPassar um item da sua mochila", () => meus(p)], ...o], () => pacto(p));
}
/** só mexe se o item ainda estiver lá: a pessoa também está usando a mochila */
function mexer(p, i, it, f) { const h = com(p); if (!h) return aviso(p, "§7Ninguém está com você agora"); const c = inv(h.q); if (it && !igual(c.getItem(i), it)) { aviso(p, "§7Esse item mudou de lugar"); return mochila(p); } tentar(() => f(h.q, c), "mochila"); som(h.q.dimension, "random.pop", h.q.location, 1.4, 0.4); mochila(p); }
function peca(p, i, it) {
  const q = com(p)?.q; if (!q) return pacto(p); const k = ondeVeste(it.typeId), viva = alma(it), l = [];
  if (i !== q.selectedSlotIndex) l.push(["Colocar na mão", () => mexer(p, i, it, (x, c) => { if (i < 9) x.selectedSlotIndex = i; else c.swapItems(i, x.selectedSlotIndex, c); })]);
  l.push(["Mudar de lugar", () => { const c = inv(q); tela(p, "Para onde?", "Se já tiver algo lá, os dois trocam.", [...Array(c.size).keys()].filter((n) => n !== i).map((n) => { const a = c.getItem(n); return [a ? nome(`${lugar(n, q)}: `, a) : `${lugar(n, q)}: vazio`, () => mexer(p, i, it, (_, d) => d.swapItems(i, n, d))]; }), () => peca(p, i, it)); }]);
  if (k) l.push(["Vestir", () => mexer(p, i, it, (x, c) => { const a = veste(x, k); if (a && DISFARCE.test(a.typeId)) return aviso(p, "§7Volte essa pessoa ao normal primeiro"); const um = it.clone(); um.amount = k === "Offhand" ? it.amount : 1; vestir(x, k, um); if (it.amount > um.amount) { const r = it.clone(); r.amount = it.amount - um.amount; c.setItem(i, r); if (a) dar(x, a); } else c.setItem(i, a); })]);
  if (!viva) l.push(["Jogar no chão", () => mexer(p, i, it, (x, c) => { c.setItem(i); const f = frente(x), v = soma(acima(x.location, 1.2), f, 2), b = bloco(x.dimension, v), e = x.dimension.spawnItem(it, b && vazio(b) ? v : acima(x.location, 1.2)); e.applyImpulse({ x: f.x * 0.35, y: 0.15, z: f.z * 0.35 }); })], ["Guardar comigo\nVai para a sua mochila", () => mexer(p, i, it, (_, c) => { const r = inv(p).addItem(it); c.setItem(i, r); if (r) aviso(p, "§7Sua mochila encheu"); })]);
  tela(p, "Item", nome("", it), l, () => mochila(p));
}
function vestido(p, k, it) { tela(p, "Item", nome("", it), [["Tirar\nVai para a mochila dessa pessoa", () => mexer(p, 0, undefined, (q) => { if (!igual(veste(q, k), it)) return; if (!inv(q).emptySlotsCount) return aviso(p, "§7A mochila está cheia"); vestir(q, k); dar(q, it); })]], () => mochila(p)); }
function meus(p) { const c = inv(p), l = []; for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it && it.typeId !== N + "orbe") l.push([nome("", it), () => mexer(p, 0, undefined, (q) => { if (!igual(c.getItem(i), it)) return; const r = inv(q).addItem(it); c.setItem(i, r); if (r) aviso(p, "§7A mochila dessa pessoa encheu"); })]); } tela(p, "Dar algo meu", l.length ? "Toque para passar." : "Sua mochila está vazia.", l, () => mochila(p)); }
export { mao, fx };
