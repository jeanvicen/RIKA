import { ItemStack, CommandPermissionLevel, world } from '@minecraft/server';
import { ActionFormData, ModalFormData } from '@minecraft/server-ui';
import { GRUPOS, KATANA, NS, PODERES, cfg, cfgMundo, salvarCfg, salvarMundo } from './config.js';
import { avisar, chao, depois } from './util.js';
import { est, falta, equipar, dizer, possui } from './estado.js';
import { som } from './efeitos.js';
import { desfazer, temDesfazer, zonas, salvarZonas } from './terreno.js';
import { lancar } from './controles.js';

const I = n => `textures/ui/kurokami/${n}`;
/** Mostra um formulário; se o jogador ainda estiver com a tela ocupada, tenta de novo algumas vezes. */
async function mostrar(p, f, tent = 6) {
  for (let i = 0; i < tent; i++) {
    const r = await f.show(p);
    if (r.canceled && String(r.cancelationReason) === 'UserBusy') { await new Promise(ok => depois(4, () => ok(undefined))); if (!p.isValid) return undefined; continue; }
    return r.canceled ? undefined : r;
  }
  return undefined;
}
export async function abrirMenu(p) {
  const s = est(p);
  if (s.menu) return;
  s.menu = true;
  try {
    som(p.dimension, 'menu', p.location, .7);
    const f = new ActionFormData().title('§5§lKUROKAMI').body('§7Escolha um poder. Ele fica na katana:\n§dtoque§7, §dsegure e solte§7 ou use §dagachado§7.');
    const lista = /** @type {any[]} */ ([]);
    for (const g of GRUPOS) {
      for (const k of PODERES.filter(q => q.grupo === g.id)) { f.button(`${s.eq === k.id ? '§5◆ ' : ''}§0${k.nome}\n§8${s.eq === k.id ? g.nome + ': na katana' : Object.values(k.golpes).map(v => v[0]).join(' · ')}`, I(k.id)); lista.push(() => poder(p, k)); }
    }
    f.button('§0Selos\n§8Um botão na barra para cada poder', I('livro')); f.button('§0Pegar a katana', I('config'));
    f.button('§0Terreno e proteção\n§8O que os poderes podem quebrar', I('terreno')); f.button('§0Configurações\n§8Recargas, câmera, gráficos', I('config')); f.button('§0Como usar', I('livro'));
    lista.push(() => selos(p), () => pegar(p), () => terreno(p), () => configs(p), () => ajuda(p));
    const r = await mostrar(p, f);
    if (!r || r.selection === undefined || !p.isValid) return;
    s.menu = false;
    await lista[r.selection]();
  } catch (e) { avisar(e); } finally { s.menu = false; }
}
/** Tela do poder: já equipa e deixa lançar cada técnica pelo botão. */
async function poder(p, k) {
  equipar(p, k.id); dizer(p, '§d' + k.nome);
  const gs = Object.entries(k.golpes).filter(([g]) => !(g === 'roxo' && !est(p).azul) && !(['atirar', 'rajada', 'asas', 'pilar'].includes(g) && !est(p).blocos));
  const f = new ActionFormData().title('§5' + k.nome).body(`§7${k.uso}`).button('§5Pronto, vou usar', I(k.id));
  for (const [g, v] of gs) { const t = falta(p, `${k.id}:${g}`); f.button(`§0Lançar ${v[0]}\n${t > 0 ? `§cRecarga: ${Math.ceil(t)}s` : '§8Carga média'}`, I(k.id)); }
  const r = await mostrar(p, f);
  if (!r?.selection || !p.isValid) return;
  const g = gs[r.selection - 1][0]; depois(4, () => lancar(p, k.id, g, 2));
}
function bolsa(p) { return p.getComponent('minecraft:inventory')?.container; }
function pegar(p) {
  const c = bolsa(p); if (!c) return;
  if (possui(p)) return dizer(p, '§7A katana já está com você');
  if (String(p.getGameMode()) !== 'Creative' && !manda(p)) return dizer(p, '§cNo sobrevivência, só quem administra o mundo pega por aqui');
  dizer(p, c.addItem(new ItemStack(KATANA, 1)) ? '§eInventário cheio' : '§dKurokami entregue');
}

async function selos(p) {
  const f = new ActionFormData().title('§5Selos').body('§7Cada selo é um botão na barra com um poder: toque, segure ou use agachado, igual à katana. Precisa ter a katana no inventário.').button('§5Receber todos', I('livro')).button('§0Selo do Menu', I('menu'));
  for (const k of PODERES) f.button('§0' + k.nome, I(k.id));
  f.button('§cGuardar todos os selos', I('config'));
  const r = await mostrar(p, f);
  if (!r || r.selection === undefined) return;
  const c = bolsa(p); if (!c) return;
  const ids = ['menu', ...PODERES.map(k => k.id)], tem = id => { for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === id) return true; return false; };
  if (r.selection === ids.length + 1) { for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId.startsWith(NS + ':selo_')) c.setItem(i); return dizer(p, '§7Selos guardados'); }
  let n = 0, cheio = false;
  for (const k of r.selection === 0 ? ids : [ids[r.selection - 1]]) { const id = `${NS}:selo_${k}`; if (tem(id)) continue; if (c.addItem(new ItemStack(id, 1))) { cheio = true; break; } n++; }
  dizer(p, cheio ? '§eInventário cheio: libere espaço para o resto' : n ? '§dSelos entregues' : '§7Você já tem esse selo');
}

