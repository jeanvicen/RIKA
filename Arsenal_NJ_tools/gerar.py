"""Gera o Arsenal NJ inteiro. python3 gerar.py"""
from base import *
import importlib
rc = {}
for m in ("modelos_armas", "cenario", "roupas", "personagem", "particulas", "sons", "interface", "pacote"):
    try: mod = importlib.import_module(m)
    except ModuleNotFoundError as e:
        if e.name != m: raise
        print("(pulando", m + ")"); continue
    rc.update(mod.tudo() or {}); print("ok", m)
grava(RP + f"/render_controllers/{NS}.render_controllers.json", {"format_version": "1.10.0", "render_controllers": rc})
