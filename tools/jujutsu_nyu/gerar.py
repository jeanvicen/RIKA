#!/usr/bin/env python3
"""Refaz tudo que é gerado no Jujutsu Nyu (modelos, texturas, animações, partículas, itens, entidades).

    python3 tools/jujutsu_nyu/gerar.py [--sem-icones]

Os scripts (JujutsuNyu_BP/scripts) são escritos à mão e não são tocados.
Os ícones 3D são fotos dos modelos: precisam de node + playwright e da variável THREE_JS (caminho do three.min.js).
"""
import os, subprocess, sys
AQUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen')
for m in ('criaturas', 'itens3d', 'cenario', 'jogador', 'pacote_rp', 'icones', 'pacote_bp'):
    if m == 'icones' and ('--sem-icones' in sys.argv or not os.environ.get('THREE_JS')): print('icones: pulado'); continue
    print('==', m, flush=True); subprocess.run([sys.executable, m + '.py'], cwd=AQUI, check=True)
