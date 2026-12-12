#!/usr/bin/env python3
"""Build RIKAR 0neajx v2.1.0 — fixes the 3 things Jean reported on his phone.

Run: python3 build_v21.py  (it runs build_v2.py first, then patches on top)

PROBLEM 1 — model "tudo quadrado, feio": the v2 Rika was 55 cubes / 15 bones.
  v2.1 adds ~38 detail cubes (tapered 3-step chin, back ribs, cheek spikes,
  brow horns, mane spikes, horn 3rd segments + purple tips, 2nd shoulder
  spikes, cursed-core glow frame, elbow spikes, claw tip extensions,
  tail fins, tail taper) -> ~93 cubes. Bedrock models are voxel by nature
  (no smooth curves exist); the fix is many small cubes + shading, and this
  file says so in the README. Face stays on -Z (entity forward in Bedrock).

PROBLEM 2 — katana disappears in hand: the v2 attachable had NO binding and
  NO hold animations, so the model was never parented to the hand bone and
  rendered floating at the entity origin (invisible in 1st person). Fix per
  the official Bedrock Wiki attachables doc (Method 2, model binding):
  single root bone "katana" with binding
  q.item_slot_to_bone_name(context.item_slot), children hilt/guard/blade,
  hold_first_person / hold_third_person animations with the wiki example's
  proven positions, scripts.animate on is_first_person. The saya is REMOVED
  from the held model (a sheathed 30-long black bar next to the blade is
  wrong when held; the katana is held unsheathed). Grip is re-centered on
  the hand origin (blade +Y, hilt -Y). render_offsets set neutral.

PROBLEM 3 — real panel on right-click: Bedrock Scripting API (stable modules
  @minecraft/server 2.10.0 + @minecraft/server-ui 2.2.0, released in 1.26.50
  — no Beta APIs toggle needed). scripts/main.js opens a real ActionFormData
  panel on world.afterEvents.itemUse of the head item, with toggles for
  summon/dismiss, follow/stay, fly (ride), giant, rage, heal, scream.
  Unlimited panel opens; only the SUMMON itself keeps the 20 s cooldown.
  The head item loses entity_placer + cooldown (those were the blockers).
  New entity events rika:stay / rika:follow / rika:ungiant / rika:unrage and
  functions rika/seguir, rika/ficar, rika/voar.
"""
import json, os, subprocess, sys, uuid
from PIL import Image, ImageDraw

ROOT = os.path.expanduser("~/workspace/rika-mod")
BP = os.path.join(ROOT, "RIKAR_BP")
RP = os.path.join(ROOT, "RIKAR_RP")

