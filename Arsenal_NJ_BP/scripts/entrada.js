// Conta agachadas: 2 = travesseiro, 3 = menu. Descer do travesseiro (que também é agachar) conta como a primeira.
import { system } from "@minecraft/server";
const JANELA = 8;                    // ticks entre uma agachada e outra (0,4 s)
const est = new Map();
export function agachou(p, acao, descendo = false) {
  const agora = system.currentTick;
  let s = est.get(p.id);
  if (!s || agora - s.ultimo > JANELA) s = { n: 0, ultimo: -99, descendo: false, vez: 0 };
  else if (agora - s.ultimo < 2 && (descendo || s.descendo) && s.n === 1) { s.descendo = true; return; }   // mesma agachada vista por dois eventos
  s.n++; s.ultimo = agora; s.descendo = s.descendo || descendo; const vez = ++s.vez; est.set(p.id, s);
  if (s.n >= 3) { est.delete(p.id); acao(3, s.descendo); return; }
  if (s.n === 2) system.runTimeout(() => { if (est.get(p.id) === s && s.vez === vez && p.isValid) { est.delete(p.id); acao(2, s.descendo); } }, JANELA);
}
export const esquece = (id) => est.delete(id);
