"""Gera tudo e empacota. Uso: python3 gerar.py [pasta de saída]. Os scripts do BP são escritos à mão e não são tocados."""
import sys, zipfile
from base import *
import comportamento, visual
comportamento.tudo(); visual.tudo()
saida = (sys.argv[1] if len(sys.argv) > 1 else RAIZ + "/arquivos") + f"/Reino-da-Noite-NJ-{ROTULO}.mcaddon"
with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for P in (BP, RP):
        for d, ds, fs in os.walk(P):
            ds.sort()
            for f in sorted(fs): c = os.path.join(d, f); i = zipfile.ZipInfo(os.path.relpath(c, RAIZ), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, open(c, "rb").read())
print(saida, os.path.getsize(saida) // 1024, "KB")
