"""Fiscal do pacote: cada modelo tem o seu arquivo, nenhum nome de arquivo bate com o de outro mod, e nada que o jogo recuse passa daqui.

Motivo: na 1.1.0 doze animacoes sem osso nenhum ("bones": {}) estavam no mesmo arquivo de todas as outras. O jogo recusava o
arquivo inteiro e nada se mexia: asas, caudas, maldicao, deuses, a pose da katana. O servidor nao avisa, porque nao le esse arquivo."""
import json, os, re
import molang as M
def arquivo(nome):
    p = nome.split('.')[2:]   # animation.njsakura.X.Y
    return 'j_' + '_'.join(p[1].split('_')[:2 if p[1].startswith('k_') else 1]) if p[0] == 'j' else ('forma_' + '_'.join(p[1:]) if p[0] == 'forma' else p[0])
PASTAS = {'RP': ('animations', 'attachables', 'entity', 'models/entity', 'particles', 'fogs', 'animation_controllers', 'render_controllers'), 'BP': ('items', 'entities', 'blocks', 'recipes')}
def renomear(BP, RP):
    """dois pacotes com o mesmo caminho: o de cima apaga o de baixo. Com o prefixo ninguem mais divide caminho com este"""
    for lado, raiz in (('BP', BP), ('RP', RP)):
        for d in PASTAS[lado]:
            for r, _, fs in os.walk(f'{raiz}/{d}'):
                for f in fs:
                    if not f.startswith('njsakura'): os.replace(f'{r}/{f}', f'{r}/njsakura_{f}')
def ordenar(RP):
    """o pai sempre antes do filho"""
    for p in todos(RP, 'models/entity'):
        d = ler(p); mexeu = False
        for g in d['minecraft:geometry']:
            falta, fora, feitos = list(g['bones']), [], set()
            while falta:
                resto = [b for b in falta if b.get('parent') and b['parent'].lower() not in feitos and any(b['parent'].lower() == q['name'].lower() for q in falta)]
                for b in falta:
                    if b not in resto: fora.append(b); feitos.add(b['name'].lower())
                if len(resto) == len(falta): raise SystemExit(f'{p}: ossos em circulo')
                falta = resto
            if fora != g['bones']: g['bones'] = fora; mexeu = True
        if mexeu: json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
def ler(p): return json.load(open(p, encoding='utf8'))
def todos(raiz, d): return [f'{r}/{f}' for r, _, fs in os.walk(f'{raiz}/{d}') for f in fs if f.endswith('.json')]
OK_MATH = {'sin', 'cos', 'abs', 'min', 'max', 'mod', 'clamp', 'lerp', 'floor', 'ceil', 'pow', 'sqrt', 'exp', 'random', 'round', 'trunc', 'atan2', 'min_angle', 'hermite_blend', 'lerprotate', 'pi', 'ln', 'acos', 'asin', 'atan'}
OK_Q = {'life_time', 'anim_time', 'delta_time', 'modified_move_speed', 'modified_distance_moved', 'is_on_ground', 'is_sneaking', 'vertical_speed', 'yaw_speed', 'property', 'target_x_rotation', 'target_y_rotation', 'equipped_item_any_tag', 'body_y_rotation', 'head_x_rotation', 'head_y_rotation'}
def molang(e):
    if e.count('(') != e.count(')') or re.search(r'--|\+-|\+\+|\*\*|\(\)|[-+*/]$|[-+*/]\)|(?<!atan)\d\(|\)\d|\de[-+]?\d', e): return 'conta torta'
    f = {m for m in re.findall(r'math\.([a-z_0-9]+)', e.lower())} - OK_MATH
    if f: return f'math.{f}'
    try: M.ler(e)
    except M.Torta as x: return str(x)
