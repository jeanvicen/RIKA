"""Leitor de Molang com a gramatica do jogo, nem um simbolo a mais. Serve para tres coisas:
1. recusar o que o celular recusa e o desenho aceita (+ na frente de numero, .5 sem o zero): na 1.6 isso deixou a Kagune dura;
2. separar uma animacao em camadas: a onda pura (so tempo), as reacoes do corpo e a fisica. Se o aparelho recusar uma, as outras continuam;
3. medir quanto uma peca se mexe com tudo o que e arriscado falhando."""
import functools, math, re
_TOK = re.compile(r"\s*(?:(\d+(?:\.\d*)?)|('[^']*')|([A-Za-z_]\w*(?:(?:\.|->)[A-Za-z_]\w*)*)|(\?\?|==|!=|<=|>=|&&|\|\||[-+*/!?:<>(),;=]))")
_N = [('??',), ('||',), ('&&',), ('==', '!='), ('<', '<=', '>', '>='), ('+', '-'), ('*', '/')]
class Torta(ValueError): pass
def zeros(e): return re.sub(r'(^|[(,?:*/])\+(?=[\w(])', r'\1', re.sub(r'(?<![\w.)])\.(\d)', r'0.\1', e))
class _L:
    def __init__(s, e):
        s.t, i, e = [], 0, e.strip()
        while i < len(e):
            m = _TOK.match(e, i)
            if not m: raise Torta(f'simbolo estranho em {e[i:i + 14]!r}')
            i = m.end(); s.t.append(('n', float(m[1])) if m[1] else ('s', m[2]) if m[2] else ('i', m[3]) if m[3] else ('o', m[4]))
        s.i = 0
    def op(s, *x):
        if s.i < len(s.t) and s.t[s.i][0] == 'o' and s.t[s.i][1] in x: s.i += 1; return s.t[s.i - 1][1]
    def quer(s, x):
        if not s.op(x): raise Torta(f"esperava '{x}' depois de {''.join(str(k[1]) for k in s.t[max(0, s.i - 6):s.i])!r}")
    def tern(s):
        a = s.bin(0)
        if not s.op('?'): return a
        b = s.tern(); return ('?', a, b, s.tern() if s.op(':') else ('n', 0.))
    def bin(s, k):
        if k == len(_N): return s.un()
        a = s.bin(k + 1)
        while o := s.op(*_N[k]): a = (o, a, s.bin(k + 1))
        return a
    def un(s):
        o = s.op('-', '!')
        if o:
            if s.i < len(s.t) and s.t[s.i] == ('o', o): raise Torta(f'dois {o} seguidos')
            a = s.un(); return ('neg' if o == '-' else 'nao', a)
        if s.op('('): a = s.tern(); s.quer(')'); return a
        if s.i >= len(s.t) or s.t[s.i][0] == 'o': raise Torta(f"nao cabe {s.t[s.i][1] if s.i < len(s.t) else 'o fim'!r} depois de {''.join(str(k[1]) for k in s.t[max(0, s.i - 6):s.i])!r}")
        t, x = s.t[s.i]; s.i += 1
        if t != 'i': return (t, x)
        x = re.sub(r'^variable\.', 'v.', re.sub(r'^query\.', 'q.', x)); r = []
        if s.op('('):
            if not s.op(')'):
                r.append(s.tern())
                while s.op(','): r.append(s.tern())
                s.quer(')')
        return ('v', x) if x.startswith('v.') else ('f', x, *r)
@functools.lru_cache(400000)
def ler(e):
    s = _L(e); a = s.tern()
    if s.i < len(s.t): raise Torta(f"sobrou {s.t[s.i][1]!r}")
    return a
def contas(e):
    """pre_animation: 'v.x=...;' -> (nome, arvore)"""
    m = re.fullmatch(r'\s*(v(?:ariable)?\.\w+)\s*=(?!=)(.*?);?\s*', e, re.S)
    if not m: raise Torta(f'conta sem dono: {e[:50]}')
    return m[1].replace('variable.', 'v.'), ler(m[2])
