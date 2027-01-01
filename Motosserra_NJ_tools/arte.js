// Capa do site feita com os modelos do mod. Uso: THREE_DIR=... node arte.js <pasta temporária>  (depois chama arte.py)
const path = require("path"), raiz = path.dirname(__dirname), { abre } = require("../Sete_Pecados_NJ_tools/visor.js"), tmp = process.argv[2];
const R = "Motosserra_NJ_RP/", an = R + "animations/njserra.animation.json", M = (g, t, a, s, x = {}) => ({ geo: `${R}models/entity/njserra_${g}.geo.json`, tex: `${R}textures/njserra/${t}.png`, emis: true, anims: a.map((x) => [an, "animation.njserra." + x]), t: s, ...x });
(async () => {
  const v = await abre(raiz), c = { fundo: null, fov: 30, amb: 1.5 };
  await v.cena({ ...c, w: 1300, h: 1150, cam: [-2.8, 1.3, -6], olha: [0, 1.3, 0], itens: [M("forma3", "heroi", ["cena"], 3.3)] }, tmp + "/a_heroi.png");
  await v.cena({ ...c, w: 700, h: 560, cam: [-1, .6, -2], olha: [0, .3, 0], itens: [M("ronco", "bichos", ["ronco"], 1)] }, tmp + "/a_ronco.png");
  await v.cena({ ...c, w: 900, h: 900, cam: [-2.5, 2, -8.4], olha: [0, 2, 0], itens: [M("tesoura", "bichos", ["tesoura_base", "tesoura_1"], .42)] }, tmp + "/a_tesoura.png");
  await v.cena({ ...c, w: 900, h: 900, cam: [3, 2.2, -9], olha: [0, 2.2, 0], itens: [M("estaca", "bichos", ["estaca_base", "estaca_1"], .55)] }, tmp + "/a_estaca.png");
  await v.fecha(); require("child_process").execFileSync("python3", [path.join(__dirname, "arte.py"), tmp, raiz], { stdio: "inherit" });
})();
