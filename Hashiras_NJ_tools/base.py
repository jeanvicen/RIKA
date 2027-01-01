"""Passo 1: tira a base do Samurai Sakura (o pacote que já está em arquivos/) e troca o nome interno dele.
njsakura -> njkatana tem o mesmo tamanho de propósito: as construções (.mcstructure) são binárias e guardam o tamanho do texto."""
import os, shutil, sys, zipfile, json
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(AQUI)
BASE = os.path.join(REPO, "arquivos", "Samurai_Sakura_NJ_v1.7.0.mcaddon")
VERSAO = [1, 0, 0]; NOME = "Hashiras: Três Lâminas"
DESC = "Chapéu de palha, manto de anjo e lâmina-véu: três Hashiras, mais de 200 poderes novos, Onis que regeneram, cortes, bandagem e sangue de Oni. Por @0neajx"
U = lambda n: f"b7c3e9a4-52d1-4f86-a3b0-6e1d48f2c{n:03d}"

def base(saida):
    shutil.rmtree(saida, ignore_errors=True); os.makedirs(saida); z = zipfile.ZipFile(BASE); n = 0
    for i in z.infolist():
        if i.is_dir(): continue
        nome = i.filename.replace("Samurai_Sakura_NJ", "Hashiras_NJ").replace("njsakura", "njkatana"); alvo = os.path.join(saida, nome)
        assert os.path.abspath(alvo).startswith(os.path.abspath(saida)); os.makedirs(os.path.dirname(alvo), exist_ok=True)
        open(alvo, "wb").write(z.read(i).replace(b"njsakura", b"njkatana")); n += 1
    bp, rp = (os.path.join(saida, "Hashiras_NJ_" + k) for k in ("BP", "RP"))
    for p, cab, mods in ((rp, 1, [2]), (bp, 3, [4, 5])):
        c = os.path.join(p, "manifest.json"); m = json.load(open(c)); m["header"].update(name=NOME, description=DESC, uuid=U(cab), version=VERSAO)
        for k, x in zip(mods, m["modules"]): x.update(uuid=U(k), version=VERSAO)
        for d in m.get("dependencies", []):
            if "uuid" in d: d.update(uuid=U(1), version=VERSAO)
        json.dump(m, open(c, "w"), ensure_ascii=False, separators=(",", ":"))
    return bp, rp, n

if __name__ == "__main__": print(base(sys.argv[1]))