def textos(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from textos(v)
    elif isinstance(o, list):
        for v in o: yield from textos(v)
def conferir(BP, RP):
    erros, A, G = [], {}, {}
    for p in todos(RP, 'animations'):
        d = ler(p)['animations']
        if not d: erros.append(f'{p}: vazio')
        for k, a in d.items():
            if k in A: erros.append(f'{k}: repetida')
            A[k] = a
            if not a.get('bones'): erros.append(f'{k}: sem osso')
            for b, c in a.get('bones', {}).items():
                if not c or set(c) - {'rotation', 'position', 'scale', 'relative_to'}: erros.append(f'{k}/{b}: osso vazio ou canal estranho {list(c)}')
                for canal, v in c.items():
                    if isinstance(v, dict) and canal != 'relative_to':
                        t = [float(x) for x in v]
                        if not t or t != sorted(t) or len(set(t)) != len(t): erros.append(f'{k}/{b}/{canal}: quadros fora de ordem {t[:6]}')
                    elif isinstance(v, list) and len(v) != 3: erros.append(f'{k}/{b}/{canal}: {len(v)} valores')
            for e in textos(a.get('bones', {})):
                m = e not in ('catmullrom', 'linear', 'entity') and molang(e)
                if m: erros.append(f'{k}: {m}: {e[:120]}')
    for p in todos(RP, 'models/entity'):
        for g in ler(p)['minecraft:geometry']:
            n, vistos = g['description']['identifier'], set(); n in G and erros.append(f'{n}: dois modelos com o mesmo nome'); G[n] = {b['name'].lower() for b in g['bones']}
            for b in g['bones']:
                if b['name'].lower() in vistos: erros.append(f'{n}: osso {b["name"]} repetido')
                if b.get('parent') and b['parent'].lower() not in vistos: erros.append(f'{n}: {b["name"]} antes do pai {b["parent"]}')
                vistos.add(b['name'].lower())
    PRONTAS = json.dumps([k for k in A])
    for d, chave in (('attachables', 'minecraft:attachable'), ('entity', 'minecraft:client_entity')):
        for p in todos(RP, d):
            D = ler(p)[chave]['description']; ossos = set().union(*[G.get(g, set()) for g in D.get('geometry', {}).values()] or [set()])
            for g in D.get('geometry', {}).values():
                if g.startswith('geometry.njsakura') and g not in G: erros.append(f'{p}: falta {g}')
            for k, a in D.get('animations', {}).items():
                if not a.startswith('animation.njsakura'): continue
                if a not in A: erros.append(f'{p}: falta {a}'); continue
                quem = {b.lower() for b in A[a]['bones']}
                if ossos and not quem & ossos: erros.append(f'{p}: {a} nao mexe em osso nenhum do modelo')
            S = D.get('scripts', {}); tem = set(); meu = D['identifier'].startswith('njsakura')
            for e in (S.get('initialize', []) + S.get('pre_animation', []) if meu else []):
                for c in [c for c in e.split(';') if c.strip()]:
                    try: n, a = M.contas(c); tem.add(n)
                    except (M.Torta, AttributeError) as x: erros.append(f'{p}: {x}: {c[:90]}')
            if d == 'attachables' and meu:
                L = [D['animations'][x] for x in S.get('animate', []) if isinstance(x, str) and D['animations'].get(x) in A]
                for a in L:
                    f = {v for e in textos(A[a]['bones']) if e not in ('catmullrom', 'linear', 'entity') for v in M.variaveis(M.ler(e))} - tem
                    if f: erros.append(f'{p}: {a} le {sorted(f)[:4]} que ninguem escreveu')
                # com tudo o que e arriscado falhando, a peca viva ainda tem de se mexer
                if re.search(r'kagune_|furia_|deus_', D['identifier']):
                    b = {}
                    for a in L:
                        if not a.endswith(('_r', '_f')): b.update(M.balanco(A[a]['bones']))
                    if max(b.values(), default=0) < 4: erros.append(f'{p}: parada quando as reacoes falham ({b})')
            usados = {next(iter(x)) if isinstance(x, dict) else x for x in D.get('scripts', {}).get('animate', [])}
            if usados - set(D.get('animations', {})): erros.append(f'{p}: animate sem dono {usados - set(D["animations"])}')
    if erros: raise SystemExit('FISCAL barrou:\n' + '\n'.join(erros[:40]) + f'\n({len(erros)} no total)')
    print('fiscal ok:', len(A), 'animacoes em', len(todos(RP, 'animations')), 'arquivos,', len(G), 'modelos')