@functools.lru_cache(400000)
def variaveis(a): return {a[1]} if a[0] == 'v' else set().union(*[variaveis(x) for x in a[1:] if isinstance(x, tuple)] or [set()])
def perguntas(a): return ({a[1]} if a[0] == 'f' else {'??'} if a[0] == '??' else set()).union(*[perguntas(x) for x in a[1:] if isinstance(x, tuple)] or [set()])
_F = {'sin': lambda x: math.sin(math.radians(x)), 'cos': lambda x: math.cos(math.radians(x)), 'abs': abs, 'min': min, 'max': max, 'mod': lambda a, b: math.fmod(a, b) if b else 0, 'clamp': lambda x, a, b: max(a, min(b, x)), 'floor': math.floor, 'ceil': math.ceil, 'round': lambda x: math.floor(x + .5), 'trunc': math.trunc, 'sqrt': lambda x: math.sqrt(max(0, x)), 'pow': lambda a, b: a ** b, 'exp': math.exp, 'atan2': lambda y, x: math.degrees(math.atan2(y, x)), 'lerp': lambda a, b, t: a + (b - a) * t, 'random': lambda a, b: (a + b) / 2, 'pi': lambda: math.pi, 'hermite_blend': lambda t: 3 * t * t - 2 * t ** 3, 'asin': lambda x: math.degrees(math.asin(x)), 'acos': lambda x: math.degrees(math.acos(x)), 'atan': lambda x: math.degrees(math.atan(x)), 'ln': math.log, 'min_angle': lambda x: (x + 180) % 360 - 180}
class Falta(Exception): pass
def vale(a, V, Q):
    """Falta: a variavel nao existe, e no jogo a conta inteira cai"""
    t = a[0]
    if t == 'n': return a[1]
    if t == 's': return a[1]
    if t == 'v':
        if a[1] not in V: raise Falta(a[1])
        return V[a[1]]
    if t == 'f':
        r = [vale(x, V, Q) for x in a[2:]]
        if a[1].lower().startswith('math.'): return _F[a[1][5:].lower()](*r)
        q = Q.get(a[1], 0); return q(*r) if callable(q) else q
    if t == 'neg': return -vale(a[1], V, Q)
    if t == 'nao': return float(not vale(a[1], V, Q))
    if t == '?': return vale(a[2] if vale(a[1], V, Q) else a[3], V, Q)
    if t == '??':
        try: return vale(a[1], V, Q)
        except Falta: return vale(a[2], V, Q)
    x, y = vale(a[1], V, Q), vale(a[2], V, Q)
    return {'+': lambda: x + y, '-': lambda: x - y, '*': lambda: x * y, '/': lambda: x / y if y else 0, '<': lambda: float(x < y), '>': lambda: float(x > y), '<=': lambda: float(x <= y), '>=': lambda: float(x >= y), '==': lambda: float(x == y), '!=': lambda: float(x != y), '&&': lambda: float(bool(x and y)), '||': lambda: float(bool(x or y))}[t]()
def _num(x): x = round(x, 4); return str(int(x)) if x == int(x) else f'{x:.4f}'.rstrip('0')
_P = {'?': 0, '??': 1, '||': 2, '&&': 3, '==': 4, '!=': 4, '<': 5, '<=': 5, '>': 5, '>=': 5, '+': 6, '-': 6, '*': 7, '/': 7}
def texto(a, p=0):
    t = a[0]
    if t == 'n': return _num(a[1]) if a[1] >= 0 and round(a[1], 4) != 0 else ('0' if round(a[1], 4) == 0 else f'(0-{_num(-a[1])})' if p else f'-{_num(-a[1])}')
    if t in 'sv': return a[1]
    if t == 'f': return a[1] + (f"({','.join(texto(x) for x in a[2:])})" if len(a) > 2 else '')
    if t == 'neg': return f'(0-{texto(a[1], 7)})' if p else f'0-{texto(a[1], 7)}'
    if t == 'nao': return f'!{texto(a[1], 9)}'
    if t == '?': s, q = f'{texto(a[1], 1)}?{texto(a[2], 1)}:{texto(a[3], 1)}', 0
    else: q = _P[t]; s = f'{texto(a[1], q)}{t}{texto(a[2], q + 1)}'
    return f'({s})' if q < p else s
def dobra(a):
    """junta o que ja e numero"""
    if a[0] in 'nsv': return a
    a = (a[0], a[1], *[dobra(x) for x in a[2:]]) if a[0] == 'f' else (a[0], *[dobra(x) for x in a[1:]]); t = a[0]; n = lambda x, v=None: x[0] == 'n' and (v is None or abs(x[1] - v) < 1e-9)
    if t == '?' and n(a[1]): return a[2] if a[1][1] else a[3]
    if (t == 'f' and a[1].startswith('math.') and len(a) > 2 and all(n(x) for x in a[2:]) and 'random' not in a[1]) or (t != 'f' and all(n(x) for x in a[1:])): return ('n', float(vale(a, {}, {})))
    if t == '*':
        if n(a[1], 0) or n(a[2], 0): return ('n', 0.)
        if n(a[1], 1): return a[2]
        if n(a[2], 1): return a[1]
    if t == '/' and (n(a[1], 0) or n(a[2], 1)): return a[1]
    if t in '+-' and n(a[2], 0): return a[1]
    if t == '+' and n(a[1], 0): return a[2]
    if t == '-' and n(a[1], 0): return ('neg', a[2])
    return a
