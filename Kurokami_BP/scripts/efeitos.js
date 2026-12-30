import { world, system, MolangVariableMap, EasingType } from '@minecraft/server';
import { NS, TOM, cfg } from './config.js';
import { avisar, tente, depois, yaw180, clamp } from './util.js';

/** Efeitos 3D vivos: id -> entidade. O que não estiver aqui é sobra de sessão antiga e é removido. */
const vivos = new Map();
const LIMITE = 72;
const PADRAO = { escala: 1, yaw: 0, pitch: 0, roll: 0, dur: 2, dist: 0, var: 0, cor: 0, fechar: false };
export const SEM_FIM = 99999;

/** Cria um efeito 3D. dur em segundos; some sozinho no fim (exceto SEM_FIM). */
export function vfx(dim, tipo, pos, o = {}) {
  if (vivos.size >= LIMITE && !o.fixo) return undefined;
  try {
    const p = { ...PADRAO, ...o };
    const e = dim.spawnEntity(`${NS}:${tipo}`, pos);
    vivos.set(e.id, e);
    e.setProperty(NS + ':yaw', yaw180(p.yaw)); e.setProperty(NS + ':pitch', clamp(p.pitch, -90, 90)); e.setProperty(NS + ':roll', yaw180(p.roll));
    e.setProperty(NS + ':dur', p.dur); e.setProperty(NS + ':dist', p.dist); e.setProperty(NS + ':var', p.var); e.setProperty(NS + ':cor', p.cor);
    e.setProperty(NS + ':escala', p.escala);
    if (p.dur < SEM_FIM) depois(p.dur * 20 + 3, () => apagar(e));
    return e;
  } catch (e) { avisar(e); return undefined; }
}
export function apagar(e) {
  if (!e) return;
  vivos.delete(e.id);
  try { if (e.isValid) e.remove(); } catch (x) { avisar(x); }
}
/** Toca a animação de encerramento e só depois remove. */
export function encerrar(e, ticks = 30) {
  if (!e?.isValid) return apagar(e);
  tente(() => e.setProperty(NS + ':fechar', true));
  depois(ticks, () => apagar(e));
}
export function mover(e, pos) { try { if (e?.isValid) e.teleport(pos); } catch (x) { avisar(x); } }
/** Muda propriedades de um efeito vivo (o cliente recebe na hora). */
export function ajustar(e, o) {
  if (!e?.isValid) return;
  tente(() => { for (const k in o) e.setProperty(`${NS}:${k}`, k === 'yaw' || k === 'roll' ? yaw180(o[k]) : k === 'pitch' ? clamp(o[k], -90, 90) : o[k]); });
}
export const folga = () => LIMITE - vivos.size;

function sobra(e) {
  try { if (e.isValid && !vivos.has(e.id) && e.matches({ families: ['kurokami_vfx'] })) e.remove(); } catch (x) { avisar(x); }
}
export function iniciarLimpeza() {
  world.afterEvents.entityLoad.subscribe(ev => { if (ev.entity?.isValid && ev.entity.typeId.startsWith(NS + ':')) system.run(() => sobra(ev.entity)); });
  system.runInterval(() => {
    for (const [id, e] of vivos) if (!e.isValid) vivos.delete(id);
    const dims = new Set(world.getAllPlayers().map(p => p.dimension));
    for (const d of dims) tente(() => { for (const e of d.getEntities({ families: ['kurokami_vfx'] })) sobra(e); });
  }, 200);
}

