import { ItemStack, CommandPermissionLevel, world } from '@minecraft/server';
import { ActionFormData, ModalFormData } from '@minecraft/server-ui';
import { ABISMO, NS, PODERES, cfg, cfgMundo, salvarCfg, salvarMundo } from './config.js';
import { avisar, chao, depois } from './util.js';
import { est, falta, equipar, dizer } from './estado.js';
import { som } from './efeitos.js';
import { desfazer, temDesfazer, zonas, salvarZonas } from './terreno.js';
import { TAMANHOS, listar } from './muralha.js';
import { irAbismo } from './abismo.js';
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
    const f = new ActionFormData().title('§5§lKUROKAMI').body(`§7Toque num poder para lançar. Ele fica equipado:\n§7depois é só §dsegurar e soltar§7 a katana.`);
    for (const k of PODERES) {
      const t = falta(p, k.id), eq = s.eq === k.id ? '§d◆ ' : '';
      const e = k.id === 'dominio' && s.dominio ? '§bAberto: toque para fechar' : t > 0 ? `§cRecarga: ${Math.ceil(t)}s` : k.id === s.eq ? '§5Equipado' : '§8' + k.desc;
      f.button(`${eq}§0${k.nome}\n${e}`, I(k.id));
    }
    f.button('§0Botões na barra\n§8Um selo por poder, para tocar direto', I('livro'));
    f.button(`§0${p.dimension.id === ABISMO ? 'Voltar do Abismo' : 'Entrar no Abismo'}\n§8A dimensão escura`, I('portal'));
    f.button('§0Minhas muralhas\n§8Portão, trava e desfazer', I('muralha'));
    f.button('§0Terreno e proteção\n§8O que os poderes podem quebrar', I('terreno'));
    f.button('§0Configurações\n§8Gráficos, câmera, tamanhos', I('config'));
    f.button('§0Como usar', I('livro'));
    const r = await mostrar(p, f);
    if (!r || r.selection === undefined || !p.isValid) return;
    s.menu = false;
    const i = r.selection, n = PODERES.length;
    if (i < n) { equipar(p, PODERES[i].id); depois(4, () => lancar(p, PODERES[i].id, 1)); return; }
    await [selos, irAbismo, listar, terreno, configs, ajuda][i - n](p);
  } catch (e) { avisar(e); } finally { s.menu = false; }
}

async function selos(p) {
  const f = new ActionFormData().title('§5Botões na barra').body('§7Cada selo é um botão: toque e o poder sai. Precisa ter a katana no inventário.').button('§5Receber todos', I('livro'));
  for (const k of PODERES) f.button('§0' + k.nome, I(k.id));
  f.button('§cGuardar todos os selos', I('config'));
  const r = await mostrar(p, f);
  if (!r || r.selection === undefined) return;
  const c = p.getComponent('minecraft:inventory')?.container; if (!c) return;
  const tem = id => { for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === id) return true; return false; };
  if (r.selection === PODERES.length + 1) { for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId.startsWith(NS + ':selo_')) c.setItem(i); return dizer(p, '§7Selos guardados'); }
  let n = 0, cheio = false;
  for (const k of r.selection === 0 ? PODERES : [PODERES[r.selection - 1]]) { const id = `${NS}:selo_${k.id}`; if (tem(id)) continue; if (c.addItem(new ItemStack(id, 1))) { cheio = true; break; } n++; }
  dizer(p, cheio ? '§eInventário cheio: libere espaço para o resto' : n ? '§dSelos entregues' : '§7Você já tem esse selo');
}

/** Regras do mundo: quem comanda é o dono/operador; em mundo solo, o próprio jogador. */
function manda(p) { return p.commandPermissionLevel >= CommandPermissionLevel.GameDirectors || world.getAllPlayers().length === 1; }

async function terreno(p) {
  const M = { protegido: 'Protegido: nada quebra', natural: 'Natural: quebra só a natureza e desvia de construções', total: 'Total: quebra quase tudo (menos baús e afins)' };
  const f = new ActionFormData().title('§5Terreno e proteção').body(`§7Modo atual: §f${M[cfgMundo().terreno]}\n§7Zonas protegidas: §f${zonas().length}`)
    .button('Modo Protegido', I('manto')).button('Modo Natural (recomendado)', I('arvore')).button('§cModo Total', I('apocalipse'))
    .button(`Desfazer última destruição\n§8${temDesfazer()} blocos guardados`, I('passo')).button('Proteger área aqui (raio 24)', I('terreno')).button('Tirar proteção daqui', I('config'));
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
  const c = cfg(p), Q = ['auto', 'leve', 'cinema'], A = ['inimigos', 'todos'], T = [0, 20, 60];
  const f = new ModalFormData().title('§5Configurações')
    .dropdown('Qualidade dos efeitos', ['Automática', 'Leve (celular modesto)', 'Cinematográfica'], { defaultValueIndex: Math.max(0, Q.indexOf(c.qualidade)) })
    .toggle('Câmera de cinema no Domínio e no Apocalipse', { defaultValue: c.camera }).toggle('Tremor de tela', { defaultValue: c.tremor })
    .dropdown('Poderes acertam', ['Só inimigos', 'Todas as criaturas (menos pets e nomeados)'], { defaultValueIndex: Math.max(0, A.indexOf(c.alvos)) })
    .dropdown('Duração do Domínio', ['Sem limite', '20 segundos', '60 segundos'], { defaultValueIndex: Math.max(0, T.indexOf(c.tempoDominio)) })
    .dropdown('Tamanho da muralha', TAMANHOS.map(t => t.nome), { defaultValueIndex: Math.max(0, TAMANHOS.findIndex(t => t.r === c.muralha)) })
    .toggle('Duplo agachar usa o Passo Entre Mundos', { defaultValue: c.duploPasso }).toggle('Poderes ferem outros jogadores (vale para o mundo)', { defaultValue: cfgMundo().pvp }).submitButton('Salvar');
  const r = await mostrar(p, f);
  if (!r?.formValues || !p.isValid) return;
  const [q, cam, tre, al, td, mu, dp, pvp] = /** @type {any[]} */ (r.formValues);
  salvarCfg(p, { qualidade: Q[q], camera: cam, tremor: tre, alvos: A[al], tempoDominio: T[td], muralha: TAMANHOS[mu].r, duploPasso: dp });
  if (pvp !== cfgMundo().pvp) { if (manda(p)) salvarMundo({ pvp }); else return dizer(p, '§cSó quem administra o mundo muda o PvP'); }
  dizer(p, '§dConfigurações salvas');
}
async function ajuda(p) {
  await mostrar(p, new ActionFormData().title('§5Como usar').body([
    '§dSegurar e soltar§r a katana: carrega e lança o poder equipado. Três níveis de carga, cada um mais forte.',
    '§dToque rápido§r: lança a versão básica.', '§dAgachar + usar§r: abre este menu.', '§dAgachar + atacar§r: troca para o próximo poder.',
    '§dSelos§r: botões na barra, um para cada poder.', '',
    '§5Domínio§r: sem recarga e sem tempo. Use de novo para fechar. Sair da barreira também fecha.',
    '§5Muralha§r: o portão nasce para onde você está olhando e abre quando você chega. Use o poder de novo perto dela para trancar ou desfazer.',
    '§5Casa e Árvore§r: use de novo para voltar. Atacar disfarçado é emboscada.', '',
    '§7Quebrou o que não devia? Terreno e proteção > Desfazer última destruição.'].join('\n')).button('Fechar'));
}