def w(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

# --- 0. regenerate v2.0.0 base -------------------------------------------
print("== running build_v2.py ==")
r = subprocess.run([sys.executable, os.path.join(ROOT, "build_v2.py")],
                   cwd=ROOT, capture_output=True, text=True)
print(r.stdout[-1500:])
if r.returncode != 0:
    print(r.stderr); sys.exit(1)

# --- palette (same as build_v2) ------------------------------------------
PALE = (232, 232, 240); PALE_LT = (246, 246, 252); PALE_DK = (198, 198, 214)
PALE_SH = (168, 166, 190); BONE = (240, 236, 228); DARK = (26, 16, 38)
PURPLE = (123, 47, 247); PURPLE_BR = (178, 76, 255); PURPLE_D = (90, 30, 180)
PURPLE_GL = (168, 85, 255); RED = (200, 16, 20); RED_DK = (140, 10, 14)
GOLD = (212, 175, 55); GOLD_DK = (148, 112, 28); SILVER = (200, 210, 225)
SILVER_LT = (238, 242, 250); BLUE = (70, 130, 200); WHITE = (255, 255, 255)
RIB = (138, 128, 165)

def lighten(c, f=0.35):
    return tuple(min(255, int(v + (255 - v) * f)) for v in c)
def darken(c, f=0.35):
    return tuple(max(0, int(v * (1 - f))) for v in c)

def face_rects(uv, size):
    x, y = uv; w_, h_, d = size
    return {
        "top":    (x + d, y, w_, d),
        "bottom": (x + d + w_, y, w_, d),
        "west":   (x, y + d, d, h_),
        "front":  (x + d, y + d, w_, h_),
        "east":   (x + d + w_, y + d, d, h_),
        "back":   (x + 2 * d + w_, y + d, w_, h_),
    }

def fill(d, rect, color):
    x, y, w_, h_ = rect
    x0, y0 = int(round(x)), int(round(y))
    x1, y1 = int(round(x + w_)) - 1, int(round(y + h_)) - 1
    if x1 < x0 or y1 < y0:
        return
    d.rectangle([x0, y0, x1, y1], fill=color)

def vgrad(img, rect, top_color, bot_color):
    x, y, w_, h_ = rect
    for i in range(int(h_)):
        t = i / max(1, int(h_) - 1)
        c = tuple(int(top_color[k] + (bot_color[k] - top_color[k]) * t) for k in range(3))
        img.paste(Image.new("RGB", (int(w_), 1), c), (int(x), int(y) + i))

# --- 1. RIKA detail cubes -------------------------------------------------
# (bone, origin, size, base color, glow?)
NEW_CUBES = [
    # tapered 3-step chin (jaw)
    ("jaw", [-5, 33, -4], [10, 3, 8], PALE_DK, False),
    ("jaw", [-4, 30, -3], [8, 3, 7], PALE_DK, False),
    ("jaw", [-3, 27, -2], [6, 3, 6], PALE_SH, False),
    ("jaw", [-1, 26, -3], [2, 3, 2], DARK, False),
    # cheek spikes + brow horns + mane spikes (head)
    ("head", [-8, 44, -4], [2, 4, 2], PALE_SH, False),
    ("head", [6, 44, -4], [2, 4, 2], PALE_SH, False),
    ("head", [-6, 52, -5], [2, 3, 2], DARK, False),
    ("head", [4, 52, -5], [2, 3, 2], DARK, False),
    ("head", [-4, 48, 7], [2, 4, 1], DARK, False),
    ("head", [2, 48, 7], [2, 4, 1], DARK, False),
    # horn 3rd segments + purple tips
    ("horn_l1", [-8, 64, -2], [2, 4, 2], DARK, False),
    ("horn_l1", [-8, 68, -2], [1, 2, 1], PURPLE, True),
    ("horn_l2", [-5, 63, 0], [2, 4, 2], DARK, False),
    ("horn_l2", [-5, 67, 0], [1, 2, 1], PURPLE, True),
    ("horn_r1", [6, 64, -2], [2, 4, 2], DARK, False),
    ("horn_r1", [6, 68, -2], [1, 2, 1], PURPLE, True),
    ("horn_r2", [3, 63, 0], [2, 4, 2], DARK, False),
    ("horn_r2", [3, 67, 0], [1, 2, 1], PURPLE, True),
    # back ribs + 2nd shoulder spikes + cursed-core glow frame (body)
    ("body", [-8, 36, 4], [16, 2, 1], RIB, False),
    ("body", [-8, 32, 4], [16, 2, 1], RIB, False),
    ("body", [-8, 28, 4], [16, 2, 1], RIB, False),
    ("body", [-12, 44, -2], [2, 5, 2], DARK, False),
    ("body", [10, 44, -2], [2, 5, 2], DARK, False),
    ("body", [-3, 38, -5], [6, 1, 1], PURPLE, True),
    ("body", [-3, 29, -5], [6, 1, 1], PURPLE, True),
    ("body", [-4, 30, -5], [1, 8, 1], PURPLE, True),
    ("body", [3, 30, -5], [1, 8, 1], PURPLE, True),
    # elbow spikes (arms)
    ("arm_l", [-15, 30, -3], [1, 4, 1], DARK, False),
    ("arm_r", [13, 30, -3], [1, 4, 1], DARK, False),
    # claw tip extensions (claws)
    ("claw_l", [-15, 6, -3], [1, 4, 1], DARK, False),
    ("claw_l", [-12, 6, -3], [1, 4, 1], DARK, False),
    ("claw_l", [-9, 6, -3], [1, 4, 1], DARK, False),
    ("claw_r", [7, 6, -3], [1, 4, 1], DARK, False),
    ("claw_r", [10, 6, -3], [1, 4, 1], DARK, False),
    ("claw_r", [13, 6, -3], [1, 4, 1], DARK, False),
    # tail fins + tail taper
    ("tail1", [-7, 14, -2], [1, 6, 4], DARK, False),
    ("tail1", [6, 14, -2], [1, 6, 4], DARK, False),
    ("tail2", [-4, 0, -2], [8, 2, 5], PALE_DK, False),
]

def template_size(size):
    w_, h_, d = size
    return (2 * w_ + 2 * d, d + h_)

# UV packer: free region y=196..256 of the 256x256 atlas
_pack_x, _pack_y, _pack_row_h = 0, 196, 0
def pack_uv(size):
    global _pack_x, _pack_y, _pack_row_h
    tw, th = template_size(size)
    tw, th = int(tw), int(th)
    if _pack_x + tw > 256:
        _pack_x = 0; _pack_y += _pack_row_h; _pack_row_h = 0
    assert _pack_y + th <= 256, f"UV atlas overflow at {_pack_y}+{th}"
    uv = [_pack_x, _pack_y]
    _pack_x += tw
    _pack_row_h = max(_pack_row_h, th)
    return uv

geo_path = os.path.join(RP, "models", "entity", "rika.geo.json")
geo = load(geo_path)
bones = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}
tex = Image.open(os.path.join(RP, "textures", "entity", "rika.png")).convert("RGBA")
glow = Image.open(os.path.join(RP, "textures", "entity", "rika_glow.png")).convert("RGBA")
td = ImageDraw.Draw(tex)
gd = ImageDraw.Draw(glow)
for bone, origin, size, color, is_glow in NEW_CUBES:
    uv = pack_uv(size)
    bones[bone]["cubes"].append({"origin": origin, "size": size, "uv": uv})
    fr = face_rects(uv, size)
    for face, rect in fr.items():
        c = lighten(color) if face == "top" else (darken(color) if face == "bottom" else color)
        fill(td, rect, c + (255,))
        if is_glow:
            fill(gd, rect, PURPLE_GL + (255,))
