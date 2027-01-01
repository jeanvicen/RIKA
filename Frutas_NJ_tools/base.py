"""Caminhos, gravação e o essencial que todo gerador usa."""
import json, os, zlib
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
BP, RP, NS = RAIZ + "/Frutas_NJ_BP", RAIZ + "/Frutas_NJ_RP", "frutasnj"
VERSAO = [1, 0, 0]; MOTOR = [1, 26, 51]; SAIDA = RAIZ + "/arquivos/Frutas-do-Diabo-NJ-v1.0.0.mcaddon"
def grava(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":") if "/models/" in p or "/animations/" in p else None, indent=None if "/models/" in p or "/animations/" in p else 1) + "\n")
def semente(t): return zlib.crc32(t.encode())
def acaso(t): return np.random.default_rng(semente(t))
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
