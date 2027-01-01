"""Fecha o .mcaddon. Uso: python3 pacote.py   (rode antes gerar.py, sons.py e capa.py; confira com valida.py)"""
import os, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = f"{R}/arquivos/Monarca-das-Sombras-NJ-v1.0.0.mcaddon"
if os.path.exists(S): os.remove(S)
with zipfile.ZipFile(S, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in ("Monarca_NJ_BP", "Monarca_NJ_RP"):
        for d, sub, fs in os.walk(f"{R}/{p}"):
            sub.sort()
            for f in sorted(fs): c = os.path.join(d, f); i = zipfile.ZipInfo(os.path.relpath(c, R), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; z.writestr(i, open(c, "rb").read())
print(os.path.getsize(S), "bytes")
