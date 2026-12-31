// Fotografa os próprios modelos do mod para virar ícone de item e capa do pacote.
// Uso: THREE_DIR=<pasta com three e molangjs> node icones.js <pasta temporária>
const { abre } = require("./visor.js"), { execFileSync: py } = require("child_process"), path = require("path");
const T = path.resolve(process.argv[2]), RP = path.resolve(__dirname, "../Sete_Pecados_NJ_RP"), BP = path.resolve(__dirname, "../Sete_Pecados_NJ_BP");
const A = RP + "/animations/nj7p.animation.json", M = (g, t, x = {}) => ({ geo: `${RP}/models/entity/${g}.geo.json`, tex: `${RP}/textures/nj7p/${t}.png`, emis: 1, ...x }), an = (...n) => n.map((k) => [A, "animation.nj7p." + k]);
const voa = { "query.is_on_ground": 0 }, corpo = (quem, x) => ({ geo: T + "/boneco.geo.json", tex: `${T}/${quem}.png`, ...x });
(async () => {
  py("python3", [path.join(__dirname, "boneco.py"), T]); const v = await abre("/"), b = { w: 512, h: 512, fundo: null, amb: 2.4 };
  const I = { lanca: [[M("spear_guardian", "king", { yaw: 0 })], [4.2, 4.4, 0], [0, .5, .1], 46], aldan: [[M("nj7p_aldan", "aldan", { t: 1.2, anims: [] })], [.7, .95, -1.35], [0, .5, 0], 38], dominio: [[M("king_flor_tempo", "king", { t: 6, anims: [[RP + "/animations/flor_tempo.animation.json", "animation.njking.flor_tempo.idle"]] })], [1.4, 4.2, -6.5], [0, 3.6, 0], 35],
    cachecol: [[M("nj7p_cachecol", "cachecol")], [.9, 1.75, -1.5], [0, 1.36, .08], 34], cachecol_asas: [[M("nj7p_cachecol_asas", "cachecol_asas", { t: .3, anims: an("asas_paira") })], [.8, 1.7, -4.2], [0, 1.5, .1], 36], cachecol_rei: [[M("nj7p_cachecol_rei", "cachecol_rei", { t: .3, anims: an("asas_paira") })], [.8, 1.7, -5.8], [0, 1.45, .1], 44],
    chapeu: [[M("nj7p_chapeu", "chapeu")], [1.3, 2.5, -1.9], [0, 2.2, .06], 38], chapeu_infinity: [[M("nj7p_chapeu_infinity", "chapeu_infinity", { t: 2, anims: an("infinity") })], [1, 2.2, -3.6], [0, 1.65, .3], 40] };
  const fx = (g, tex, x = {}) => M("nj7p_" + g, tex, { t: 1, q: { "query.property": 1 }, ...x }), sel = (n, y = 0) => fx("selo", "circulo" + n, { pos: [0, y, .5], escala: .62 }), Q = (itens, cam = [0, .5, -3.4], olha = [0, .5, 0], fov = 36) => [itens, cam, olha, fov], cor = (c) => "magia_" + c;
  Object.assign(I, {
    m_random_ball: Q(["roxo", "fogo", "gelo", "raio", "veneno"].map((c, i) => fx("esfera", cor(c), { escala: .62, pos: [Math.sin(i * 1.257) * .62, .15 + Math.cos(i * 1.257) * .62, 0] }))), m_shock_stinger: Q([-1, 0, 1].map((i) => fx("agulha", cor("raio"), { pos: [i * .42, .2 + i * .1, 0], yaw: 60 })), [0, 1.1, -3], [0, .3, 0]),
    m_exterminate_ray: Q([fx("raio", cor("roxo"), { pos: [1.4, .4, .4], yaw: 118 }), fx("raio", cor("roxo"), { pos: [.55, .4, -.05], yaw: 118 })], [0, 1, -3.4], [.2, .4, 0]), m_double_impact: Q([sel(4), fx("agulha", cor("gelo"), { pos: [0, .7, -.3], yaw: 70 }), fx("agulha", cor("raio"), { pos: [0, .1, -.3], yaw: -70 })], [0, 1, -5], [0, 1, 0]),
    m_perfect_cube: Q([fx("cubo", cor("roxo"))], [7, 6.5, -9], [0, 2.4, 0], 36), m_absolute_cancel: Q([fx("circulo", "circulo4", { escala: .9 })], [0, 4.4, -2], [0, 0, 0], 40), m_teleportation: Q([fx("circulo", "circulo0", { escala: .7 }), fx("esfera", cor("roxo"), { pos: [0, .7, 0], escala: .9 })], [0, 2.2, -3.6], [0, .5, 0], 40),
    m_purgatory_venom: Q([fx("circulo", "circulo2", { escala: .8 }), ...[0, 1, 2].map((i) => fx("esfera", cor("veneno"), { pos: [Math.sin(i * 2.1) * .6, .5 + i * .2, Math.cos(i * 2.1) * .5], escala: .6 }))], [0, 2.2, -4], [0, .5, 0], 38), m_cursed_engagement: Q([fx("selo", "circulo3")], [0, 1, -5], [0, 1, 0], 38), m_chrono_coffin: Q([fx("caixao", cor("gelo"))], [2.4, 2, -5], [0, 1.1, 0], 36),
    m_power_limit_break: Q([fx("circulo", "circulo1", { escala: .9 }), fx("esfera", cor("raio"), { pos: [0, .8, 0], escala: 1.1 })], [0, 2.4, -4], [0, .5, 0], 38), m_power_full_conversion: Q([fx("selo", "circulo0", { pos: [0, 0, .7], escala: .8 }), fx("esfera", cor("roxo"), { pos: [0, .3, 0], escala: 1.7 })], [0, .9, -5], [0, .9, 0], 36), m_fire_storm: Q([[-.5, .9], [.45, .5], [0, 0]].map(([x, y]) => fx("esfera", cor("fogo"), { pos: [x, y, 0], escala: .85 })), [0, .8, -4], [0, .8, 0]),
    m_dragon_wave: Q([fx("dragao", cor("gelo"), { yaw: 70 })], [0, 1.6, -5], [.7, .3, 0], 40), m_endless_whirl: Q([fx("tornado", cor("gelo"))], [0, 2.2, -8], [0, 1.8, 0], 38), m_icicle_castle: Q([fx("gelo", cor("gelo"))], [0, 3, -7], [0, .9, 0], 38), m_infinity: Q([fx("circulo", "circulo1", { escala: .8 }), M("nj7p_aldan", "aldan", { pos: [0, .5, 0], escala: 1.1 })], [0, 2.4, -3.8], [0, .6, 0], 38),
    m_desastre: Q([fx("circulo", "circulo3", { escala: .8 }), fx("esfera", cor("sangue"), { pos: [0, .5, 0] })], [0, 2.4, -3.8], [0, .4, 0], 38), m_danca: Q([sel(2), M("spear_dagger", "king", { pos: [0, .2, -.4], yaw: 90 })], [0, 1, -4.6], [0, 1, 0], 36), m_telepatia: Q([fx("circulo", "circulo2", { escala: .9 })], [0, 4.4, -2], [0, 0, 0], 40), m_travesseiro: Q([M("king_pillow", "king")], [1.2, 1.4, -2.6], [0, .4, 0], 36),
    m_esquiva: Q([corpo("king", { t: .12, anims: an("p.esquiva_d") }), M("nj7p_cachecol", "cachecol", { t: .12, anims: an("p.esquiva_d") })], [.6, 1.4, -4.6], [0, .95, 0], 32) });
  for (const [n, [itens, cam, olha, fov]] of Object.entries(I)) await v.cena({ ...b, itens, cam, olha, fov }, `${T}/i_${n}.png`);
  const K = { pos: [.95, .35, 0], yaw: -14, t: .32, q: voa }, E = { pos: [-.95, 0, .1], yaw: 16, t: 1.1, q: { "query.is_on_ground": 1 } };
  const capa = [corpo("king", { ...K, anims: an("p.voo") }), M("nj7p_cachecol_rei", "cachecol_rei", { ...K, anims: an("p.voo", "asas_paira", "cachecol") }), M("spear_guardian", "king", { pos: [2.1, .75, -.9], yaw: 40, escala: .55 }), corpo("merlin", { ...E, anims: an("p.canaliza") }), M("nj7p_chapeu_infinity", "chapeu_infinity", { ...E, anims: an("p.canaliza", "infinity", "chapeu") }), M("nj7p_aldan", "aldan", { pos: [-1.95, 1.2, -.8], escala: .85 }), M("nj7p_circulo", "circulo0", { pos: [-.95, 0, 0], escala: .55 }), M("nj7p_circulo", "circulo2", { pos: [.95, 0, 0], escala: .5 })];
  await v.cena({ w: 1024, h: 1024, fundo: null, amb: 2.3, itens: capa, cam: [0, 1.9, -7.6], olha: [0, 1.35, 0], fov: 36 }, T + "/capa.png");
  await v.fecha();
  py("python3", ["-c", `
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageDraw
T, RP, BP = sys.argv[1:4]; os.makedirs(RP + "/textures/nj7p/itens", exist_ok=True)
for f in sorted(os.listdir(T)):
    if not f.startswith("i_"): continue
    im = Image.open(T + "/" + f).convert("RGBA"); a = np.asarray(im).copy(); a[..., 3] = np.where(a[..., 3] > 40, a[..., 3], 0); im = Image.fromarray(a); im = im.rotate(-45, Image.BICUBIC, expand=True) if f == "i_lanca.png" else im; im = im.crop(im.getbbox()); n = max(im.size); q = Image.new("RGBA", (n, n)); q.paste(im, ((n - im.width) // 2, (n - im.height) // 2))
    
    q.resize((64, 64), Image.LANCZOS).save(RP + "/textures/nj7p/itens/" + f[2:], optimize=True)
n = 512; y, x = np.mgrid[0:n, 0:n] / n; k = np.clip(np.hypot(x - .5, y - .46) * 1.5, 0, 1)[..., None]; e = np.array((255, 196, 96.)) * (1 - x[..., None]) * .0 + np.array((206, 120, 214.)) * (1 - x[..., None]) + np.array((90, 206, 132.)) * x[..., None]; g = Image.fromarray((e * (1 - k) + np.array((20, 10, 40.)) * k).astype("uint8")).convert("RGBA")
c = Image.open(T + "/capa.png").convert("RGBA").resize((n, n), Image.LANCZOS); som = Image.new("RGBA", (n, n), (12, 4, 26, 0)); som.putalpha(c.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda q: int(q * .75))); g.alpha_composite(som); g.alpha_composite(c); g = g.convert("RGB")
for p in (BP, RP): g.resize((256, 256), Image.LANCZOS).save(p + "/pack_icon.png", optimize=True)
g.save(T + "/capa512.png")
`, T, RP, BP]);
})();