tex.save(os.path.join(RP, "textures", "entity", "rika.png"))
glow.save(os.path.join(RP, "textures", "entity", "rika_glow.png"))
n_cubes = sum(len(b.get("cubes", [])) for b in geo["minecraft:geometry"][0]["bones"])
w(geo_path, geo)
print(f"rika geo: {len(bones)} bones, {n_cubes} cubes (+{len(NEW_CUBES)} detail)")

# --- 2. KATANA re-rig (bound root bone, no saya, grip-centered) ------------
def kc(origin, size, uv, inflate=0.0):
    c = {"origin": origin, "size": size, "uv": uv}
    if inflate:
        c["inflate"] = inflate
    return c

katana_geo = {
    "format_version": "1.21.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika.katana",
            "texture_width": 64, "texture_height": 64,
            "visible_bounds_width": 2, "visible_bounds_height": 3,
            "visible_bounds_offset": [0, 0.5, 0]
        },
        "bones": [
            {"name": "katana",
             "binding": "q.item_slot_to_bone_name(context.item_slot)",
             "pivot": [0, 0, 0], "cubes": []},
            {"name": "hilt", "parent": "katana", "pivot": [0, 0, 0], "cubes": [
                kc([-1, -10, -1], [2, 10, 2], [0, 0]),        # grip (12 with pommel)
                kc([-1, -12, -1], [2, 2, 2], [16, 0]),        # pommel cap
                kc([-1, -8, -1], [2, 1, 2], [16, 6], 0.15),   # wrap bands
                kc([-1, -4, -1], [2, 1, 2], [16, 10], 0.15),
            ]},
            {"name": "guard", "parent": "katana", "pivot": [0, 0, 0], "cubes": [
                kc([-2.5, 0, -2.5], [5, 1, 5], [24, 0]),       # gold guard 5x5
                kc([-2, 1, -2], [4, 1, 4], [24, 8], 0.2),     # gold rim
            ]},
            {"name": "blade", "parent": "katana", "pivot": [0, 1, 0], "cubes": [
                kc([-1, 1, -1], [2, 24, 2], [0, 20]),          # blade 24
                kc([-0.5, 25, -0.5], [1, 3, 1], [16, 14]),     # tip (blade total 28)
                kc([0.5, 1, -1], [1, 24, 2], [24, 16]),        # hamon edge
            ]},
        ]
    }]
}
w(os.path.join(RP, "models", "item", "katana_rika.geo.json"), katana_geo)
print("katana geo: bound root bone, grip-centered, no saya")

# --- katana 3D texture 64x64 (new UV layout) ------------------------------
k = Image.new("RGB", (64, 64), (0, 0, 0))
kd = ImageDraw.Draw(k)
fr = face_rects([0, 20], [2, 24, 2])
for rect in fr.values():
    vgrad(k, rect, SILVER_LT, SILVER)
