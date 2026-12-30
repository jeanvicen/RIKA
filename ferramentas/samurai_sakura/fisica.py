"""Fisica de corda para corpos compridos, calculada no proprio aparelho a cada quadro.
Cada no do corpo e puxado pelo da frente e guarda o seu lugar no mundo: ao andar, o corpo segue por onde a cabeca passou;
ao virar, dobra gomo por gomo; ao subir, cada pedaco sobe quando chega a sua vez. Parado, fica como estava."""
def corda(nos, passo, escala="q.property('njsakura:escala')", torce=42, sobe=34, solta=16):
    """nos: quantos; passo: tamanho de um no em blocos com escala 1 -> lista de contas (pre_animation)
    saem v.cg1..n (giro), v.ci1..n (inclinacao), v.cr1..n (rolar na curva), v.cvira (o quanto esta virando), v.cbate (mola vertical)"""
    l = ["v.dt = math.min(q.delta_time, 0.1);", "v.px = q.position(0);", "v.py = q.position(1);", "v.pz = q.position(2);", "v.b = q.body_y_rotation;", f"v.passo = {passo:.3f} * {escala};", f"v.sol = math.min(1, v.dt * {solta});"]
    # acabou de nascer ou foi teleportada: a corda comeca esticada para tras
    l += ["v.novo = !(v.cpronta ?? 0) || math.abs(v.px - v.cx0) + math.abs(v.pz - v.cz0) + math.abs(v.py - v.cy0) > 12;"]
    l += ["v.vy = (v.cpronta ?? 0) && !v.novo && v.dt > 0 ? math.clamp((v.py - v.cy0) / v.dt, -14, 14) : 0;"]
    l += ["v.cx0 = v.px;", "v.cy0 = v.py;", "v.cz0 = v.pz;"]
    for k in range(1, nos + 1): l += [f"v.cx{k} = v.novo ? v.px + math.sin(v.b) * v.passo * {k} : v.cx{k};", f"v.cy{k} = v.novo ? v.py : v.cy{k};", f"v.cz{k} = v.novo ? v.pz - math.cos(v.b) * v.passo * {k} : v.cz{k};", *([f"v.cg{k} = 0;", f"v.ci{k} = 0;"] if False else [f"v.cg{k} = v.novo ? 0 : v.cg{k};", f"v.ci{k} = v.novo ? 0 : v.ci{k};"])]
    l += ["v.ga = v.b;", "v.ia = 0;"]
    for k in range(1, nos + 1):
        j = k - 1
        l += [f"v.dx = v.cx{k} - v.cx{j};", f"v.dy = v.cy{k} - v.cy{j};", f"v.dz = v.cz{k} - v.cz{j};",
              "v.g = math.atan2(v.dx, -v.dz) - v.ga;", "v.g = v.g - 360 * math.floor((v.g + 180) / 360);", f"v.g = math.clamp(v.g, -{torce}, {torce});",
              f"v.i = math.clamp(math.atan2(v.dy, math.sqrt(v.dx * v.dx + v.dz * v.dz) + 0.01) - v.ia, -{sobe}, {sobe});",
              "v.ga = v.ga + v.g;", "v.ia = v.ia + v.i;",
              f"v.cx{k} = v.cx{j} + math.sin(v.ga) * math.cos(v.ia) * v.passo;", f"v.cy{k} = v.cy{j} + math.sin(v.ia) * v.passo;", f"v.cz{k} = v.cz{j} - math.cos(v.ga) * math.cos(v.ia) * v.passo;",
              f"v.cg{k} = v.cg{k} + (v.g - v.cg{k}) * v.sol;", f"v.ci{k} = v.ci{k} + (v.i - v.ci{k}) * v.sol;"]
    # a cabeca olha para dentro da curva antes do corpo, e o tronco tem mola quando sobe ou cai
    l += ["v.cb = v.novo ? v.b : v.cb;", "v.g = v.b - v.cb;", "v.g = v.g - 360 * math.floor((v.g + 180) / 360);", "v.cb = v.cb + v.g * math.min(1, v.dt * 3.2);", "v.cvira = (v.cvira ?? 0) + (math.clamp(v.g, -60, 60) - (v.cvira ?? 0)) * math.min(1, v.dt * 8);",
          "v.cmv = ((v.cmv ?? 0) + (v.vy * 1.5 - (v.cbate ?? 0)) * v.dt * 60) * (1 - math.min(1, v.dt * 5));", "v.cbate = math.clamp((v.cbate ?? 0) + v.cmv * v.dt, -9, 9);", "v.cpronta = 1;"]
    return l
