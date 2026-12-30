"""Os deuses de v1.2: cada um com a propria cor e o corpo inteiro em movimento. O golpe tem preparo, batida e volta, com tres variacoes."""
import re, math
import criaturas as C, cauda2
from geo import *
# v.nj_k anda de 0 a 1 durante o golpe (o cristal na mao entra em recarga quando ele bate ou solta poder); v.nj_s: -0.4 no preparo, 1 na batida
DUR = 0.9
PRE = cauda2.PRE[:1] + ["v.nj_cd=q.cooldown_time_remaining('slot.weapon.mainhand');", "v.nj_n=(v.nj_cd>0&&v.nj_ca<=0)?math.mod(v.nj_n+1,3):v.nj_n;", "v.nj_ca=v.nj_cd;",
       f"v.nj_k=v.nj_cd>0?math.clamp(1-v.nj_cd/{DUR},0,1):math.clamp(v.nj_at,0,1);", "v.nj_s=v.nj_k<0.32?math.sin(v.nj_k*281)*-0.4:(v.nj_k<0.5?(v.nj_k-0.32)*7.78-0.4:math.cos((v.nj_k-0.5)*180));", "v.nj_s=v.nj_k<=0?0:v.nj_s;"] + cauda2.PRE[2:]
INI = ["v.nj_n=0;", "v.nj_ca=0;", "v.nj_t0=q.life_time;"]
PRE.append("v.nj_b=math.clamp((q.life_time-v.nj_t0)*1.4,0,1);")
def cresce(esc): return f"{esc}*(0.7+0.3*(1-math.pow(1-v.nj_b,3))+math.sin(v.nj_b*180)*0.08)"
S, K, V0, V1, V2 = 'v.nj_s', 'v.nj_k', '(v.nj_n==0?1:0)', '(v.nj_n==1?1:0)', '(v.nj_n==2?1:0)'
L = 'q.life_time'
def onda(v, f, a): return f"math.sin({L}*{v}+{f})*{a}"
def mais(an, osso, r=(0, 0, 0), p=(0, 0, 0)):
    o = an.setdefault(osso, {})
    for canal, v in (('rotation', r), ('position', p)):
        if any(x != 0 for x in v): at = list(o.get(canal, [0, 0, 0])); o[canal] = [at[i] if v[i] == 0 else v[i] if at[i] == 0 else f"({at[i]})+({v[i]})" for i in range(3)]
FORTE = re.compile(r"(math\.(?:sin|cos)\((?:[^()]|\([^()]*\))*q\.life_time(?:[^()]|\([^()]*\))*\)\*)(\d+(?:\.\d+)?)")
def forte(an, k, fora=('solta', 'z', 'n')):
    """aumenta so o balanco que vem do tempo; passo, golpe e olhar ficam como sao"""
    def f(e): return FORTE.sub(lambda m: m[1] + str(r3(float(m[2]) * k)), e) if isinstance(e, str) else e
    for o, c in an.items():
        if re.match(rf"({'|'.join(fora)})\d", o): continue
        for q in ('rotation', 'position'):
            if isinstance(c.get(q), list): c[q] = [f(e) for e in c[q]]
    return an
def troca_soco(an):
    def f(o): return o.replace(C.SOCO, S) if isinstance(o, str) else [f(v) for v in o] if isinstance(o, list) else {k: f(v) for k, v in o.items()} if isinstance(o, dict) else o
    return {k: f(v) for k, v in an.items()}
def guerreiro_vivo(an, bracos):
    """respira fundo, troca o peso, gesticula com cada braco e golpeia de tres jeitos"""
    mais(an, 'quadril', (0, onda(38, 0, 5), onda(38, 0, 2)), (0, onda(76, 20, 1.1), 0)); mais(an, 'tronco', (f"{onda(76, 0, 3)}+{S}*24", f"{onda(38, 60, 6)}+{S}*({V0}*-34+{V1}*58)", onda(38, 90, 3)))
    for b in range(bracos):
        for s, n in ((-1, 'd'), (1, 'e')):
            f = b * 70 + (0 if s < 0 else 110); fr = f"math.clamp({K}*1.5-{r3(b * .16 + (0 if s < 0 else .1))},0,1)"; g = f"math.sin({fr}*180)"
            mais(an, f'braco_{n}{b}', (f"{onda(44, f, 13)}-{S}*{(96, 60, 46)[min(b, 2)]}*({V2}+{V0 if s < 0 else V1})-{g}*{34 if b else 0}", f"{s}*{onda(33, f + 40, 12)}+{S}*{s * -40}*{V1}", f"{s}*({onda(40, f + 80, 9)}+4)"))
            mais(an, f'ante_{n}{b}', (f"{onda(52, f - 60, 16)}+{S}*40", 0, onda(47, f, 7)))
    mais(an, 'cabeca', (f"{onda(76, -40, 2.4)}-{S}*10", onda(29, 10, 5), onda(38, 30, 3)))
