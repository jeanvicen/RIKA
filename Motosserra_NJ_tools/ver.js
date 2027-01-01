// Prévia: node ver.js cenas.json saida_dir (usa o visor dos 7 Pecados). THREE_DIR = pasta com node_modules
const path = require("path"), fs = require("fs"); const { abre } = require("../Sete_Pecados_NJ_tools/visor.js");
(async () => { const l = JSON.parse(fs.readFileSync(process.argv[2])), v = await abre(path.dirname(__dirname)); for (const c of l) await v.cena(c, path.join(process.argv[3], c.arq)); await v.fecha(); })();