kd.rectangle([2, 20, 3, 45], fill=BLUE)       # spine
kd.rectangle([6, 20, 7, 45], fill=WHITE)      # cutting edge
fr = face_rects([0, 0], [2, 10, 2])
for rect in fr.values():
    fill(kd, rect, RED)
for yy in range(0, 12, 3):
    kd.line([0, yy, 8, yy + 2], fill=RED_DK, width=1)
for rect in face_rects([16, 0], [2, 2, 2]).values():
    fill(kd, rect, GOLD_DK)
for uv in ([16, 6], [16, 10]):
    for rect in face_rects(uv, [2, 1, 2]).values():
        fill(kd, rect, RED_DK)
fr = face_rects([24, 0], [5, 1, 5])
for rect in fr.values():
    fill(kd, rect, GOLD)
kd.rectangle([24, 0, 43, 0], fill=GOLD_DK)
for rect in face_rects([24, 8], [4, 1, 4]).values():
    fill(kd, rect, GOLD)
for rect in face_rects([16, 14], [1, 3, 1]).values():
    fill(kd, rect, WHITE)
for rect in face_rects([24, 16], [1, 24, 2]).values():
    fill(kd, rect, WHITE)
k.save(os.path.join(RP, "textures", "katana_rika.png"))
print("katana 3D texture repainted")

# --- katana hold animations (wiki example positions, sword-adapted) -------
kat_anim = {
    "format_version": "1.10.0",
    "animations": {
        "animation.rika.katana.hold_first_person": {
            "loop": True,
            "bones": {"katana": {
                "rotation": [15, 0, -25],
                "position": [0, 14.5, 2.4],
                "scale": 0.9
            }}
        },
        "animation.rika.katana.hold_third_person": {
            "loop": True,
            "bones": {"katana": {
                "rotation": [-20, -10, 0],
                "position": [0, 19, -4],
                "scale": 0.65
            }}
        }
    }
}
w(os.path.join(RP, "animations", "katana.animation.json"), kat_anim)

# --- attachable: animations + scripts + enchanted material ----------------
attachable = {
    "format_version": "1.10.0",
    "minecraft:attachable": {
        "description": {
            "identifier": "rika:katana_rika",
            "materials": {
                "default": "entity_alphatest",
                "enchanted": "entity_alphatest_glint"
            },
            "textures": {"default": "textures/katana_rika"},
            "geometry": {"default": "geometry.rika.katana"},
            "animations": {
                "hold_first_person": "animation.rika.katana.hold_first_person",
                "hold_third_person": "animation.rika.katana.hold_third_person"
            },
            "scripts": {
                "animate": [
                    {"hold_first_person": "context.is_first_person == 1.0"},
                    {"hold_third_person": "context.is_first_person == 0.0"}
                ]
            },
            "render_controllers": ["controller.render.item_default"]
        }
    }
}
w(os.path.join(RP, "attachables", "katana_rika.json"), attachable)

# --- RP katana item: neutral render offsets (animations do the posing) ----
rp_katana_item = {
    "format_version": "1.10.0",
    "minecraft:item": {
        "description": {"identifier": "rika:katana_rika"},
        "components": {
            "minecraft:icon": "rika_katana",
            "minecraft:render_offsets": {
                "main_hand": {
                    "first_person": {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]},
                    "third_person": {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]}
                },
                "off_hand": {
                    "first_person": {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]},
                    "third_person": {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]}
                }
            }
        }
    }
}
w(os.path.join(RP, "items", "katana_rika.json"), rp_katana_item)
print("katana attachable + hold animations + neutral offsets done")

