// Renderiza os ícones a partir dos próprios modelos. Uso: THREE_DIR=.../three/build node icones.js  (rode depois do gerar.py; e gere de novo em seguida)
const { abre } = require("./visor.js"), O = __dirname + "/icones/", A = "textures/entity/njarsenal/";
(async () => { const v = await abre(), b = { w: 256, h: 256, fundo: null, fov: 30 };
  for (let i = 0; i < 50; i++) { const n = String(i).padStart(2, "0"); await v.cena({ ...b, itens: [{ geo: "geometry.njarsenal.arma_" + n, tex: A + "armas", so: "^[rgp]0$", pos: [-16.07 / 16, -37 / 16, 38.8 / 16], yaw: 0 }], cam: [-3.4, 2.1, 4.2], olha: [.02, .02, .05] }, O + `arma_${n}.png`); }
  for (const r of "preta vermelha azul branca roxa verde dourada lunar fenix galactica".split(" ")) { const it = [{ att: "njarsenal:roupa_" + r, t: 2, q: {} }];
    await v.cena({ ...b, itens: it, cam: [1.6, 2.1, 5.4], olha: [0, 1.2, 0] }, O + `roupa_${r}.png`); }
  await v.cena({ ...b, w: 512, h: 512, itens: [{ geo: "geometry.njarsenal.katana", tex: A + "katana", pos: [0, 0, 0], yaw: 0 }], cam: [8, 2.35, 1.6], olha: [0, 2.35, 0], fov: 26 }, O + "katana.png");
  await v.cena({ ...b, itens: [{ ent: "njarsenal:missil", props: { queda: 1.5 }, t: .75 }], cam: [3.5, 28.5, 8], olha: [6.46, 26.9, 0], fov: 30 }, O + "missil.png");
  await v.fecha(); })();
