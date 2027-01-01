// Desenha os ícones dos itens a partir dos modelos 3D. Uso: THREE_DIR=<pasta com node_modules de three e molangjs> node icones.js [pasta pra prévias]
const path = require("path"), fs = require("fs"), { chromium } = require("playwright"), raiz = path.dirname(__dirname);
const { abre } = require("../Sete_Pecados_NJ_tools/visor.js");
const geo = (n) => `Demon_Vamp_NJ_RP/models/entity/demonvamp_${n}.geo.json`, tex = "Demon_Vamp_NJ_RP/textures/demonvamp/atlas.png", an = "Demon_Vamp_NJ_RP/animations/demonvamp.animation.json";
const M = (n, anims = [], x = {}) => ({ geo: geo(n), tex, emis: true, anims: anims.map((a) => [an, "animation.demonvamp." + a]), ...x });
(async () => {
  const v = await abre(raiz), tmp = process.argv[2] || fs.mkdtempSync("/tmp/dv-");
  /* câmera olhando a lâmina de lado; a espada é girada depois em 2D pra ficar na diagonal */
  const c = { w: 512, h: 512, fundo: null, fov: 20 };
  for (const [n, y, d] of [["espada1", 1.3, 5.6], ["espada2", 1.35, 7], ["espada3", 1.45, 8], ["espada4", 1.57, 8.8]]) await v.cena({ ...c, itens: [M(n)], cam: [.375 + d, y, .0], olha: [.375, y, 0] }, `${tmp}/${n}.png`);
  await v.cena({ ...c, itens: [M("cristal")], cam: [.375 + 2, 1.4, -1], olha: [.375, .94, 0] }, `${tmp}/cristal.png`);
  for (const [n, y, d] of [["elmo", 1.85, 4.2], ["peito", 1.2, 4], ["calca", .6, 2.9], ["bota", .17, 1.9]]) await v.cena({ ...c, itens: [M(n)], cam: [d * .45, y + .35, -d], olha: [0, y, 0] }, `${tmp}/${n}.png`);
  await v.fecha();
  require("child_process").execFileSync("python3", ["-c", `
import sys
from PIL import Image
t,s=sys.argv[1:]
import os; os.makedirs(s,exist_ok=True)
for n in "espada1 espada2 espada3 espada4 cristal elmo peito calca bota".split():
    i=Image.open(f"{t}/{n}.png").convert("RGBA")
    if n.startswith("espada"): i=i.rotate(-45,Image.BICUBIC,expand=True)
    i=i.crop(i.getbbox()); k=max(i.size); q=Image.new("RGBA",(k,k)); q.paste(i,((k-i.width)//2,(k-i.height)//2)); q.resize((64,64),Image.LANCZOS).save(f"{s}/{n}.png")
`, tmp, raiz + "/Demon_Vamp_NJ_RP/textures/demonvamp/itens"]);
})();