/** vars.cor: número da paleta ou [r,g,b]. As outras viram variable.* da partícula. */
export function part(dim, nome, pos, vars) {
  try {
    const m = new MolangVariableMap(), { cor = 0, ...v } = vars ?? {}, t = Array.isArray(cor) ? cor : TOM[cor];
    m.setFloat('variable.r', t[0]); m.setFloat('variable.g', t[1]); m.setFloat('variable.b', t[2]);
    for (const k in v) m.setFloat('variable.' + k, v[k]);
    dim.spawnParticle(`${NS}:${nome}`, pos, m);
  } catch (e) { avisar(e); }
}
export function som(dim, id, pos, volume = 1, pitch = 1) {
  try { dim.playSound(`${NS}.${id}`, pos, { volume, pitch }); } catch (e) { avisar(e); }
}
/** Impacto padrão: clarão, estilhaços e anel. */
export function impacto(dim, pos, tam = 1, cor = 0) {
  part(dim, 'flash', pos, { tam: tam * 1.6, cor }); part(dim, 'impacto', pos, { tam, cor });
  part(dim, 'anel', { x: pos.x, y: pos.y + .1, z: pos.z }, { raio: tam * 2.2, vida: .5, cor });
}
export function golpe(dim, pos, tam = 1.6, cor = 0) { part(dim, 'corte', pos, { tam, ang: Math.random() * 360, cor }); }

const perto = (dim, pos, r) => { try { return dim.getPlayers({ location: pos, maxDistance: r }); } catch { return []; } };
export function tremer(dim, pos, r, forca, seg) {
  for (const p of perto(dim, pos, r)) if (cfg(p).tremor) tente(() => p.runCommand(`camerashake add @s ${forca} ${seg} positional`));
}
/** poses que ficam enquanto o jogador segura o item */
const SEGURA = new Set(['carregar', 'erguer', 'arco', 'tensao']);
export function anim(p, nome) {
  try { p.playAnimation(`animation.${NS}.j.${nome}`, { controller: 'kurokami_ctrl', blendOutTime: .15, ...(SEGURA.has(nome) ? { stopExpression: '!q.is_using_item' } : nome === 'voo' ? { stopExpression: 'q.is_on_ground' } : {}) }); } catch (e) { avisar(e); }
}

// ---------------------------------------------------------------- neblina (escurece o céu)
export function neblina(p, id) { tente(() => p.runCommand(`fog @s push ${NS}:fog_${id} kurokami_${id}`)); }
export function semNeblina(p, id) { try { if (p.isValid) p.runCommand(`fog @s remove kurokami_${id}`); } catch (e) { avisar(e); } }
export function limparNeblina(p) { for (const i of ['gelo', 'horizonte', 'santuario', 'atomico', 'estrela', 'dominio', 'apocalipse', 'abismo']) semNeblina(p, i); }

export function clarao(p, cor, entra, fica, sai) {
  tente(() => p.camera.fade({ fadeColor: { red: cor[0], green: cor[1], blue: cor[2] }, fadeTime: { fadeInTime: entra, holdTime: fica, fadeOutTime: sai } }));
}

// ---------------------------------------------------------------- câmera de cinema
/** quadros: [{t (ticks), de, para, seg}] em volta do jogador. Encurta a distância se houver parede no caminho. */
export function cinema(p, quadros, fim) {
  if (!cfg(p).camera) return;
  const dim = p.dimension, olho = p.getHeadLocation();
  const livre = alvo => {
    const d = { x: alvo.x - olho.x, y: alvo.y - olho.y, z: alvo.z - olho.z }, L = Math.hypot(d.x, d.y, d.z) || 1;
    const u = { x: d.x / L, y: d.y / L, z: d.z / L };
    let k = L;
    try { const h = dim.getBlockFromRay(olho, u, { maxDistance: L, includePassableBlocks: false }); if (h) k = Math.max(1, Math.hypot(h.block.x + .5 - olho.x, h.block.y + .5 - olho.y, h.block.z + .5 - olho.z) - 1.2); } catch (e) { avisar(e); }
    return { x: olho.x + u.x * k, y: olho.y + u.y * k, z: olho.z + u.z * k };
  };
  for (const q of quadros) {
    const ir = () => {
      if (!p.isValid) return;
      p.camera.setCamera('minecraft:free', { location: livre(q.de), facingLocation: q.para, ...(q.seg ? { easeOptions: { easeTime: q.seg, easeType: q.tipo ?? EasingType.InOutSine } } : {}) });
    };
    if (q.t > 0) depois(q.t, ir); else tente(ir);
  }
  depois(fim, () => { if (p.isValid) p.camera.clear(); });
}
