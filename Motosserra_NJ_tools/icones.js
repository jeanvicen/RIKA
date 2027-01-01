// Ícones dos itens e do painel, e pack_icon. Uso: THREE_DIR=... node icones.js <pasta temporária>
const path = require("path"), fs = require("fs"), raiz = path.dirname(__dirname), { abre } = require("../Sete_Pecados_NJ_tools/visor.js"), tmp = process.argv[2];
const R = "Motosserra_NJ_RP/", an = R + "animations/njserra.animation.json", M = (g, t, a = [], s = 1, q = {}) => ({ geo: `${R}models/entity/njserra_${g}.geo.json`, tex: `${R}textures/njserra/${t}.png`, emis: true, anims: a.map((x) => [an, "animation.njserra." + x]), t: s, q });
(async () => {
  const v = await abre(raiz), c = { w: 384, h: 384, fundo: null, fov: 28 }, f = (n, it, cam, olha) => v.cena({ ...c, itens: [it], cam, olha }, `${tmp}/${n}.png`), h = (g, a, t) => M(g, "heroi", a, t), b = (g, a, t) => M(g, "bichos", a, t), q = [-3.4, 2.1, -4.6], o = [0, 1.05, 0];
  await f("motor", h("motor", []), [-.9, 1.5, -2], [0, 1.2, -.05]); await f("orbe", h("orbe", []), [-1.9, 1.5, -1.1], [.375, .94, 0]);
  for (const [n, t] of [["investida", .4], ["giro", .5], ["aereo", .62], ["pesado", .5], ["corrente", .3], ["bebe", .4], ["finaliza", 1.5]]) await f("g_" + n, h("forma1", [n, "m1f"], t), q, o);
  for (const i of [1, 2, 3, 4]) await f("f" + i, h("forma" + i, ["parado", "m" + i], 1), i === 4 ? [-5, 3, -7] : q, i === 4 ? [0, 1.9, 0] : [0, 1.25, 0]);
  for (const [n, t, cam, ol] of [["boitata", 1.5, [-4, 5, -7], [0, .8, 0]], ["mapinguari", .75, [-3, 3.4, -8], [0, 1.9, 0]], ["curupira", 1.3, [-2.2, 2, -4.8], [0, 1.25, 0]], ["iara", 1.6, [-2, 2.2, -4.6], [0, 1.3, 0]], ["maedoouro", 1, [-2.6, 1.4, -4.6], [0, .5, 0]], ["saci", 1, [-2, 2.4, -6], [0, 1.6, 0]]]) await f("p_" + n, b(n, [n], t), cam, ol);
  await f("b_ronco", b("ronco", ["ronco"], 1), [-.9, .8, -1.5], [0, .25, -.1]); await f("b_tesoura", b("tesoura", ["tesoura_base", "tesoura_0"], 1), [-3, 2.6, -6.6], [0, 1.9, 0]); await f("b_estaca", b("estaca", ["estaca_base", "estaca_0"], 1), [-3.4, 3, -8.6], [0, 2.1, 0]);
  await v.cena({ w: 512, h: 512, fundo: 0x0d3a42, chao: false, fov: 30, itens: [M("forma3", "heroi", ["cena"], 3.3)], cam: [-2.2, 1.2, -4.4], olha: [0, 1.2, 0] }, `${tmp}/pack.png`); await v.fecha();
  require("child_process").execFileSync("python3", ["-c", `
import sys,glob,os
from PIL import Image
t,r=sys.argv[1:]; d=r+"/Motosserra_NJ_RP/textures/njserra/itens"; os.makedirs(d,exist_ok=True)
for f in glob.glob(t+"/*.png"):
    n=os.path.basename(f)[:-4]; i=Image.open(f).convert("RGBA")
    if n=="pack":
        for b in ("BP","RP"): i.convert("RGB").resize((256,256),Image.LANCZOS).save(f"{r}/Motosserra_NJ_{b}/pack_icon.png",optimize=True)
        continue
    i=i.crop(i.getbbox()); k=max(i.size); q=Image.new("RGBA",(k,k)); q.paste(i,((k-i.width)//2,(k-i.height)//2)); q.resize((64,64),Image.LANCZOS).save(f"{d}/{n}.png",optimize=True)
`, tmp, raiz]);
})();
