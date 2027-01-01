import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); BP, RP = RAIZ + '/Sukuna_NJ_BP', RAIZ + '/Sukuna_NJ_RP'; NS = 'njsukuna'; VERSAO = [13, 0, 0]
def grava(p, o, fino=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False, **({'separators': (',', ':')} if fino else {'indent': 1}))
def fonte(n): return json.load(open(f'{AQUI}/fontes/{n}.json', encoding='utf-8'))
def img(p, im): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True)