/** Regras do mundo: quem comanda é o dono/operador; em mundo solo, o próprio jogador. */
function manda(p) { return p.commandPermissionLevel >= CommandPermissionLevel.GameDirectors || world.getAllPlayers().length === 1; }

async function terreno(p) {
  const M = { protegido: 'Protegido: nada quebra', natural: 'Natural: quebra só a natureza e desvia de construções', total: 'Total: quebra quase tudo (menos baús e afins)' };
  const f = new ActionFormData().title('§5Terreno e proteção').body(`§7Modo atual: §f${M[cfgMundo().terreno]}\n§7Zonas protegidas: §f${zonas().length}`)
    .button('Modo Protegido', I('config')).button('Modo Natural (recomendado)', I('terreno')).button('§cModo Total', I('atomic'))
    .button(`Desfazer última destruição\n§8${temDesfazer()} blocos guardados`, I('desfazer')).button('Proteger área aqui (raio 24)', I('terreno')).button('Tirar proteção daqui', I('config'));
  const r = await mostrar(p, f);
  if (!r || r.selection === undefined || !p.isValid) return;
  const i = r.selection;
  if (i !== 3 && !manda(p)) return dizer(p, '§cSó quem administra o mundo muda isso');
  if (i < 3) { const modo = ['protegido', 'natural', 'total'][i]; salvarMundo({ terreno: modo }); return dizer(p, '§dTerreno: §f' + M[modo]); }
  if (i === 3) { if (!desfazer(n => { if (p.isValid) dizer(p, `§d${n} blocos devolvidos`); })) dizer(p, '§7Nada para desfazer'); return; }
  const l = chao(p.location), d = p.dimension.id;
  if (i === 4) { if (zonas().length >= 40) return dizer(p, '§cLimite de 40 zonas'); salvarZonas([...zonas(), { n: p.name, d, ...l, r: 24 }]); return dizer(p, '§aÁrea protegida'); }
  const z = zonas().filter(k => !(k.d === d && Math.abs(k.x - l.x) <= k.r && Math.abs(k.z - l.z) <= k.r));
  dizer(p, z.length < zonas().length ? '§eProteção removida' : '§7Nenhuma zona aqui'); salvarZonas(z);
}

async function configs(p) {
  const c = cfg(p), m = cfgMundo(), Q = ['auto', 'leve', 'cinema'], A = ['inimigos', 'todos'], T = [0, 20, 60];
  const f = new ModalFormData().title('§5Configurações')
    .dropdown('Qualidade dos efeitos', ['Automática', 'Leve (celular modesto)', 'Cinematográfica'], { defaultValueIndex: Math.max(0, Q.indexOf(c.qualidade)) })
    .toggle('Câmera de cinema', { defaultValue: c.camera }).toggle('Tremor de tela', { defaultValue: c.tremor })
    .dropdown('Poderes acertam', ['Só inimigos', 'Todas as criaturas (menos pets e nomeados)'], { defaultValueIndex: Math.max(0, A.indexOf(c.alvos)) })
    .dropdown('Duração dos domínios', ['Sem limite', '20 segundos', '60 segundos'], { defaultValueIndex: Math.max(0, T.indexOf(c.tempoDominio)) })
    .toggle('Recarga dos poderes (vale para o mundo)', { defaultValue: m.recargas }).toggle('Poderes ferem outros jogadores (vale para o mundo)', { defaultValue: m.pvp }).submitButton('Salvar');
  const r = await mostrar(p, f);
  if (!r?.formValues || !p.isValid) return;
  const [q, cam, tre, al, td, recargas, pvp] = /** @type {any[]} */ (r.formValues);
  salvarCfg(p, { qualidade: Q[q], camera: cam, tremor: tre, alvos: A[al], tempoDominio: T[td] });
  if (pvp !== m.pvp || recargas !== m.recargas) { if (manda(p)) salvarMundo({ pvp, recargas }); else return dizer(p, '§cSó quem administra o mundo muda recarga e PvP'); }
  dizer(p, '§dConfigurações salvas');
}
async function ajuda(p) {
  await mostrar(p, new ActionFormData().title('§5Como usar').body([
    '§dToque§r: técnica rápida.', '§dSegure e solte§r: técnica carregada, com até três níveis.', '§dAgachado§r: outras técnicas, nos poderes que têm.',
    '§dMenu§r: agachar + atacar, o Selo do Menu ou §d/kurokami:menu§r. Nos poderes sem técnica agachado, agachar + usar também abre.', '',
    ...PODERES.map(k => `§5${k.nome}§r: ${k.uso}.`), '',
    '§5Domínios§r (Horizonte, Santuário e Domo): sem recarga e sem tempo. Use de novo para fechar. Sair da barreira também fecha.',
    '', '§7Quebrou o que não devia? Terreno e proteção > Desfazer última destruição.', '§8Poderes inspirados no God Caster, de TheDemonTuan.'].join('\n')).button('Fechar'));
}