# --- 3. SCRIPT PANEL (scripts/main.js) ------------------------------------
SCRIPT_UUID = "586ef01a-ec66-4146-a28d-bc8d72880fc1"
os.makedirs(os.path.join(BP, "scripts"), exist_ok=True)
MAIN_JS = r'''// RIKAR 0neajx v2.1.0 — Painel de controle da Rika (Scripting API ESTÁVEL)
// @minecraft/server 2.10.0 + @minecraft/server-ui 2.2.0 (estáveis desde a
// 1.26.50 — NÃO precisa de Beta APIs). O painel abre quando o jogador USA a
// Cabeça da Rika (botão direito no PC, toque longo no celular). Pode abrir
// quantas vezes quiser, infinito — só a INVOCAÇÃO tem 20 s de recarga.
// As ações rodam via /function rika/... e eventos da entidade (cheats ON).
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const HEAD_ID = "rika:cabeca_rika";
const RIKA_TYPE = "rika:rika";
const SUMMON_COOLDOWN_MS = 20000;

const state = new Map(); // playerId -> { giant, rage, follow, lastSummon }
function st(player) {
    let s = state.get(player.id);
    if (!s) {
        s = { giant: false, rage: false, follow: true, lastSummon: 0 };
        state.set(player.id, s);
    }
    return s;
}

function aliveCount(player) {
    try {
        return player.dimension.getEntities({ type: RIKA_TYPE }).length;
    } catch {
        return 0;
    }
}

function run(player, cmd) {
    player.runCommandAsync(cmd).catch(() => {
        player.sendMessage("§cNão consegui rodar o comando. Liga os cheats (trapacas) nas configurações do mundo e tenta de novo.");
    });
}

function openPanel(player) {
    const s = st(player);
    const alive = aliveCount(player) > 0;
    const body = [
        alive ? "§a● Rika invocada e te protegendo." : "§7○ Rika não invocada.",
        "Modo Gigante: " + (s.giant ? "§aLIGADO" : "§7desligado"),
        "Modo Fúria: " + (s.rage ? "§cLIGADO" : "§7desligado"),
        "Seguir você: " + (s.follow ? "§aSIM" : "§7não — ficando parada"),
        "",
        "Abre quantas vezes quiser — o painel não tem recarga.",
        "Só a invocação tem 20 s de recarga."
    ].join("\n");
    const form = new ActionFormData()
        .title("§5◆ PAINEL DA RIKA ◆")
        .body(body);
    form.button(alive ? "§cDespedir a Rika" : "§5Invocar a Rika");
    form.button(s.follow ? "Rika: FICAR parada" : "Rika: SEGUIR você");
    form.button("§bVoar comigo (montar na Rika)");
    form.button(s.giant ? "Modo Gigante: DESLIGAR" : "Modo Gigante: LIGAR (2.5x)");
    form.button(s.rage ? "Modo Fúria: DESLIGAR" : "Modo Fúria: LIGAR (dano 200)");
    form.button("§dCurar (+20 corações)");
    form.button("§dGrito da Rika");
    form.button("§7Fechar");
    form.show(player).then((res) => {
        if (!res || res.canceled || res.selection === undefined) return;
        handleChoice(player, res.selection);
    }).catch(() => {});
}

function handleChoice(player, sel) {
    const s = st(player);
    const alive = aliveCount(player) > 0;
    switch (sel) {
        case 0: // invocar / despedir
            if (alive) {
                run(player, "function rika/despedir");
            } else {
                const now = Date.now();
                const left = Math.ceil((SUMMON_COOLDOWN_MS - (now - s.lastSummon)) / 1000);
                if (now - s.lastSummon < SUMMON_COOLDOWN_MS) {
                    player.sendMessage("§eA invocação recarrega em " + left + " s. O painel pode abrir de novo quando quiser.");
                    break;
                }
                s.lastSummon = now;
                run(player, "function rika/invocar");
            }
            break;
        case 1: // seguir / ficar
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            s.follow = !s.follow;
            run(player, s.follow ? "function rika/seguir" : "function rika/ficar");
            break;
        case 2: // voar comigo
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            run(player, "function rika/voar");
            break;
        case 3: // gigante on/off
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            s.giant = !s.giant;
            run(player, s.giant ? "function rika/gigante" : "event entity @e[type=rika:rika,c=1] rika:ungiant");
            break;
        case 4: // fúria on/off
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            s.rage = !s.rage;
            run(player, s.rage ? "function rika/furia" : "event entity @e[type=rika:rika,c=1] rika:unrage");
            break;
        case 5:
            run(player, "function rika/curar");
            break;
        case 6:
            run(player, "function rika/grito");
            break;
        case 7:
            return;
    }
    // volta ao painel com o estado atualizado (menos ao fechar)
    system.runTimeout(() => openPanel(player), 10);
}

world.afterEvents.itemUse.subscribe((event) => {
    const player = event.source;
    if (!player || !event.itemStack || event.itemStack.typeId !== HEAD_ID) return;
    system.run(() => openPanel(player));
});
'''
with open(os.path.join(BP, "scripts", "main.js"), "w", encoding="utf-8") as f:
    f.write(MAIN_JS)
print("scripts/main.js done")

# --- 4. BP manifest: script module + stable deps, version 2.1.0 -----------
bp_m = load(os.path.join(BP, "manifest.json"))
bp_m["header"]["version"] = [2, 1, 0]
bp_m["header"]["description"] = bp_m["header"]["description"].replace("v2.0.0", "v2.1.0")
for mod in bp_m["modules"]:
    mod["version"] = [2, 1, 0]