def kannon():
    def f(g, an):
        C._kannon(g, an); guerreiro_vivo(an, 3)
        for r_, n in ((0, 14), (1, 18), (2, 22)):   # os mil bracos: a onda corre pelo leque; no golpe eles socam um atras do outro
            for i in range(n): d = (i * 5 % 9) * .07 + r_ * .05; an[f'mil{r_}_{i}'] = {"rotation": [f"{onda(96, -i * 26 + r_ * 60, 9)}-math.sin(math.clamp({K}*2.1-{r3(d)},0,1)*180)*{96 - r_ * 10}", 0, onda(60, i * 34, 3)], "position": [0, f"math.sin(math.clamp({K}*2.1-{r3(d)},0,1)*180)*7", 0]}
        mais(an, 'corpo', (0, 0, 0), (0, onda(44, 0, 3), 0))
    return f, {'porcelana': 'marmore', 'petalas': 'folha_ouro', 'petalas_claras': 'marmore', 'petala': 'petala_ouro', 'flor': 'flor_ouro', 'olho': 'olho_azul', 'luz_rosa': 'luz_ouro', 'pelo': 'cabelo_noite', 'pelo_escuro': 'cabelo_noite', 'mascara': 'mascara_ouro', 'aro': 'aro_ouro', 'pano_rosa': 'pano_ouro', 'pano_branco_petala': 'pano_branco', 'pano_petala': 'pano_ouro', 'obi': 'obi_ouro', 'penugem': 'petala_ouro', 'lamina_sakura': 'fio_guardia'}
def ashura():
    def f(g, an):
        C._ashura(g, an); guerreiro_vivo(an, 3)
        for i in range(8): mais(an, f'raio{i}', (0, 0, onda(210, i * 45, 7)))
        for i in range(10):   # chamas que sobem das costas e dos ombros
            x = -13 + i * 2.9; o = g.osso(f'fogo{i}', 'tronco', (x, 38 - abs(i - 4.5), 4.6)); h = 17 - abs(i - 4.5) * 1.6; g.cubo(o, (x - 3, 37 - abs(i - 4.5), 4.6 + (i % 2) * .5), (6, h, 0), 'fogo_a', rot=(0, 0, 180), piv=(x, 37 - abs(i - 4.5) + h / 2, 4.6)); an[o] = {"rotation": [f"-18+{onda(330, i * 57, 9)}", 0, onda(260, i * 83, 12)], "scale": [1, f"1+{onda(410, i * 61, .3)}", 1]}
    return f, {'porcelana': 'pele_rubra', 'petalas': 'fogo_b', 'petalas_claras': 'luz_fogo', 'petalas_escuras': 'brasa', 'petala': 'petala_fogo', 'flor': 'flor_fogo', 'olho': 'luz_ouro', 'luz_rosa': 'luz_fogo', 'pelo': 'fogo_b', 'pelo_escuro': 'brasa', 'mascara': 'mascara_furia', 'aro': 'aro_fogo', 'laca': 'laca_ouro', 'laca_rosa': 'laca_vermelha', 'pano': 'pano', 'pano_petala': 'brasa', 'pano_vinho_petala': 'brasa', 'pano_vinho': 'pano', 'casca': 'carvao', 'penugem': 'fogo_a', 'lamina_sakura': 'lamina_fogo', 'lamina_carmesim': 'lamina_fogo', 'lamina_noite': 'lamina_fogo', 'pano_rosa': 'pano_vinho', 'casca_clara': 'brasa', 'chama': 'fogo_b'}
def ryujin():
    def f(g, an):
        C._ryujin(g, an)
        for i in range(26): u = i / 25; an[f's{i}']['position'] = [onda(76, -i * 34, r3(2.6 + 2 * u)), onda(62, -i * 34, 1.8), onda(76, -i * 34 + 90, r3(2 + 1.6 * u))]; mais(an, f's{i}', (0, 0, onda(76, -i * 34, 4)))
        mais(an, 'peito', (f"{onda(58, 0, 7)}+{S}*46", f"{onda(41, 0, 14)}+{S}*{V1}*50-{S}*{V2}*50", onda(58, 60, 6)), (0, 0, f"-{S}*20")); mais(an, 'boca', (f"math.max(0,{S})*40+math.clamp(math.sin({L}*24)*4-3,0,1)*30", 0, 0))
        for j in range(3):
            for s, n in ((-1, 'd'), (1, 'e')): h = j * 60 + (0 if s < 0 else 80); mais(an, f'braco{j}{n}', (f"{onda(64, h, 13)}-{S}*50", 0, f"{s}*{onda(51, h, 10)}")); mais(an, f'ante{j}{n}', (f"{onda(64, h - 60, 16)}+{S}*30", 0, 0))
        for s in (-1, 1): [mais(an, f'bigode{s + 1}{i}', (onda(120, -i * 50, 9), onda(100, -i * 45 + s * 30, 12), 0)) for i in range(5)]
    return f, {'escama': 'escama_jade', 'ventre': 'ventre_ouro', 'petalas': 'crina_mar', 'petalas_claras': 'crina_mar', 'petalas_escuras': 'escama_mar', 'pelo': 'crina_mar', 'casca_clara': 'ouro', 'petala': 'petala_mar', 'flor': 'flor_mar', 'olho': 'luz_ouro', 'luz_rosa': 'luz_jade', 'aro': 'aro_jade', 'pano_rosa': 'crina_mar'}