def troca(a, V): return ('n', float(V[a[1]])) if a[0] == 'v' and a[1] in V else tuple(troca(x, V) if isinstance(x, tuple) else x for x in a)
def _soma(a, s=1):
    if a[0] == '+': return _soma(a[1], s) + _soma(a[2], s)
    if a[0] == '-': return _soma(a[1], s) + _soma(a[2], -s)
    if a[0] == 'neg': return _soma(a[1], -s)
    return [(s, a)]
def _fat(a): return _fat(a[1]) + _fat(a[2]) if a[0] == '*' else [a]
def _junta(l):
    l = [(s, a) for s, a in l if not (a[0] == 'n' and abs(a[1]) < 1e-9)]
    if not l: return ('n', 0.)
    l.sort(key=lambda x: -x[0]); r = l[0][1] if l[0][0] > 0 else ('neg', l[0][1])
    for s, a in l[1:]: r = ('+' if s > 0 else '-', r, a)
    return r
def _prod(l):
    r = l[0]
    for x in l[1:]: r = ('*', r, x)
    return r
def dif(a, V):
    """a menos (a com as variaveis de V no valor de descanso), sem repetir o que as duas tem em comum"""
    r = []
    for s, t in _soma(a):
        if not variaveis(t) & set(V): continue
        f = _fat(t); fixo = [x for x in f if not variaveis(x) & set(V)]; mexe = [x for x in f if variaveis(x) & set(V)]
        if len(mexe) == 1 and mexe[0][0] in '+-': d = dif(mexe[0], V)          # W*(1-g*0.8) -> W*(0-g*0.8)
        else: m = _prod(mexe); p = dobra(troca(m, V)); d = m if p[0] == 'n' and abs(p[1]) < 1e-9 else ('-', m, p)
        r.append((s, dobra(_prod(fixo + [d]))))
    return dobra(_junta(r))
SEGURAS = {'q.life_time', 'q.is_sneaking', 'q.is_on_ground', 'q.modified_move_speed', 'q.cooldown_time_remaining', 'c.owning_entity->v.attack_time', 'q.modified_distance_moved'}
def descanso(pre, ini=()):
    """quanto vale cada variavel com ele parado, e quais dependem de algo que o aparelho pode recusar"""
    V, risco = {}, set(); Q = {'q.life_time': 40., 'q.is_on_ground': 1., 'q.delta_time': .05}
    for e in ini: n, a = contas(e); V[n] = vale(a, V, Q)
    for volta in range(3):
        for e in pre:
            n, a = contas(e); V[n] = vale(a, V, Q); q = {x for x in perguntas(a) if not x.lower().startswith('math.')}
            if q - SEGURAS or variaveis(a) & risco: risco.add(n)
    return V, risco
def camadas(ossos, pre, ini=()):
    """ossos de uma animacao -> [onda pura, reacoes, fisica]; escala nao se soma, entao fica inteira na camada de quem ela depende"""
    V, risco = descanso(pre, ini); C = [{}, {}, {}]; R = {k: V[k] for k in risco}
    for o, canais in ossos.items():
        for c, v in canais.items():
            if isinstance(v, dict) or c == 'relative_to': C[0].setdefault(o, {})[c] = v; continue
            l = v if isinstance(v, list) else [v]; A = [ler(zeros(str(x))) if isinstance(x, str) else ('n', float(x)) for x in l]
            usa = set().union(*[variaveis(a) for a in A]); f = usa - set(V)
            if f: raise Torta(f'{o}: variavel sem conta {sorted(f)[:4]}')
            if c == 'scale' or not usa: k = 2 if usa & risco else 1 if usa else 0; C[k].setdefault(o, {})[c] = v; continue
            p = [[], [], []]
            for a in A: s = dobra(troca(a, R)) if variaveis(a) & risco else a; p[0].append(dobra(troca(s, V))); p[1].append(dif(s, V)); p[2].append(dif(a, R))
            for k in range(3):
                if any(x[0] != 'n' or abs(x[1]) > 1e-9 for x in p[k]): C[k].setdefault(o, {})[c] = [round(x[1], 4) if x[0] == 'n' else texto(x) for x in p[k]]
    return C
def balanco(ossos, V={}, passos=24, dt=.17):
    """quantos graus cada osso varre em quatro segundos"""
    r = {}
    for o, c in ossos.items():
        for x in c.get('rotation', []) if isinstance(c.get('rotation'), list) else []:
            if not isinstance(x, str): continue
            a = ler(x); l = []
            for i in range(passos):
                try: l.append(vale(a, V, {'q.life_time': 3 + i * dt, 'q.is_on_ground': 1.}))
                except Falta: l.append(0)
            r[o] = max(r.get(o, 0), max(l) - min(l))
    return r
