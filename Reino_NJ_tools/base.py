"""Base dos geradores do Reino da Noite. Por 0neajx."""
import json, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP, RP, NS = RAIZ + "/Reino_NJ_BP", RAIZ + "/Reino_NJ_RP", "reinonj"
VERSAO, ROTULO = [0, 1, 1], "v0.1.1-prototipo"
PAPEIS = ["soldado", "corredor", "bruto", "engenheiro", "gritador"]
def grava(cam, dado):
    os.makedirs(os.path.dirname(cam), exist_ok=True)
    with open(cam, "w", encoding="utf-8") as f: json.dump(dado, f, ensure_ascii=False, indent=1); f.write("\n")