def raposa():
    def f(g, an):
        import raposa as R
        R.corpo(g, an, 'l', 9, 9, 11, 9.4, 'olho_azul', 'fogo_azul2', 'olho_azul', 72); g.centro('cabeca', (0, 51.6, -28.6), (4.4, 4.4, .2), 'flor_azul', rot=(-34, 0, 0))
        o = g.osso('luas', 'corpo', (0, 34, 0)); an[o] = {"rotation": [0, f"{L}*30", 0]}
        for i in range(9): a = math.radians(i * 40); X, Z = math.sin(a) * 27, math.cos(a) * 27; q = g.osso(f'fogo{i}', o, (X, 34, Z)); [g.cubo(q, (X - 3, 31, Z), (6, 9, 0), 'fogo_azul2', rot=(0, r, 180), piv=(X, 35, Z)) for r in (0, 90)]; g.centro(q, (X, 33, Z), (2.6, 2.6, 2.6), 'olho_azul', rot=(45, 45, 0)); an[q] = {"position": [0, onda(70, i * 80, 5), 0], "scale": [1, f"1+{onda(380, i * 61, .2)}", 1]}
        mais(an, 'corpo', (f"{onda(66, 0, 2)}-{S}*12", 0, onda(33, 0, 2)), (0, onda(66, 0, .9), f"-{S}*9")); mais(an, 'pescoco', (f"{onda(66, 40, 5)}+{S}*30", onda(35, 0, 8), 0)); mais(an, 'cabeca', (f"-{S}*16", 0, onda(35, 70, 5))); mais(an, 'boca', (f"math.clamp(math.sin({L}*27)*4-3,0,1)*34+math.max(0,{S})*20", 0, 0))
    return f, {'pelo_branco': 'pelo_lunar', 'pelo': 'pelo_lunar2', 'petalas': 'fogo_azul', 'petalas_claras': 'pelo_lunar2', 'petala': 'petala_azul', 'flor': 'flor_azul', 'olho': 'olho_azul', 'vermelho': 'olho_azul', 'pano_rosa': 'pano_azul', 'aro': 'aro_azul'}
def samurai():
    def f(g, an):
        C._samurai(g, an); guerreiro_vivo(an, 2)
        for i in range(8): a = i * 45; o = g.osso(f'raio{i}', 'corpo', (0, 30, 0), (0, a, 0)); q = g.osso(f'raiop{i}', o, (0, 30 + (i % 3) * 9, -19)); g.centro(q, (0, 30 + (i % 3) * 9, -19), (1, 9, 0), 'luz_roxa', rot=(0, 0, 24)); g.centro(q, (1.4, 23 + (i % 3) * 9, -19), (1, 7, 0), 'luz_roxa', rot=(0, 0, -30)); an[o] = {"rotation": [0, f"{L}*{46 + i * 7}", 0]}; an[q] = {"scale": f"math.sin({L}*900+{i * 97})>0.55?1:0.01"}
    return f, {'laca': 'laca_trovao', 'petalas': 'folhagem_rubra', 'petalas_claras': 'folhagem_rubra', 'petala': 'folha_rubra', 'flor': 'flor_roxa', 'luz_rosa': 'luz_roxa', 'mascara_oni': 'mascara_trovao', 'porcelana': 'pele_noite', 'pano_rosa': 'pano_roxo', 'pano_petala': 'pano_roxo', 'barra': 'pano_roxo', 'pelo': 'pelo_branco', 'penugem': 'folha_rubra', 'casca_clara': 'osso', 'lamina_sakura': 'lamina_raio', 'lamina_noite': 'lamina_raio', 'lamina_carmesim': 'lamina_raio', 'obi': 'obi_preto'}
FAZ = dict(kannon=kannon, ashura=ashura, ryujin=ryujin, raposa=raposa, samurai=samurai)
NOMES = dict(kannon='Kannon das Mil Mãos', ashura='Ashura da Chama Eterna', ryujin='Ryūjin, Rei dos Mares', raposa='Kyūbi da Lua Azul', samurai='Shōgun do Trovão')
def deus(k, pos):
    f, t = FAZ[k](); g, an = C.deus(k, pos, f, troca=t); return g, troca_soco(an)
def fogueira(pos):
    g, an = cauda2.raposa(pos); an = troca_soco(an); mais(an, 'corpo', (0, 0, onda(34, 0, 2)), (0, 0, f"-{S}*10")); mais(an, 'pescoco', (f"{onda(60, 30, 4)}+{S}*26", onda(31, 0, 7), 0)); return g, an
