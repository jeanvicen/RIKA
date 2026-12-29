#!/usr/bin/env python3
"""Junta os dois pacotes num .mcaddon:  python3 tools/jujutsu_nyu/empacotar.py [pasta_de_saida]"""
import json, os, sys, zipfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); P = ('JujutsuNyu_BP', 'JujutsuNyu_RP')
v = '.'.join(map(str, json.load(open(f'{R}/{P[0]}/manifest.json'))['header']['version'])); saida = os.path.join(sys.argv[1] if len(sys.argv) > 1 else R, f'Jujutsu-Nyu-v{v}.mcaddon'); n = 0
with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in P:
        for d, _, fs in sorted(os.walk(f'{R}/{p}')):
            for f in sorted(fs):
                c = os.path.join(d, f)
                if f.endswith('.json'): json.load(open(c, encoding='utf-8'))
                z.write(c, os.path.relpath(c, R)); n += 1
print(saida, n, 'arquivos', os.path.getsize(saida) // 1024, 'KB')