bp_m["modules"].append({
    "type": "script",
    "language": "javascript",
    "uuid": SCRIPT_UUID,
    "version": [2, 1, 0],
    "entry": "scripts/main.js"
})
for dep in bp_m.get("dependencies", []):
    dep["version"] = [2, 1, 0]
bp_m["dependencies"].append({"module_name": "@minecraft/server", "version": "2.10.0"})
bp_m["dependencies"].append({"module_name": "@minecraft/server-ui", "version": "2.2.0"})
w(os.path.join(BP, "manifest.json"), bp_m)

rp_m = load(os.path.join(RP, "manifest.json"))
rp_m["header"]["version"] = [2, 1, 0]
rp_m["header"]["description"] = rp_m["header"]["description"].replace("v2.0.0", "v2.1.0")
for mod in rp_m["modules"]:
    mod["version"] = [2, 1, 0]
for dep in rp_m.get("dependencies", []):
    dep["version"] = [2, 1, 0]
w(os.path.join(RP, "manifest.json"), rp_m)
print("manifests -> 2.1.0 + script module")

# --- 5. Head item: remote control only (no entity_placer, no cooldown) -----
head_path = os.path.join(BP, "items", "cabeca_rika.json")
head = load(head_path)
comps = head["minecraft:item"]["components"]
comps.pop("minecraft:entity_placer", None)
comps.pop("minecraft:cooldown", None)
comps["minecraft:hand_equipped"] = True
w(head_path, head)
print("head item: entity_placer + cooldown removed (panel opens on use, unlimited)")

# --- 6. Entity: stay group + stay/follow/ungiant/unrage events -------------
ent_path = os.path.join(BP, "entities", "rika.json")
ent = load(ent_path)
e = ent["minecraft:entity"]
e["component_groups"]["rika:stay"] = {"minecraft:movement": {"value": 0}}
e["events"]["rika:stay"] = {"add": {"component_groups": ["rika:stay"]}}
e["events"]["rika:follow"] = {"remove": {"component_groups": ["rika:stay"]}}
e["events"]["rika:ungiant"] = {"remove": {"component_groups": ["rika:giant"]}}
e["events"]["rika:unrage"] = {"remove": {"component_groups": ["rika:rage"]}}
e["events"]["rika:on_summon"] = {
    "queue_command": {
        "command": "/tellraw @a {\"rawtext\":[{\"text\":\"§5§lRIKA §r§fdespertou! Usa a Cabeça da Rika para abrir o painel.\"}]}",
        "target": "self"
    }
}
w(ent_path, ent)
print("entity: stay group + stay/follow/ungiant/unrage events")

# --- 7. Functions: seguir / ficar / voar + updated texts --------------------
F = os.path.join(BP, "functions", "rika")
def fn(name, text):
    with open(os.path.join(F, name), "w", encoding="utf-8") as f:
        f.write(text)

fn("seguir.mcfunction",
"""# RIKAR 0neajx v2.1.0 — Rika volta a te seguir
event entity @e[type=rika:rika,c=1] rika:follow
playsound mob.ghast.moan @s ~ ~ ~ 1 1
tellraw @s {"rawtext":[{"text":"§5Rika §fvai te seguir de novo."}]}
""")
fn("ficar.mcfunction",
"""# RIKAR 0neajx v2.1.0 — Rika fica parada onde está (não te segue)
event entity @e[type=rika:rika,c=1] rika:stay
playsound mob.ghast.moan @s ~ ~ ~ 1 1
tellraw @s {"rawtext":[{"text":"§5Rika §fvai ficar parada aqui."}]}
""")
fn("voar.mcfunction",
"""# RIKAR 0neajx v2.1.0 — você monta na Rika e ela te carrega voando
ride @s start_riding @e[type=rika:rika,c=1]
playsound mob.enderdragon.flap @s ~ ~ ~ 1 1
tellraw @s {"rawtext":[{"text":"§5Você montou na Rika! §fEla te carrega voando. Para descer, pula / usa o botão de desmontar."}]}
""")

def patch_text(path, old, new):
    p = os.path.join(F, path)
    t = open(p, encoding="utf-8").read()
    if old not in t:
        print(f"  WARN: pattern not found in {path}: {old[:60]}")
    open(p, "w", encoding="utf-8").write(t.replace(old, new))

