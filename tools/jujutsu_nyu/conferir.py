#!/usr/bin/env python3
"""Confere se tudo que os scripts citam (ícones, animações, partículas, entidades, itens, blocos) existe nos packs.

    python3 tools/jujutsu_nyu/conferir.py
"""
import glob, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); os.chdir(R)
S = {f: open(f, encoding='utf-8').read() for f in glob.glob('JujutsuNyu_BP/scripts/*.js')}; T = '\n'.join(S.values()); ruim = 0
def le(p): return ''.join(open(f, encoding='utf-8').read() for f in glob.glob(p, recursive=True))
def ver(nome, usa, tem):
    global ruim; f = sorted(set(usa) - set(tem)); ruim += len(f); print(f'{nome}: {len(set(usa))} usados,', 'faltando ' + ', '.join(f) if f else 'ok')
CLAS = 'astral tear mascara carrilhao tinta forja errante lanterna livre demo'.split()
ARMAS = re.findall(r"^arma\('(\w+)'", T, re.M)
ver('ícones', set(re.findall(r"IC\('(\w+)'\)", T)) - {'orbe_'} | {'orbe_' + c for c in CLAS} | set(ARMAS) | {'brasa_ancestral', 'petala_eterna'}, [os.path.basename(f)[:-4] for f in glob.glob('JujutsuNyu_RP/textures/nyu/item/*.png')])
anims = set(re.findall(r'"animation\.nyu\.([\w.]+)"\s*:', le('JujutsuNyu_RP/animations/*.json')))
GEST = r"(?:gesto\(\w+, |anim: )'(\w+)'"
ver('gestos', {'j.' + a for a in re.findall(GEST, T)} | {'j.' + a for a in re.findall(r"return (?:[^;']*\? )?'(\w+)'", S['JujutsuNyu_BP/scripts/animacao.js'])}, anims)
ver('animações de criaturas', set(re.findall(r"'animation\.nyu\.([\w.]+)'", T)) - {'j.', 'j'} | {'raposa.' + a for a in re.findall(r"anima\(p, '(\w+)'\)", T) if a not in ('soco', 'pisao')} | {'colosso.soco', 'colosso.pisao'}, anims)
parts = re.findall(r'"identifier"\s*:\s*"nyu:(\w+)"', le('JujutsuNyu_RP/particles/*.json'))
ver('partículas', set(re.findall(r"\bpart\((?:\w+(?:\.\w+)*), '(\w+)'", T)) | set(re.findall(r"\b(?:linha|roda)\((?:\w+(?:\.\w+)*), '(\w+)'", T)) | set(re.findall(r"amb: '(\w+)'", T)), parts)
ids = {p: re.findall(r'"identifier"\s*:\s*"nyu:(\w+)"', le(f'JujutsuNyu_BP/{p}/*.json')) for p in ('items', 'entities', 'blocks')}
ver('entidades', {'fx_' + a for a in re.findall(r"\bfx\((?:\w+(?:\.\w+)*), '(\w+)'", T)} | set(re.findall(r"invocar\(p, '(\w+)'", T)) | set(re.findall(r"marco: '(\w+)'", T)) | set(re.findall(r"poe\('(\w+)'", T)) | set(re.findall(r"spawnEntity\('nyu:(\w+)'", T)) - {'fx_'}, ids['entities'])
ver('blocos', set(re.findall(r"piso: '(\w+)'", T)) | set(re.findall(r"setType\('nyu:(\w+)'", T)) | set(re.findall(r"ilhaB: '(\w+)'", T)), ids['blocks'])
ver('itens', set(re.findall(r"'nyu:(\w+)', \d", T)) - {'ceu'} | set(re.findall(r"\bdar\(p, '(\w+)'", T)) | set(re.findall(r"case 'nyu:(\w+)'", T)) | set(ARMAS), ids['items'])
ver('névoas', re.findall(r"^  (\w+): \{ n: '", S['JujutsuNyu_BP/scripts/dominios.js'], re.M), re.findall(r'"nyu:nevoa_(\w+)"', le('JujutsuNyu_RP/fogs/*.json')))
sys.exit(1 if ruim else 0)
