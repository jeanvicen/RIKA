"""Roda os cenários no servidor oficial do Bedrock (baixe em minecraft.net e use bds.py). Uso: python3 rodar.py <pasta da bancada> [cenário ...] (repetir: fuga:1 fuga:2)"""
import sys, os, shutil, json, subprocess, re
from concurrent.futures import ThreadPoolExecutor
A = os.path.dirname(os.path.abspath(__file__)); BP = os.path.dirname(os.path.dirname(A)) + "/Reino_NJ_BP"; S = sys.argv[1]
TODOS = re.findall(r"^  async (\w+)\(", open(A + "/cenarios.js", encoding="utf-8").read(), re.M); quais = sys.argv[2:] or TODOS
def um(k):
    i, n = k; c = n.split(":")[0]; n = n.replace(":", "_"); d = f"{S}/packs/{n}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(BP, d)
    m = json.load(open(d + "/manifest.json")); m["dependencies"] = [{"module_name": "@minecraft/server", "version": "2.13.0-beta"}, {"module_name": "@minecraft/server-ui", "version": "2.5.0-beta"}, {"module_name": "@minecraft/server-gametest", "version": "1.0.0-beta"}]; json.dump(m, open(d + "/manifest.json", "w"))
    shutil.copy(A + "/cenarios.js", d + "/scripts/"); open(d + "/scripts/cenario.js", "w").write(f'export const CENARIO = "{c}";'); open(d + "/scripts/main.js", "a").write('\nimport "./cenarios.js";\n')
    return n, subprocess.run([sys.executable, S + "/bds.py", n, str(21000 + i * 10), "115", d], capture_output=True, text=True).stdout
falhou = 0
with ThreadPoolExecutor(4) as ex:
    for n, o in ex.map(um, enumerate(quais)):
        L = [l.split("] ", 1)[-1] for l in o.split("\n") if "[T]" in l or "ERROR" in l or "[Reino]" in l or "WARN" in l and "FIM_TESTE" not in l]; ok = "PASSOU" in o and "FALHOU" not in o; falhou += not ok
        print("OK  " if ok else "ERRO", n); print("\n".join("     " + l[:420] for l in L[:14]))
sys.exit(falhou)