patch_text("dar_itens.mcfunction",
           "Usa a cabeça no chão para invocar a Rika.",
           "Usa a cabeça (botão direito / toque longo) para abrir o Painel da Rika.")
patch_text("dar_itens.mcfunction", "v2.0.0", "v2.1.0")
patch_text("invocar.mcfunction",
           "Controle dela: /function rika/painel",
           "Controle dela: usa a Cabeça da Rika para abrir o painel.")
patch_text("invocar.mcfunction", "v2.0.0", "v2.1.0")
for f in ("despedir", "curar", "furia", "gigante", "normal", "grito"):
    patch_text(f + ".mcfunction", "v2.0.0", "v2.1.0")
# painel.mcfunction becomes the TEXT fallback (the real panel is the script form)
with open(os.path.join(F, "painel.mcfunction"), "w", encoding="utf-8") as f:
    f.write("""# RIKAR 0neajx v2.1.0 — painel de TEXTO (reserva). O painel DE VERDADE é o
# formulário do script: usa a Cabeça da Rika (botão direito / toque longo).
titleraw @a actionbar {"rawtext":[{"text":"§5§l◆ RIKA ◆ §r§f— Painel de verdade: usa a Cabeça da Rika (botão direito / toque longo). Isso aqui é só a lista de comandos."}]}
tellraw @a {"rawtext":[{"text":"§5§l◆ ─────── PAINEL DA RIKA ─────── ◆"}]}
tellraw @a {"rawtext":[{"text":"§d★ O PAINEL DE VERDADE"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Cabeça da Rika na mão + §5botão direito / toque longo §f= abre o painel com botões"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Pode abrir §5quantas vezes quiser§f — só a invocação tem 20 s de recarga"}]}
tellraw @a {"rawtext":[{"text":"§d★ COMANDOS (se preferir digitar)"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/invocar §7— invoca a Rika"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/despedir §7— Rika volta para a sombra"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/seguir §7— ela te segue  ●  /function rika/ficar §7— ela fica parada"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/voar §7— montar nela e voar"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/curar §7— +20 corações por 10 min"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/furia §7— Modo Fúria (dano 200)"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/gigante §7— Modo Gigante (2.5x)"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/grito §7— o grito da Rika"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/normal §7— volta ao normal"}]}
tellraw @a {"rawtext":[{"text":"§d★ DOMAR"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Domar: usa a §5Katana da Rika §fnela"}]}
tellraw @a {"rawtext":[{"text":"§5§l◆ ───────────────────────── ◆"}]}
""")
print("functions seguir/ficar/voar + texts done")

# --- 8. README / CHANGELOG -> 2.1.0 -----------------------------------------
readme_p = os.path.join(ROOT, "README.md")
readme = open(readme_p, encoding="utf-8").read()
readme = readme.replace("v2.0.0", "v2.1.0")
readme = readme.replace(
    'Feito para **Minecraft Bedrock 26.70** (Deep Freeze). Não precisa de\n"Holiday Creator Features". Cheats precisam estar ligados para usar as funções.',
    'Feito para **Minecraft Bedrock 26.70** (Deep Freeze). O painel usa a\nScripting API **estável** (@minecraft/server 2.10.0 + @minecraft/server-ui\n2.2.0) — **não precisa de Beta APIs**. Cheats precisam estar ligados para\nas funções e para os botões do painel funcionarem.')
readme = readme.replace(
    "- **Cabeça da Rika** — usa no chão para invocar a Rika (recarga 20 s).",
    "- **Cabeça da Rika (controle remoto)** — botão direito no PC / toque longo\n  no celular abre o **Painel da Rika de verdade** (formulário com botões):\n  Invocar, Despedir, Seguir/Ficar, Voar comigo, Modo Gigante, Modo Fúria,\n  Curar, Grito. Abre **quantas vezes quiser** — só a invocação tem 20 s\n  de recarga, e o item nunca é consumido.")
readme = readme.replace(
    "- **Invocar:** cabeça na mão + usar no chão.",
    "- **Abrir o painel:** cabeça na mão + botão direito (toque longo no celular).\n- **Invocar:** botão \"Invocar a Rika\" no painel (ou /function rika/invocar).")
