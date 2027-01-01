// Monta, pro visualizador, todas as camadas de um efeito do mod a partir dos próprios arquivos do jogo (entidade, render controller, animação).
const fs = require("fs"), path = require("path"), Module = require("module"), raiz = path.dirname(__dirname), RP = "Criador_NJ_RP";
const arq = path.join(raiz, "Sete_Pecados_NJ_tools/visor.js"), m = new Module(arq, module); m.filename = arq; m.paths = Module._nodeModulePaths(path.dirname(arq));
m._compile(fs.readFileSync(arq, "utf8").replace("t.flipY=false;", "t.flipY=false;t.wrapS=t.wrapT=T.RepeatWrapping;"), arq);   // as malhas repetem a textura, igual no jogo
const umd = { exports: {} }; new Function("module", "exports", fs.readFileSync(path.join(process.env.THREE_DIR, "node_modules/molangjs/dist/molang.umd.js"), "utf8")).call(umd, umd, umd.exports); const Molang = umd.exports.default || umd.exports;
const J = (p) => JSON.parse(fs.readFileSync(path.join(raiz, RP, p)));
const rcs = J("render_controllers/criador.render_controllers.json").render_controllers, AN = RP + "/animations/criador.animation.json";
function ef(nome, { t = 2, tam = 1, cor = 0, fim = 0, escala = 1, ...x } = {}) {
  const d = J(`entity/${nome}.entity.json`)["minecraft:client_entity"].description, p = { tam, cor, fim }, v = {}, M = new Molang(), parse = (s) => Number(M.parse(s.replace(/q\.property\('criador:(\w+)'\)/g, (_, k) => p[k]).replace(/\bq\./g, "query.").replace(/\bv\./g, "variable."), { "query.life_time": t, "query.delta_time": 0, ...v }));
  for (const l of [...d.scripts.initialize, ...d.scripts.pre_animation]) { const [, k, e] = l.match(/^v\.(\w+)=(.*);$/s); v["variable." + k] = parse(e); }
  return d.render_controllers.map((r) => { const c = rcs[r], g = c.geometry.slice(9), mt = Object.values(c.materials[0])[0].slice(9); let tx = c.textures[0]; if (tx.startsWith("Array")) tx = c.arrays.textures["Array.cor"][cor]; const gn = d.geometry[g].split(".").pop();
    return { geo: `${RP}/models/entity/criador_${gn}.geo.json`, tex: `${RP}/${d.textures[tx.slice(8)]}.png`, emis: mt === "atlas", glow: mt === "brilho" ? "add" : mt === "fantasma" ? "normal" : mt === "solido" ? "nada" : undefined, anims: [[AN, "animation.criador." + nome]], t, props: p, q: v, escala, ...x }; });
}
const nucleo = (anims, x = {}) => ({ geo: RP + "/models/entity/criador_nucleo.geo.json", tex: RP + "/textures/criador/atlas.png", emis: true, anims: ["nucleo", ...anims].map((a) => [AN, "animation.criador." + a]), t: 1, q: { "query.is_using_item": 0 }, ...x });
module.exports = { abre: m.exports.abre, ef, nucleo, raiz };
