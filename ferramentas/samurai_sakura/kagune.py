"""Kagune: seis feitios (Ukaku, Koukaku, Rinkaku, Bikaku, Quimera e a couraca Kakuja) em seis niveis, mais o Dragao.
Cada fio e uma corrente de ossos: respira, floresce e se enrosca quando ele para, corre esticado para tras, chicoteia no golpe e se enrola no corpo quando ele agacha."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from geo import *
from arte import T, rgb, mistura, base, ruido
L = 'q.life_time'
# ---------- pele ----------
CORES = {  # base, meio, brilho, ponta
 'r': ('#1c0409', '#7c0b1b', '#e0182f', '#ff7a5c'), 'u': ('#1f0510', '#a30f22', '#ff2e2e', '#ff8a5c'), 'v': ('#c01a30', '#3a2496', '#3f6bff', '#c4ecff'),
 'k': ('#0f0a1a', '#3a1f63', '#9a45e0', '#ff8df0'), 'b': ('#04151b', '#0b4a58', '#16b3ad', '#a6ffe6')}
def _tom(c, u):
    p = [rgb(k) for k in c]; i = min(2, int(u * 3)); return mistura(p[i], p[i + 1], u * 3 - i)
def _acende(a, m, cor, forca=1.):
    """pinta a luz: quanto mais forte, mais o ladrilho brilha no escuro (alfa baixo)"""
    m = np.clip(m * forca, 0, 1)[..., None]; a[..., :3] = a[..., :3] * (1 - m) + np.array(cor) * m; a[..., 3] = np.minimum(a[..., 3], 255 - m[..., 0] * 175); return a
def pele(c, u0, u1, seed, feitio):
    """um quarto do fio, da raiz (em cima) para a ponta"""
    yy, xx = np.mgrid[0:T, 0:T].astype(float); a = np.zeros((T, T, 4)); a[..., 3] = 255; n = ruido(T, T, 7, seed, 3)
    for y in range(T): a[y, :, :3] = _tom(c, (u0 + (u1 - u0) * y / (T - 1)) * .8)
    brilho = rgb(c[2]); ponta = rgb(c[3]); meio_ = 1 - np.abs(xx / (T - 1) - .5) * 2
    if feitio == 'escama':     # gomos sobrepostos, com luz escapando pelas frestas
        arco = yy + 5 * np.sin(xx / T * math.pi); g = (arco % 8) / 8; a[..., :3] *= (.62 + .55 * g + .16 * n)[..., None]; a = _acende(a, np.exp(-((g - .02) / .09) ** 2) * (.35 + .65 * (u0 + u1) / 2), ponta if u1 > .7 else brilho); veia = np.abs(xx - 15.5 - 3 * np.sin(yy * .42)); a = _acende(a, np.exp(-(veia / 1.1) ** 2) * .8, brilho)
    elif feitio == 'cristal':  # lascas: faces claras e escuras na diagonal, quase vidro
        f = (xx * .9 + yy * .55 + 9 * n) % 11; a[..., :3] *= (.7 + .6 * (f / 11))[..., None]; a = _acende(a, (f < 1.3) * .75, ponta); a = _acende(a, np.full((T, T), .12 + .45 * u1), _tom(c, .4 + u1 * u1 * .5))
    elif feitio == 'placa':    # metal vivo: canaletas compridas e fio de luz na borda
        s = np.abs(((xx + 2 * np.sin(yy * .2)) % 8) - 4) / 4; a[..., :3] *= (.6 + .6 * s + .15 * n)[..., None]; a = _acende(a, np.exp(-((s - 0) / .13) ** 2) * (.25 + .5 * u1), brilho); a = _acende(a, (yy % 16 < 1.2) * .6, ponta)
    else:                      # musculo: fibras torcidas
        f = np.sin((xx + yy * .55) * .85 + n * 5); a[..., :3] *= (.78 + .24 * f + .12 * n)[..., None]; a = _acende(a, np.clip(f - .78, 0, 1) * 4 * (.3 + .6 * u1), ponta); a = _acende(a, np.exp(-((xx - 15.5) / 1.3) ** 2) * .55, brilho)
    return Image.fromarray(a.clip(0, 255).astype('uint8'))
def telas(A):
    for c, f in (('r', 'escama'), ('u', 'cristal'), ('k', 'placa'), ('b', 'fibra')):
        for i in range(4): A.por(f'kag_{c}{i}', pele(CORES['v'], .02, 1, 407, f) if c == 'u' and i == 3 else pele(CORES[c], i / 4, (i + 1) / 4, 300 + i + ord(c), f))     # a lasca do Ukaku nasce vermelha e termina em chama azul
    # a couraca kakuja: osso preto rachado, com brasa por dentro; o osso claro das garras; carne; boca; olho de ghoul
    n = ruido(T, T, 9, 71, 4, True); m = ruido(T, T, 6, 77, 3); a = np.zeros((T, T, 4)); a[..., 3] = 255; a[..., :3] = np.array(rgb('#1a1018')) * (.75 + .7 * m)[..., None]; yy, xx = np.mgrid[0:T, 0:T]; a[..., :3] += (np.exp(-((xx - 9) / 3.) ** 2) * 26)[..., None]; A.por('kag_couraca', Image.fromarray(_acende(a, np.exp(-(np.abs(n - .5) / .035) ** 2), (255, 42, 58)).clip(0, 255).astype('uint8')))
    a = np.array(base('#e9dccb', 9, 79)).astype(float); k = np.linspace(0, 1, T)[:, None, None]; a[..., :3] = a[..., :3] * (1 - k * .5) + np.array(rgb('#6d1220')) * k * .5; a[:, ::7, :3] *= .86; A.por('kag_garra', Image.fromarray(a.clip(0, 255).astype('uint8')))
    A.por('kag_carne', pele(('#3a0710', '#7a0f20', '#b81a30', '#e8475a'), .1, .8, 83, 'fibra'))
    im = Image.new('RGBA', (T, T), (12, 4, 8, 255)); d = ImageDraw.Draw(im); [d.ellipse([16 - r, 16 - r, 16 + r, 16 + r], fill=(*c, al)) for r, c, al in ((13, (90, 6, 16), 255), (10, (255, 26, 44), 90), (6, (255, 120, 80), 80), (3, (20, 0, 6), 255))]; [d.line([(16, 16), (16 + math.cos(q) * 15, 16 + math.sin(q) * 15)], fill=(200, 16, 34, 120)) for q in np.arange(0, 6.28, .785)]; A.por('kag_olho', im)
    im = Image.new('RGBA', (T, T), (34, 4, 10, 255)); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x + 5, 0), (x + 2.5, 11)], fill=(240, 226, 208, 255)) for x in range(0, T, 5)]; [d.polygon([(x - 2, T), (x + 3, T), (x + .5, T - 11)], fill=(226, 208, 190, 255)) for x in range(0, T + 4, 5)]; A.por('kag_boca', im)
    a = np.zeros((T, T, 4)); a[..., :3] = (255, 40, 62); a[..., 3] = 70; a[10:22, :, :3] = (255, 170, 150); A.por('kag_luz', Image.fromarray(a.astype('uint8')))
INTEIROS.update({'kag_olho', 'kag_boca'})

# ---------- o estado do corpo, suavizado quadro a quadro: nada muda de pose num estalo ----------
#  g guarda  c corrida  a no ar  s golpe  q ha quanto tempo esta parado  p floresce  h helice  e abraco
VAR = ('g', 'c', 'a', 'q', 'd', 'w')
INI = [f'v.kg_{k}=0;' for k in VAR] + [f'v.kg_{k}{j}=0;' for j in range(3) for k in 'uryp']
# ---------- o fio que ele veste vai ate o alvo ----------
# o servidor diz tres alvos por vez (para que lado, que altura, a que distancia, em blocos; 0 = nenhum). Aqui o fio das costas sai da pose
# de descanso, da a volta por fora do corpo e estica ate la; quando o alvo some, ele volta sozinho para o lugar
def _alvo(j):
    P = lambda k: f"q.property('njsakura:kg_{k}{j}')"; on = f"({P('d')}>0.1)"
    return [f"v.kg_u{j}=v.kg_u{j}+(({on}?1:0)-v.kg_u{j})*math.min(1,v.kg_d*({on}?16:7));", f"v.kg_r{j}={on}?{P('d')}:v.kg_r{j};", f"v.kg_y{j}={on}?{P('y')}:v.kg_y{j};", f"v.kg_p{j}={on}?{P('p')}:v.kg_p{j};"]
ALVOS = [x for j in range(3) for x in _alvo(j)]
PROPS = {f'njsakura:kg_{k}{j}': (-180., 180.) if k == 'y' else (-90., 90.) if k == 'p' else (0., 64.) for j in range(3) for k in 'ypd'}
def _mira(i, lado, segs, comp):
    """contas de um fio no bote. Os tres primeiros gomos saem pelo lado do corpo e fazem a volta curta; os outros esticam retos ate o alvo.
    Devolve: quanto ele ja foi (U), a direcao do alvo (Y), o giro de cada gomo e quanto os retos esticam (K)"""
    j = i % 3; U = f'v.kg_u{j}'; m = lado * 90 - 180; n = segs - 3; a, b, x, z, k = (f'v.kg_{c}{i}' for c in 'abxzk'); c = r3(comp); E = 30; V = (16, -12, 26, -20)[i % 4]; d = math.radians(math.hypot(E, V) / (n - 1)) / 2; corda = math.sin(n * d) / math.sin(d)
    conta = [f"{a}=math.mod(v.kg_y{j}-q.body_y_rotation+180-({m})+1080,360)+({m});", f"{b}=math.clamp({lado}*{a}-85,12,190);",
             f"{x}={c}*(math.sin({b})+math.sin({b}*0.68)+math.sin({b}*0.32));", f"{z}=math.max(4,v.kg_r{j}*17.07-{r3(comp * 1.3)})-{c}*(math.cos({b})+math.cos({b}*0.68)+math.cos({b}*0.32));",      # 17.07: o corpo do jogador e desenhado a 15/16
             f"{k}=math.clamp(math.sqrt({x}*{x}+{z}*{z})/{r3(comp * corda)},0.2,40);"]
    giros = [(0, f"-{lado}*{b}"), (0, f"{lado}*{b}*0.32"), (0, f"{lado}*{b}*0.36"), (V / 2, f"{lado}*(0.0+math.atan2({x},{z})+{b}*0.32-{E // 2}.0)")] + [(-V / (n - 1), f"{r3(lado * E / (n - 1))}")] * (n - 1)
    return U, a, giros, k, conta
def _vai(k, alvo, vel): return f"v.kg_{k}=v.kg_{k}+({alvo}-v.kg_{k})*math.min(1,v.kg_d*{vel});"
PRE = ["v.kg_d=math.clamp(q.life_time-v.kg_w,0,0.12);", "v.kg_w=q.life_time;", _vai('g', "(q.is_sneaking?1:0)", 9), _vai('c', "math.clamp(q.modified_move_speed*1.15,0,1)*(1-v.kg_g)", 6), _vai('a', "(q.is_on_ground?0:1)", 6),
       "v.kg_s=math.max(math.sin(math.clamp(c.owning_entity->v.attack_time,0,1)*180),math.sin(math.clamp(q.cooldown_time_remaining('slot.weapon.mainhand')*1.4,0,1)*180));",
       "v.kg_q=(v.kg_c>0.15||v.kg_g>0.3||v.kg_a>0.4)?0:v.kg_q+v.kg_d;", "v.kg_l=(1-v.kg_g)*(1-v.kg_c)*(1-v.kg_s);", "v.kg_m=math.mod(v.kg_q,19);",
       "v.kg_p=v.kg_l*math.clamp(math.sin(math.clamp(v.kg_m-0.8,0,5.2)*34.6)*1.5,0,1);", "v.kg_h=(0.5-math.cos(math.clamp(v.kg_m-7.4,0,3.4)*105.9)*0.5)*v.kg_l;", "v.kg_e=v.kg_l*math.clamp(math.sin(math.clamp(v.kg_m-12,0,5.4)*33.3)*1.5,0,1);"] + ALVOS
G, C, A_, S_, P_, H, E = ['v.kg_' + k for k in 'gcasphe']
def _perfil(tab, u): i = min(len(tab) - 1.001, max(0, u * (len(tab) - 1))); k = int(i); return tab[k] + (tab[k + 1] - tab[k]) * (i - k)
FEITIO = {  # grossura ao longo do fio, achatamento, lados do tubo, forca e pressa da onda
 'r': dict(perfil=(.95, .8, .92, 1.1, 1.16, 1.08, .92, .7, .42), ex=1., ey=1., lados=8, amp=10., vel=118), 'b': dict(perfil=(1., 1.12, 1.16, 1.1, 1., .92, .8, .66, .5), ex=1., ey=.86, lados=8, amp=11., vel=104),
 'k': dict(perfil=(.6, .82, 1., 1.16, 1.26, 1.3, 1.24, 1.1, .9), ex=1.35, ey=.52, lados=6, amp=6.5, vel=84)}
def _anda(an, o, r): an[o] = {"rotation": r}
def fio(g, an, nome, base, giro, segs, comp, larg, cor, i, lado, tot, ponta='lanca', pai='body', esc=1., raio=11.5, alto=0., sobe=0.):
    """tot: (quanto ele curva para cima, quanto curva para o lado) no comprimento todo, em descanso"""
    F = FEITIO[cor]; x, y, z = base; ab = giro[1]; ant = g.osso(nome, pai, base, giro); vel, amp = F['vel'], F['amp']; volta = min(58, math.degrees(2 * math.asin(min(.95, comp / (2 * raio)))))
    g.fios.append((nome, segs)); fo = r3(i * 47 % 360); eu = len(g.fios) - 1; U, Ya, giros, Yk, conta = _mira(eu, lado, segs, comp); solto = hasattr(g, 'conta'); mix = lambda a, b: f"({a})*(1-{U})+({b})*{U}" if solto else a      # so o fio vestido vai ate o alvo; o do Dragao fica como e
    if solto: g.conta += conta
    P_j = f'v.kg_p{eu % 3}'
    # na guarda a raiz deita de lado e o resto da a volta no corpo; na corrida o fio alisa para tras
    an[nome] = {"rotation": [mix(f"math.sin({L}*{r3(vel * .41)}+{fo})*{r3(amp * .7)}*(1-{G})-{C}*{r3(giro[0] * .55 + tot[0] * .16)}+{A_}*(1-{C})*14+{P_}*10-{G}*{r3(giro[0] - alto)}", f"{P_j}{r3(-giro[0]):+}"), mix(f"math.sin({L}*{r3(vel * .29)}+{r3(fo * 1.7)})*{r3(amp * .9)}*(1-{G})-{C}*{r3(ab * .55)}-{S_}*{r3(ab * .5)}+{G}*{r3(lado * 74 - ab)}", f"{Ya}{r3(-ab):+}"), 0], "position": [0, f"{G}*{r3(sobe)}", 0]}
    pesos = [math.sin((k + .8) / segs * math.pi * .8) for k in range(segs)]; soma_ = sum(pesos)
    for k in range(segs):
        u, v = k / segs, (k + 1) / segs; cx, cy = tot[0] * pesos[k] / soma_, tot[1] * pesos[k] / soma_
        if u > .7: cx -= tot[0] * .16        # a pontinha volta: fica um S, nao um gancho
        j_ = g.osso(f'{nome}_{k}', ant, (x, y, z), (cx, cy, 0)); o = g.osso(f'{nome}_{k}p', j_, (x, y, z)); 
        if solto and k > 2: an[o] = {"scale": [1, 1, f"1+({Yk}-1)*{U}"]}
        r0, r1 = larg * .5 * _perfil(F['perfil'], u), larg * .5 * _perfil(F['perfil'], v); t = f'kag_{cor}{min(3, int(u * 4))}'; q = (u * 4) % 1
        g.cano(o, (x, y, z - r0 * .28), (x, y, z + comp + r1 * .1), r0, r1, t, F['lados'], ex=F['ex'], ey=F['ey'], v0=q, v1=min(1, q + 4 / segs))
        if cor == 'r' and k: _espinho(g, o, (x, y + r0 * .82, z + comp * .3), (0, r0 * .7 + .5, comp * .62), r0 * .34, 'kag_r3' if u > .45 else 'kag_r2')
        if cor == 'k':     # telhas sobrepostas, uma saindo de baixo da outra
            g.cano(o, (x, y + r0 * .2, z - comp * .1), (x, y + r0 * .62, z + comp * .95), r0 * 1.02, r0 * .7, 'kag_k1' if k % 2 else 'kag_couraca', 6, ex=1.3, ey=.42); [_espinho(g, o, (x + s * r0 * 1.2, y, z + comp * .2), (s * r0 * .8, 0, comp * .7), r0 * .28, 'kag_k3') for s in (-1, 1)]
        if cor == 'b' and k % 2: [_espinho(g, o, (x + s * r0 * .6, y + r0 * .5, z + comp * .2), (s * r0 * .55, r0 * .8, comp * .8), r0 * .28, 'kag_b3' if u > .5 else 'kag_b2') for s in (-1, 1)]
        w = r3(amp * (.55 + 1.05 * u)); f1, f2 = r3((-k * 40 + fo) % 360), r3((-k * 34 + fo * 2.3) % 360); fecha = f"(1-{G}*0.86-{P_}*0.35)"
        rx = f"(math.sin({L}*{vel}+{f1})*{w}+math.sin({L}*{r3(vel * .37)}+{f2})*{r3(w * .8)})*{fecha}-{C}*({r3(cx * .72)}-math.sin({L}*430+{r3((fo - k * 50) % 360)})*{r3(2.4 + 4 * u)})+{S_}*{r3(-10 if u < .3 else 15 + 12 * u)}+{P_}*{r3(6 if u < .45 else -13)}+{E}*{r3(9 if u < .8 else -12)}-{G}*{r3(cx)}"
        ry = f"(math.sin({L}*{r3(vel * .71)}+{f2})*{r3(w * 1.15)}+math.sin({L}*{r3(vel * .31)}+{f1})*{r3(w * .7)})*{fecha}-{C}*{r3(cy * .6)}+{E}*{r3(lado * (5 if u < .5 else 13))}+{G}*{r3(lado * volta - cy)}"
        # no bote, a corrente vira um arco que sai pelo lado do corpo e fecha no alvo; uma onda corre por ele
        bx, by = giros[k]
        _anda(an, j_, [mix(rx, f"math.sin({L}*520-{k * 55})*{r3(2 if 3 < k < segs - 1 else 0)}{r3(bx - cx):+}"), mix(ry, f"{by}{r3(-cy):+}"), f"{H}*{r3(lado * 360 / segs)}*(1-{U})" if solto else f"{H}*{r3(lado * 360 / segs)}"])
        if k > 3 and solto: an[j_]["position"] = [0, 0, f"{r3(comp)}*({Yk}-1)*{U}"]
        z += comp; ant = j_
    o = g.osso(f'{nome}_ponta', ant, (x, y, z))
    if solto: an[o] = {"position": [0, 0, f"{r3(comp)}*({Yk}-1)*{U}"], "rotation": [0, 0, f"{U}*{L}*900" if cor == 'r' else f"{U}*{lado * 90}"]}
    _ponta(g, o, (x, y, z), r1, cor, ponta, comp * esc); return o
def _espinho(g, o, a, d, r, t): b = tuple(a[i] + d[i] for i in range(3)); g.cano(o, a, b, r, .04, t, 4, v0=.1, v1=.95, gira=0)
def _ponta(g, o, c, r, cor, tipo, k):
    x, y, z = c; t3, t2 = f'kag_{cor}3', f'kag_{cor}2'
    if tipo == 'lanca':       # ponta de lanca com duas rebarbas
        g.cano(o, (x, y, z - r * .2), (x, y, z + k * .55), r * 1.02, r * 1.35, t3, 6, ey=.62); g.cano(o, (x, y, z + k * .55), (x, y, z + k * 1.9), r * 1.35, .05, t3, 6, ey=.62); [_espinho(g, o, (x + s * r * 1.05, y, z + k * .55), (s * r * 1.1, 0, -k * .75), r * .36, t2) for s in (-1, 1)]
    elif tipo == 'foice':     # lamina curva dos dois lados, para a cauda
        ant = (x, y, z - r * .2); R = r * 1.1
        for a, b, q in ((.5, .35, 1.5), (1.05, .95, 1.35), (1.6, 1.7, .85), (2.1, 2.6, .05)): p = (x, y + k * b * .62, z + k * a); g.cano(o, ant, p, R, r * q, t3, 4, ex=.34, ey=1.25, gira=0); ant, R = p, r * q
        _espinho(g, o, (x, y - r * .3, z + k * .35), (0, -k * .7, k * .9), r * .55, t2)
    elif tipo == 'lamina':    # a folha larga do Koukaku
        g.cano(o, (x, y, z - r * .2), (x, y, z + k * .7), r * 1.15, r * 1.75, 'kag_k2', 4, ex=1.5, ey=.26, gira=0); g.cano(o, (x, y, z + k * .7), (x, y, z + k * 3.1), r * 1.75, .06, t3, 4, ex=1.5, ey=.26, gira=0); g.cano(o, (x, y, z), (x, y, z + k * 2.3), r * .6, .2, 'kag_couraca', 6, ey=.9); [_espinho(g, o, (x + s * r * 1.9, y, z + k * .8), (s * r * 1.3, 0, -k * .5), r * .5, t2) for s in (-1, 1)]
    elif tipo == 'broca':     # aneis que afinam, como furadeira
        ant, R = (x, y, z - r * .2), r * 1.5
        for j in range(5): p = (x, y, z + k * .62 * (j + 1)); g.cano(o, ant, p, R, R * .56, t3 if j % 2 else 'kag_k2', 6, v0=0, v1=1, gira=j * .5); ant, R = p, R * .8 if j < 4 else .05
        g.cano(o, ant, (x, y, z + k * 4), r * .34, .05, t3, 6)
    elif tipo == 'escudo':    # petalas de placa abertas em leque
        for j in range(5): q = (j - 2) * 27; d = (math.sin(math.radians(q)) * k * 2.1, 0, math.cos(math.radians(q)) * k * 2.1); a = (x, y + (.35 if j % 2 else 0), z - r * .3); m = tuple(a[i] + d[i] * .62 for i in range(3)); g.cano(o, a, m, r * .7, r * 1.25, 'kag_k2' if j % 2 else 'kag_couraca', 4, ex=1.25, ey=.3, gira=0); g.cano(o, m, tuple(a[i] + d[i] * 1.12 for i in range(3)), r * 1.25, .08, t3, 4, ex=1.25, ey=.3, gira=0)
def asa(g, an, nome, base, giro, lado, tam, n, i=0, cor='u', pai='body'):
    """asa de lascas do Ukaku: um braco curto e tres fileiras de cristais que tremulam como fogo"""
    x, y, z = base; o = g.osso(nome, pai, base, giro); fo = i * 63 % 360; ab = giro[1]; g.fios.append((nome, 3)); bate = f"math.sin({L}*{r3(74 + i * 5)}+{fo})"; voo = f"{A_}*math.sin({L}*560+{fo})"
    an[nome] = {"rotation": [f"{bate}*5+{voo}*13-{C}*22+{P_}*20+{E}*6-{G}*{r3(giro[0] * .75)}", f"{lado}*({bate}*-6-{C}*16-{P_}*16+{E}*34+{S_}*-26+{H}*math.sin({L}*300)*8)+{G}*{r3(lado * (112 + i % 2 * 6) - ab)}", f"{lado}*({bate}*4+{voo}*16-{P_}*10)"]}
    ant = o; c = tam * .24
    for k in range(3):
        b = g.osso(f'{nome}_{k}', ant, (x, y, z), (8, lado * -7, 0)); r0, r1 = tam * (.062, .058, .046)[k], tam * (.058, .046, .02)[k]; g.cano(b, (x, y, z - .3), (x, y, z + c * 1.05), r0, r1, f'kag_{cor}{k}', 6, v0=0, v1=1)
        _anda(an, b, [f"math.sin({L}*{r3(74 + i * 5)}+{r3((fo - 50 - k * 45) % 360)})*{r3(4 + k * 2.4)}+{voo}*6-{C}*5+{P_}*7-{G}*7", f"{lado}*(math.sin({L}*61+{r3((fo - k * 50) % 360)})*4+{E}*15+{G}*{r3(50 - k * 6)}-{C}*3)", 0])
        for j in range(n):       # leque de lascas: as de cima apontam para o alto, as de baixo escorrem
            u = (k * n + j) / (3 * n - 1); q = (j - (n - 1) / 2) / max(1, (n - 1) / 2); zz = z + c * (j + .35) / n; comp = tam * (.62 + .42 * math.sin((u * .8 + .16) * math.pi)) * (1 if j % 2 == 0 else .74); p = (x, y, zz); s = g.osso(f'{nome}_{k}l{j}', b, p, (36 * q + 14 - k * 8, lado * (10 + 16 * (j % 2) - 12 * k), 0)); r = tam * .052 * (1 + .3 * math.sin(u * 3.1)); m = comp * .36
            g.cano(s, p, (x, y, zz + m), r * .55, r, f'kag_{cor}{min(3, 1 + k)}', 4, ex=.5, ey=1.15, gira=0, v0=0, v1=.6); g.cano(s, (x, y, zz + m), (x, y + tam * .03, zz + comp), r, .04, f'kag_{cor}3' if j % 2 == 0 or k == 2 else f'kag_{cor}2', 4, ex=.5, ey=1.15, gira=0, v0=.1, v1=1)
            f = r3((j * 57 + k * 91 + fo) % 360); _anda(an, s, [f"math.sin({L}*{r3(130 + j * 11)}+{f})*{r3(3.5 + 2 * k)}+{C}*math.sin({L}*520+{f})*5-{P_}*{r3(q * -13)}-{G}*{r3(q * 20)}", f"math.sin({L}*{r3(97 + j * 7)}+{f})*3.5+{P_}*{r3(lado * -9)}", 0])
        z += c; ant = b
def couraca(g, an, n):
    """a couraca kakuja cobre ombros, costelas, coluna, antebracos e canelas. O rosto dele fica livre"""
    t = 'kag_couraca'; cheia = n >= 6
    for s, b in ((-1, 'rightArm'), (1, 'leftArm')):
        x = s * 6.2; o = g.osso('ombreira' + b[0], b, (s * 5, 23, 0)); _anda(an, o, [f"math.sin({L}*70)*2", 0, f"{s}*(math.sin({L}*70+40)*-3-{P_}*9)"])
        for k in range(3): g.cano(o, (x - s * 1.2, 25 - k * 1.7, 0), (x + s * (3.1 - k * .35), 23.6 - k * 2.1, 0), 3.2 - k * .1, 2.1, t if k % 2 == 0 else 'kag_r1', 6, ex=1.05, ey=.62)
        for k in range(4 if cheia else 3): _espinho(g, o, (x + s * .6, 25.2 - k * 1.4, -1.8 + k * 1.3), (s * (3.2 + k * .8), 5.4 - k * 1.5, .6 + k * .8), .85, 'kag_garra')
        g.cano(b, (x, 18.6, 0), (x, 12.6, 0), 3.05, 2.75, t, 8, ex=1., ey=1.); [_espinho(g, b, (x + s * 2.2, 17.6 - k * 1.9, .8), (s * 2.4, 1.8, 1.6), .6, 'kag_r3') for k in range(3)]
        if cheia: [_espinho(g, b, (x + s * (k - 1.5) * 1.1, 12.6, -1.2 + abs(k - 1.5) * .4), (s * (k - 1.5) * .5, -5.6, -1.2), .62, 'kag_garra') for k in range(4)]
    for k in range(3):      # costelas que abracam o peito, e a brasa no meio
        for s in (-1, 1): g.cano('body', (s * 4.5, 22.6 - k * 2.6, 2.1), (s * 4.6, 21.8 - k * 2.6, -1.8), .95, .85, t, 6); g.cano('body', (s * 4.6, 21.8 - k * 2.6, -1.8), (s * 1.1, 20.9 - k * 2.6, -2.95), .85, .3, 'kag_garra', 6)
    o = g.osso('brasa', 'body', (0, 20.4, -2.7)); g.centro(o, (0, 20.4, -2.75), (2.3, 2.3, .7), 'kag_olho', rot=(0, 0, 45)); an[o] = {"scale": f"1+math.sin({L}*150)*0.1+{S_}*0.25"}
    for k in range(6): e = g.osso(f'dorso{k}', 'body', (0, 23.4 - k * 2, 2.4)); g.cano(e, (0, 23.8 - k * 2, 2.2), (0, 22.4 - k * 2, 2.9), 1.7, 1.2, t, 6, ey=.7); _espinho(g, e, (0, 23.2 - k * 2, 2.8), (0, 3.2 - k * .5, 4.4 - k * .3), .8, 'kag_r3' if k % 2 else 'kag_garra'); _anda(an, e, [f"math.sin({L}*96-{k * 42})*6-{P_}*14+{S_}*16", 0, 0])
    if cheia:
        for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')): x = s * 1.95; g.cano(b, (x, 9.6, 0), (x, 1.8, 0), 2.75, 2.6, t, 8); g.cano(b, (x, 11, -1.6), (x, 7.4, -2.5), 1.5, .5, 'kag_garra', 6, ey=.6); [_espinho(g, b, (x + (k - 1) * 1.2, .9, -2.4), (0, -.4, -2.6), .6, 'kag_garra') for k in range(3)]; _espinho(g, b, (x, 6, 2), (0, 2, 3.2), .8, 'kag_r3')
# ---------- quem tem o que em cada nivel ----------
ESC = (0, .74, .92, 1.1, 1.3, 1.5, 1.78)
def _leque(n, A, sai):
    if n == 1: return [(sai, 0)]
    r = []
    for i in range(n): o = math.radians(-A + 2 * A * i / (n - 1)); q = math.radians(sai - (i % 2) * 11); x, y, z = math.sin(q) * math.sin(o), math.sin(q) * math.cos(o), math.cos(q); r.append((math.degrees(math.asin(y)), math.degrees(math.atan2(x, z))))
    return r
def _altura(i, n, y): return (14 if n == 1 else 5 + 17 * ((i * 2) % n + (i * 2 >= n) * (1 - n % 2)) / (n - 1)) - y   # espalha os aneis do casulo do joelho ao pescoco
def _rin(g, an, n, e, pre='rin', y=13.4):
    for i, (sobe, a) in enumerate(_leque(n, min(112, 50 + n * 9), 66)):
        lado = 1 if a > 0 or (a == 0 and i % 2 == 0) else -1; alto = sobe > 18; fio(g, an, f'{pre}{i}', (lado * 1.5, y, 2.1), (sobe, a, 0), 9, 4.7 * e, 3.3 * e ** 1.15, 'r', i, lado, (92 if alto else -16, lado * (20 if alto else 84)), 'lanca', alto=(9, -9)[i % 2], sobe=_altura(i, n, y))
def _bik(g, an, n, e, pre='bik'):
    for i, (sobe, a) in enumerate(_leque(n, min(96, 26 + n * 13), 58) if n > 1 else [(-6, 0)] * n): lado = 1 if a >= 0 else -1; fio(g, an, f'{pre}{i}', (0, 12.6, 2.2), (sobe * .8 - 8, a, 0), 10, 4.6 * e, 4.5 * e, 'b', i, lado, (58, lado * (26 if n > 1 else 14)), 'foice', alto=(9, -9)[i % 2], sobe=_altura(i, n, 12.6))
def _kou(g, an, n, e, pre='kou'):
    q = [((34, 62, 0), 'lamina'), ((34, -62, 0), 'escudo'), ((66, 40, 0), 'broca'), ((66, -40, 0), 'broca'), ((4, 74, 0), 'lamina'), ((4, -74, 0), 'lamina')]
    for i, (gi, p) in enumerate(q[:n]): lado = 1 if gi[1] > 0 else -1; fio(g, an, f'{pre}{i}', (lado * 2.8, 18.6, 2.2), gi, 6, 5.2 * e, 5.6 * e, 'k', i, lado, (8 if gi[0] > 50 else -26 if gi[0] > 20 else -4, lado * (92 if gi[0] < 50 else 66)), p, esc=1.15 if p != 'escudo' else .95, raio=12.5, alto=(7, -7)[i % 2], sobe=_altura(i, n, 18.6))
def _uka(g, an, n, e, pre='uka'):
    q = [((38, 54, 0), 1.), ((38, -54, 0), 1.), ((2, 62, 0), .78), ((2, -62, 0), .78), ((66, 34, 0), .84), ((66, -34, 0), .84)]
    for i, (gi, k) in enumerate(q[:n]): lado = 1 if gi[1] > 0 else -1; asa(g, an, f'{pre}{i}', (lado * 2.4, 20.8 - (gi[0] < 20) * 2.6, 2.2), gi, lado, 27 * e * k, (3, 4, 5)[(e > .9) + (e > 1.4)], i)
TIPOS = {  # nome, e a receita de cada nivel
 'ukaku': lambda g, an, n, e: _uka(g, an, (0, 1, 2, 2, 4, 4, 6)[n], e), 'koukaku': lambda g, an, n, e: _kou(g, an, (0, 1, 2, 3, 4, 5, 6)[n], e),
 'rinkaku': lambda g, an, n, e: _rin(g, an, (0, 2, 3, 4, 6, 7, 8)[n], e), 'bikaku': lambda g, an, n, e: _bik(g, an, (0, 1, 1, 2, 3, 4, 6)[n], e * 1.08),
 'quimera': lambda g, an, n, e: (_uka(g, an, (0, 1, 2, 2, 2, 4, 4)[n], e * .84), _rin(g, an, (0, 1, 2, 3, 4, 4, 5)[n], e * .9), _kou(g, an, (0, 0, 0, 0, 1, 2, 2)[n], e * .74), _bik(g, an, (0, 0, 0, 0, 1, 1, 1)[n], e * .9))}
NIVEIS = 6
def vestida(pos, tipo, n):
    g = Geo(f'kagune_{tipo}_{n}', pos, 16, 13, 2.2); g.fios = []; g.conta = []; an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in (('body', 'rightArm', 'leftArm', 'rightLeg', 'leftLeg') if n >= 5 else ('body',))]; g.idx = {b['name']: b for b in g.o}
    TIPOS[tipo](g, an, n, ESC[n])
    if n >= 5: couraca(g, an, n)
    return g, an
def nascer(g, n):
    """os fios rasgam as costas um por um, enrolados como broto, e se abrem com folga. Quanto maior o nivel, mais longa a cena"""
    B = {}; passo = (.05, .07, .09, .09, .1, .1, .1)[n]; fim = 0
    for i, (nome, segs) in enumerate(g.fios):
        t = i * passo; z = [.01] * 3; B[nome] = {"scale": {"0.0": z, f"{t + .02:.2f}": z, f"{t + .2:.2f}": [1.3, 1.3, .8], f"{t + .42:.2f}": [.9, .9, 1.16], f"{t + .62:.2f}": [1.04, 1.04, .98], f"{t + .8:.2f}": [1, 1, 1]}}
        for k in range(segs): u = t + .1 + k * .05; a = (34 if i % 2 else -34) * (.5 + k / segs); B[f'{nome}_{k}'] = {"rotation": {"0.0": [a, a * .8, 0], f"{u:.2f}": [a, a * .8, 0], f"{u + .22:.2f}": [r3(a * -.35), r3(a * -.25), 0], f"{u + .42:.2f}": [r3(a * .14), 0, 0], f"{u + .6:.2f}": [0, 0, 0]}}; fim = max(fim, u + .6)
    if n >= 5:
        for i, o in enumerate(('ombreirar', 'ombreiral', 'brasa', *(f'dorso{k}' for k in range(6)))): t = .35 + i * .07; B[o] = {"scale": {"0.0": [.01] * 3, f"{t:.2f}": [.01] * 3, f"{t + .14:.2f}": [1.35] * 3, f"{t + .3:.2f}": [1, 1, 1]}}
    return {"loop": "hold_on_last_frame", "animation_length": round(max(fim, 1.4) + .05, 2), "bones": B}
def tudo(pos): return {(t, n): vestida(pos, t, n) for t in TIPOS for n in range(1, NIVEIS + 1)}