readme = readme.replace(
    "- **Domar:** usa a Katana da Rika nela. Domada, interage nela para montar e voar.",
    "- **Domar:** usa a Katana da Rika nela. Domada, interage nela para montar e voar.\n- **Katana na mão:** a katana 3D agora usa o sistema de attachable com\n  binding + animações de segurar (1ª e 3ª pessoa) — antes ela não era\n  presa ao osso da mão e sumia da tela. A saya não aparece na mão: a\n  katana é segurada desembainhada, como no combate.")
readme = readme.replace(
    "- `RIKAR_BP/` — comportamento (entidade, itens, receitas, funções)",
    "- `RIKAR_BP/` — comportamento (entidade, itens, receitas, funções,\n  `scripts/main.js` — o painel de verdade, Scripting API estável)")
readme = readme.replace(
    "- **Visual v2.0.0** — modelo refeito com mais detalhe",
    "- **Visual v2.1.0** — modelo com ~93 cubos (era 55): queixo em 3 degraus,\n  costelas nas costas, espinhos nas bochechas/ombros/cotovelos, 3º segmento\n  de chifre com ponta roxa, moldura brilhante no núcleo do peito, garras\n  com ponta estendida, barbatanas na cauda. O Minecraft é voxel por\n  natureza (não existem curvas lisas) — o detalhe vem de muitos cubos\n  pequenos + sombreamento.")
readme = readme.replace(
    "- `RIKAR-0neajx-v2.0.0.mcaddon` — versão atual.",
    "- `RIKAR-0neajx-v2.1.0.mcaddon` — versão atual.")
open(readme_p, "w", encoding="utf-8").write(readme)

v21_entry = """# CHANGELOG — RIKAR 0neajx

## v2.1.0 — 2026-12-12
Corrige os 3 problemas que o Jean achou testando no celular:
- **PROBLEMA 1 — modelo "quadrado e feio":** Rika de 55 → **~93 cubos** —
  queixo em 3 degraus, costelas nas costas, espinhos nas bochechas, ombros
  e cotovelos, 3º segmento de chifre com ponta roxa brilhante, moldura
  brilhante no núcleo do peito, pontas de garra estendidas, barbatanas na
  cauda. Honesto: o Minecraft Bedrock é voxel (não tem curva lisa) — o
  detalhe vem de muitos cubos pequenos + sombreamento por face.
- **PROBLEMA 2 — katana sumia na mão:** a causa era o attachable sem
  binding e sem animações de segurar — o modelo nunca era preso ao osso
  da mão e flutuava na origem da entidade (invisível em 1ª pessoa).
  Correção pelo método 2 da doc oficial (model binding): osso raiz
  "katana" com binding `q.item_slot_to_bone_name(context.item_slot)`,
  animações `hold_first_person` / `hold_third_person` (posições do exemplo
  oficial do wiki), `scripts.animate` por `is_first_person`, offsets
  neutros, geometria recentrada no punho (lâmina +Y, cabo -Y). A saya
  saiu do modelo segurado (katana desembainhada no combate).
- **PROBLEMA 3 — painel de verdade:** agora existe de fato — Scripting API
  estável (@minecraft/server 2.10.0 + @minecraft/server-ui 2.2.0, sem
  Beta APIs): `scripts/main.js` abre um formulário `ActionFormData` ao
  usar a Cabeça da Rika, com botões Invocar, Despedir, Seguir/Ficar,
  Voar comigo, Modo Gigante (liga/desliga), Modo Fúria (liga/desliga),
  Curar, Grito. Abre quantas vezes quiser; só a invocação tem 20 s de
  recarga; o item nunca é consumido (sem `entity_placer`, sem `cooldown`).
  Novos eventos `rika:stay` / `rika:follow` / `rika:ungiant` /
  `rika:unrage` e funções `rika/seguir`, `rika/ficar`, `rika/voar`.
  O `/function rika/painel` virou só a lista de comandos em texto.
- Manifestos em **2.1.0** (UUIDs mantidos; novo UUID só pro módulo script).

"""
old_changelog = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
idx = old_changelog.find("## v2.0.0")
rest = old_changelog[idx:] if idx != -1 else old_changelog
with open(os.path.join(ROOT, "CHANGELOG.md"), "w", encoding="utf-8") as f:
    f.write(v21_entry + rest)

# --- 9. delete stale .mcaddon files (only v2.1.0 will be built by validate.py)
for old in ("RIKAR-0neajx-v1.0.1.mcaddon", "RIKAR-0neajx-v2.0.0.mcaddon"):
    p = os.path.join(ROOT, old)
    if os.path.exists(p):
        os.remove(p)
        print("removed stale", old)
print("build_v21 done")
