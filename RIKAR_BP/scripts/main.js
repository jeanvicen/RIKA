// RIKAR 0neajx v3.0.0 — painel e poderes da Rika
// Minecraft Bedrock 26.51+ (Play Store 26.70). Script estável, sem Beta APIs.
import { world, system, EntityDamageCause } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const HEAD = "rika:cabeca_rika";
const RIKA = "rika:rika";
const PROTECTED = new Set();
const FORM_OPEN = new Set();
const RESTORE = [];

const HARD = new Set([
    "minecraft:bedrock",
    "minecraft:barrier",
    "minecraft:command_block",
    "minecraft:chain_command_block",
    "minecraft:repeating_command_block",
    "minecraft:structure_block",
    "minecraft:jigsaw",
    "minecraft:end_portal",
    "minecraft:end_portal_frame",
    "minecraft:allow",
    "minecraft:deny",
    "minecraft:border_block",
]);

const ZOMBIES = new Set([
    "minecraft:zombie",
    "minecraft:husk",
    "minecraft:drowned",
    "minecraft:zombie_villager",
    "minecraft:zombie_villager_v2",
    "minecraft:zombie_pigman",
    "minecraft:zombified_piglin",
]);

function num(entity, key, fallback) {
    try {
        const v = entity.getDynamicProperty(key);
        return typeof v === "number" ? v : fallback;
    } catch {
        return fallback;
    }
}

function str(entity, key, fallback) {
    try {
        const v = entity.getDynamicProperty(key);
        return typeof v === "string" ? v : fallback;
    } catch {
        return fallback;
    }
}

function setProp(entity, key, value) {
    try {
        entity.setDynamicProperty(key, value);
    } catch {
        /* ignore */
    }
}

function findRika(player) {
    let list = [];
    try {
        list = player.dimension.getEntities({ type: RIKA });
    } catch {
        return undefined;
    }
    for (const e of list) {
        if (!e.isValid) continue;
        if (str(e, "rika:owner", "") === player.id) return e;
    }
    for (const e of list) {
        try {
            const tame = e.getComponent("minecraft:tameable");
            if (tame && tame.tamedToPlayerId === player.id) return e;
        } catch {
            /* ignore */
        }
    }
    return undefined;
}

function playersById(id) {
    for (const p of world.getPlayers()) {
        if (p.id === id) return p;
    }
    return undefined;
}

function sound(dim, id, loc, pitch) {
    try {
        dim.playSound(id, loc, { volume: 1, pitch: pitch || 1 });
    } catch {
        /* ignore */
    }
}

function burst(dim, loc) {
    try {
        dim.spawnParticle("rika:cursed_burst", loc);
        dim.spawnParticle("rika:cursed_flame", loc);
    } catch {
        /* ignore */
    }
}

function say(player, text) {
    try {
        player.sendMessage(text);
        player.onScreenDisplay.setActionBar(text);
    } catch {
        /* ignore */
    }
}

function title(player, main, sub) {
    try {
        player.onScreenDisplay.setTitle(main, {
            subtitle: sub || "",
            fadeInDuration: 4,
            stayDuration: 36,
            fadeOutDuration: 8,
        });
    } catch {
        /* ignore */
    }
}

function scream(dim, loc) {
    sound(dim, "mob.ghast.scream", loc, 0.55);
    sound(dim, "mob.enderdragon.growl", loc, 0.7);
    sound(dim, "mob.warden.roar", loc, 0.85);
    sound(dim, "mob.warden.sonic_boom", loc, 0.8);
    burst(dim, loc);
}

function bind(rika, player) {
    setProp(rika, "rika:owner", player.id);
    setProp(rika, "rika:mode", "guard");
    setProp(rika, "rika:born", system.currentTick);
    try {
        rika.nameTag = "Rika";
    } catch {
        /* ignore */
    }
    try {
        const tame = rika.getComponent("minecraft:tameable");
        if (tame && !tame.isTamed) tame.tame(player);
    } catch {
        /* ignore */
    }
    try {
        rika.triggerEvent("rika:on_tame");
    } catch {
        /* ignore */
    }
}

function summon(player) {
    const loc = player.location;
    let rika;
    try {
        rika = player.dimension.spawnEntity(RIKA, { x: loc.x, y: loc.y, z: loc.z });
    } catch {
        say(player, "§cNão consegui invocar aqui. Tenta num lugar aberto.");
        return;
    }
    bind(rika, player);
    setProp(player, "rika:dismissed", 0);
    setProp(player, "rika:respawn", 0);
    scream(player.dimension, loc);
    sound(player.dimension, "mob.warden.emerge", loc, 0.6);
    burst(player.dimension, { x: loc.x, y: loc.y + 0.2, z: loc.z });
    title(player, "§5RIKA", "§fsaindo da sombra");
    say(player, "§5Rika §fse puxou para fora do chão. Ela te protege enquanto estiver aqui.");
}

function modeOf(rika) {
    return str(rika, "rika:mode", "guard");
}

function setMode(player, rika, mode) {
    setProp(rika, "rika:mode", mode);
    const off = mode === "giant" ? "rika:ungiant" : mode === "rage" ? "rika:unrage" : "rika:normal";
    try {
        if (mode !== "giant") rika.triggerEvent("rika:ungiant");
        if (mode !== "rage") rika.triggerEvent("rika:unrage");
    } catch {
        /* ignore */
    }
    try {
        if (mode === "giant") rika.triggerEvent("rika:giant");
        if (mode === "rage") {
            rika.triggerEvent("rika:rage");
            setProp(rika, "rika:wave", 2);
        } else if (mode !== "rage") {
            setProp(rika, "rika:wave", -1);
        }
    } catch {
        /* ignore */
    }
    if (mode !== "flight" && mode !== "giant") {
        try {
            rika.getComponent("minecraft:rideable")?.ejectRiders();
        } catch {
            /* ignore */
        }
    }
    if (off) {
        /* mode events already applied */
    }
}

function mount(player, rika) {
    try {
        const ride = rika.getComponent("minecraft:rideable");
        const riding = player.getComponent("minecraft:riding");
        if (riding && riding.entityRidingOn && riding.entityRidingOn.id === rika.id) return;
        ride?.addRider(player);
    } catch {
        /* ignore */
    }
}

function canBreak(id) {
    if (!id || id === "minecraft:air") return false;
    if (id.includes("water") || id.includes("lava")) return false;
    if (HARD.has(id)) return false;
    if (id.startsWith("minecraft:light_block")) return false;
    return true;
}

function breakBlock(dim, x, y, z, safe) {
    if (safe) {
        const dx = x - safe.x;
        const dy = y - safe.y;
        const dz = z - safe.z;
        if (dx * dx + dy * dy + dz * dz < 16) return;
    }
    try {
        const b = dim.getBlock({ x, y, z });
        if (!b || !canBreak(b.typeId)) return;
        b.setType("minecraft:air");
    } catch {
        /* ignore */
    }
}

function ring(dim, cx, cy, cz, radius, safe) {
    const step = Math.max(2, Math.floor(radius / 6));
    const steps = Math.max(8, Math.floor((Math.PI * 2 * radius) / step));
    for (let i = 0; i < steps; i++) {
        const a = (i / steps) * Math.PI * 2;
        const x = Math.floor(cx + Math.cos(a) * radius);
        const z = Math.floor(cz + Math.sin(a) * radius);
        for (let dy = -1; dy <= 2; dy++) breakBlock(dim, x, cy + dy, z, safe);
    }
}

function disk(dim, cx, cy, cz, radius, safe) {
    const r = Math.floor(radius);
    for (let dx = -r; dx <= r; dx++) {
        for (let dz = -r; dz <= r; dz++) {
            if (dx * dx + dz * dz > r * r) continue;
            for (let dy = -1; dy <= 2; dy++) breakBlock(dim, cx + dx, cy + dy, cz + dz, safe);
        }
    }
}

function shadowHole(dim, x, y, z) {
    const saved = [];
    const ix = Math.floor(x);
    const iy = Math.floor(y) - 1;
    const iz = Math.floor(z);
    for (let dx = -2; dx <= 2; dx++) {
        for (let dz = -2; dz <= 2; dz++) {
            if (dx * dx + dz * dz > 5) continue;
            try {
                const b = dim.getBlock({ x: ix + dx, y: iy, z: iz + dz });
                if (!b || !canBreak(b.typeId)) continue;
                saved.push({ x: ix + dx, y: iy, z: iz + dz, id: b.typeId });
                b.setType("minecraft:sculk");
            } catch {
                /* ignore */
            }
        }
    }
    RESTORE.push({ tick: system.currentTick + 70, dim, saved });
    try {
        dim.spawnParticle("minecraft:portal_directional", { x, y, z });
        dim.spawnParticle("minecraft:obsidian_glow_dust_particle", { x, y: y + 0.4, z });
    } catch {
        /* ignore */
    }
}

function healOwner(player) {
    try {
        player.addEffect("health_boost", 12000, { amplifier: 9, showParticles: true });
    } catch {
        try {
            player.addEffect("absorption", 12000, { amplifier: 9, showParticles: true });
        } catch {
            /* ignore */
        }
    }
    try {
        player.addEffect("regeneration", 200, { amplifier: 2, showParticles: true });
        player.addEffect("absorption", 12000, { amplifier: 4, showParticles: false });
    } catch {
        /* ignore */
    }
    const hp = player.getComponent("minecraft:health");
    if (hp) {
        try {
            hp.setCurrentValue(hp.effectiveMax);
        } catch {
            /* ignore */
        }
    }
}

function markScream(rika) {
    try {
        rika.triggerEvent("rika:anim_scream");
    } catch {
        /* ignore */
    }
    system.runTimeout(() => {
        if (!rika.isValid) return;
        try {
            rika.triggerEvent("rika:anim_clear");
        } catch {
            /* ignore */
        }
    }, 40);
}

function openPanel(player) {
    if (!player || !player.isValid) return;
    if (FORM_OPEN.has(player.id)) return;
    FORM_OPEN.add(player.id);
    const rika = findRika(player);
    const alive = !!(rika && rika.isValid);
    const mode = alive ? modeOf(rika) : "nenhum";
    const respawn = num(player, "rika:respawn", 0);
    const left = respawn > system.currentTick ? Math.ceil((respawn - system.currentTick) / 20) : 0;
    const lines = [
        alive ? "§a● Rika está no mundo, te seguindo." : "§7○ Rika não está invocada.",
        left ? "§eEla volta sozinha em " + left + " s." : "",
        "Modo: §f" + mode,
        "",
        "§7Toque de novo na orbe quando quiser. O item não gasta.",
    ].filter(Boolean);
    const form = new ActionFormData()
        .title("§5RIKAR")
        .body(lines.join("\n"))
        .button(alive ? "§cDespedir — ela afunda na sombra" : "§5Invocar — ela sai do chão")
        .button("§fGuardiã — segue, soco e protege")
        .button("§bVoo — ela te carrega pra onde você olha")
        .button(mode === "giant" ? "§dGigante: DESLIGAR" : "§dGigante — te põe em cima e esmaga")
        .button(mode === "rage" ? "§4Fúria: DESLIGAR" : "§4Fúria — onda de 100 blocos")
        .button("§cCura — +20 corações por 10 min")
        .button("§5Grito")
        .button("§8Fechar");
    form
        .show(player)
        .then((res) => {
            FORM_OPEN.delete(player.id);
            if (!res || res.canceled || res.selection === undefined) return;
            if (!player.isValid) return;
            handle(player, res.selection);
        })
        .catch(() => FORM_OPEN.delete(player.id));
}

function handle(player, sel) {
    const rika = findRika(player);
    const alive = !!(rika && rika.isValid);
    if (sel === 0) {
        if (alive) {
            setProp(rika, "rika:mode", "burrow");
            setProp(rika, "rika:burrow", system.currentTick);
            setProp(player, "rika:dismissed", 1);
            shadowHole(player.dimension, rika.location.x, rika.location.y, rika.location.z);
            scream(player.dimension, rika.location);
            say(player, "§5Rika §festá entrando na terra. O buraco de sombra fecha em seguida.");
        } else {
            const respawn = num(player, "rika:respawn", 0);
            if (respawn > system.currentTick) {
                say(player, "§eEla já está voltando. Espera o grito.");
                return;
            }
            summon(player);
        }
        return;
    }
    if (sel === 7) return;
    if (!alive && sel !== 5) {
        say(player, "§eInvoca a Rika primeiro.");
        return;
    }
    if (sel === 1 && rika) {
        setMode(player, rika, "guard");
        say(player, "§aModo guardiã. Ela vai até o monstro, segura e bate. Não quebra o mapa.");
    } else if (sel === 2 && rika) {
        setMode(player, rika, "flight");
        mount(player, rika);
        say(player, "§bOlha pra onde quer ir. Ela te carrega. Pra sair, escolhe Guardiã.");
    } else if (sel === 3 && rika) {
        if (modeOf(rika) === "giant") {
            setMode(player, rika, "guard");
            say(player, "§7Ela voltou ao tamanho normal.");
        } else {
            setMode(player, rika, "giant");
            mount(player, rika);
            scream(player.dimension, rika.location);
            title(player, "§5GIGANTE", "§fela esmaga o chão");
        }
    } else if (sel === 4 && rika) {
        if (modeOf(rika) === "rage") {
            setMode(player, rika, "guard");
            say(player, "§7A fúria passou. Ela não te machuca.");
        } else {
            setMode(player, rika, "rage");
            markScream(rika);
            scream(player.dimension, rika.location);
            title(player, "§4FÚRIA", "§fonda de 100 blocos");
            say(player, "§4Ela está furiosa. A onda quebra o terreno, mas não te acerta.");
        }
    } else if (sel === 5) {
        healOwner(player);
        if (rika) {
            markScream(rika);
            scream(player.dimension, player.location);
        }
        title(player, "§c+20 CORAÇÕES", "§fpor 10 minutos");
        say(player, "§cRika te deu 20 corações extras por 10 minutos.");
    } else if (sel === 6 && rika) {
        markScream(rika);
        scream(player.dimension, rika.location);
        title(player, "§5RIKA", "§fNINGUÉM MEXE COM ELE");
    }
}

function onOwnerHit(playerId, damage, srcId, srcType) {
    const player = playersById(playerId);
    if (!player || !player.isValid) return;
    const rika = findRika(player);
    if (!rika) return;
    const friend = srcType === "minecraft:player" && srcId && srcId !== player.id;
    const hard = damage >= 6 || friend;
    if (!hard) return;
    const last = num(player, "rika:hug", 0);
    if (system.currentTick - last < 400 && !friend) return;
    setProp(player, "rika:hug", system.currentTick);
    try {
        const v = player.getViewDirection();
        rika.teleport(
            {
                x: player.location.x - v.x * 1.5,
                y: player.location.y,
                z: player.location.z - v.z * 1.5,
            },
            { rotation: player.getRotation() }
        );
    } catch {
        /* ignore */
    }
    markScream(rika);
    scream(player.dimension, player.location);
    healOwner(player);
    title(player, "§5RIKA", "§fNINGUÉM MEXE COM ELE");
    if (friend) {
        setProp(rika, "rika:prey", srcId);
        setProp(rika, "rika:mode", "rage");
        setProp(rika, "rika:wave", 2);
        setProp(rika, "rika:waveMax", 40);
        try {
            rika.triggerEvent("rika:rage");
        } catch {
            /* ignore */
        }
        say(player, "§4Alguém te bateu. A Rika foi atrás e está destruindo o caminho.");
    }
}

function chasePrey(rika, player) {
    const id = str(rika, "rika:prey", "");
    if (!id) return;
    const prey = world.getEntity(id);
    if (!prey || !prey.isValid || prey.id === player.id) {
        setProp(rika, "rika:prey", "");
        return;
    }
    const dim = rika.dimension;
    const a = rika.location;
    const b = prey.location;
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const dz = b.z - a.z;
    const dist = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    if (dist > 2.2) {
        const step = Math.min(1.1, dist - 1.4);
        try {
            rika.teleport(
                { x: a.x + (dx / dist) * step, y: a.y + (dy / dist) * step * 0.4, z: a.z + (dz / dist) * step },
                { facingLocation: b }
            );
        } catch {
            /* ignore */
        }
    } else if (system.currentTick % 10 === 0) {
        try {
            prey.applyDamage(14, { cause: EntityDamageCause.entityAttack, damagingEntity: rika });
            markScream(rika);
            burst(dim, b);
            sound(dim, "mob.irongolem.attack", b, 0.7);
        } catch {
            /* ignore */
        }
    }
}

function eatNear(rika) {
    let mobs = [];
    try {
        mobs = rika.dimension.getEntities({
            location: rika.location,
            maxDistance: 3.2,
            families: ["monster"],
        });
    } catch {
        return;
    }
    for (const mob of mobs) {
        if (!mob.isValid || mob.id === rika.id) continue;
        if (!ZOMBIES.has(mob.typeId)) continue;
        try {
            mob.addEffect("slowness", 20, { amplifier: 20, showParticles: false });
            mob.applyDamage(80, { cause: EntityDamageCause.entityAttack, damagingEntity: rika });
            rika.dimension.playSound("random.burp", mob.location, { volume: 0.8, pitch: 0.6 });
            rika.dimension.playSound("mob.zombie.death", mob.location, { volume: 0.7, pitch: 0.5 });
            burst(rika.dimension, mob.location);
            rika.triggerEvent("rika:anim_eat");
        } catch {
            /* ignore */
        }
        system.runTimeout(() => {
            if (!rika.isValid) return;
            try {
                rika.triggerEvent("rika:anim_clear");
            } catch {
                /* ignore */
            }
        }, 24);
        break;
    }
}

function steer(player, rika, speed, vertical) {
    const view = player.getViewDirection();
    const pos = rika.location;
    const y = vertical ? view.y : 0;
    try {
        rika.teleport(
            {
                x: pos.x + view.x * speed,
                y: pos.y + y * speed,
                z: pos.z + view.z * speed,
            },
            { rotation: { x: 0, y: player.getRotation().y }, keepVelocity: false, checkForBlocks: false }
        );
    } catch {
        /* ignore */
    }
}

function tickOne(player) {
    if (!player.isValid) return;
    const dismissed = num(player, "rika:dismissed", 0) === 1;
    let rika = findRika(player);
    if (!rika && !dismissed) {
        const when = num(player, "rika:respawn", 0);
        if (when && system.currentTick >= when) {
            setProp(player, "rika:respawn", 0);
            summon(player);
            say(player, "§5Rika voltou. Ninguém te derruba.");
            rika = findRika(player);
        }
    }
    if (rika && rika.isValid) PROTECTED.add(player.id);
    else PROTECTED.delete(player.id);
    if (!rika || !rika.isValid) return;

    if (str(rika, "rika:owner", "") !== player.id) bind(rika, player);
    const mode = modeOf(rika);
    const dim = rika.dimension;
    const born = num(rika, "rika:born", 0);

    if (mode === "burrow") {
        const start = num(rika, "rika:burrow", system.currentTick);
        const t = system.currentTick - start;
        const p = rika.location;
        try {
            rika.teleport({ x: p.x, y: p.y - 0.12, z: p.z }, { keepVelocity: false });
        } catch {
            /* ignore */
        }
        if (t === 1) shadowHole(dim, p.x, p.y, p.z);
        if (t > 36) {
            try {
                rika.remove();
            } catch {
                /* ignore */
            }
            say(player, "§5O buraco fechou. Ela foi embora.");
        }
        return;
    }

    if (system.currentTick - born < 70 && mode === "guard") return;

    const dist2 = (player.location.x - rika.location.x) ** 2 + (player.location.z - rika.location.z) ** 2;
    if (player.dimension.id !== dim.id) {
        try {
            rika.teleport(player.location, { dimension: player.dimension });
        } catch {
            /* ignore */
        }
        return;
    }
    if (mode === "guard" && dist2 > 48 * 48) {
        const v = player.getViewDirection();
        try {
            rika.teleport({
                x: player.location.x - v.x * 2,
                y: player.location.y,
                z: player.location.z - v.z * 2,
            });
        } catch {
            /* ignore */
        }
    }

    if (mode === "flight") {
        mount(player, rika);
        steer(player, rika, 0.9, true);
        if (system.currentTick % 6 === 0) {
            sound(dim, "mob.enderdragon.flap", rika.location, 1.1);
            burst(dim, rika.location);
        }
    } else if (mode === "giant") {
        mount(player, rika);
        steer(player, rika, 0.32, false);
        if (system.currentTick % 12 === 0) {
            const p = rika.location;
            disk(dim, Math.floor(p.x), Math.floor(p.y), Math.floor(p.z), 4, player.location);
            sound(dim, "random.explode", p, 0.6);
            try {
                dim.spawnParticle("minecraft:huge_explosion_emitter", p);
            } catch {
                /* ignore */
            }
        }
    }

    const wave = num(rika, "rika:wave", -1);
    if (wave >= 0) {
        const max = num(rika, "rika:waveMax", mode === "rage" ? 100 : 40);
        const p = rika.location;
        ring(dim, p.x, Math.floor(p.y), p.z, wave, player.location);
        if (system.currentTick % 8 === 0) {
            sound(dim, "mob.warden.sonic_boom", p, 0.7);
            burst(dim, { x: p.x, y: p.y + 1, z: p.z });
        }
        const next = wave + 2;
        setProp(rika, "rika:wave", next > max ? -1 : next);
        if (next > max && mode === "rage" && !str(rika, "rika:prey", "")) {
            /* wave finished, stay angry until the panel turns it off */
        }
    }

    if (system.currentTick % 10 === 0) {
        chasePrey(rika, player);
        if (mode === "guard" || mode === "rage") eatNear(rika);
    }
}

system.beforeEvents.startup.subscribe((init) => {
    init.itemComponentRegistry.registerCustomComponent("rika:panel", {
        onUse(event) {
            const player = event.source;
            system.run(() => openPanel(player));
        },
    });
    init.itemComponentRegistry.registerCustomComponent("rika:katana", {
        onHitEntity(event) {
            const hit = event.hitEntity;
            const src = event.attackingEntity;
            system.run(() => {
                if (!hit || !hit.isValid || !src || !src.isValid) return;
                try {
                    src.dimension.spawnParticle("rika:cursed_burst", hit.location);
                    src.dimension.spawnParticle("minecraft:blue_flame_particle", hit.location);
                    src.dimension.playSound("random.anvil_land", hit.location, { volume: 0.35, pitch: 1.5 });
                    src.dimension.playSound("mob.warden.sonic_charge", hit.location, { volume: 0.45, pitch: 1.3 });
                } catch {
                    /* ignore */
                }
            });
        },
    });
});

world.afterEvents.itemStartUse.subscribe((event) => {
    const player = event.source;
    if (!player || player.typeId !== "minecraft:player") return;
    if (!event.itemStack || event.itemStack.typeId !== HEAD) return;
    system.run(() => openPanel(player));
});

world.afterEvents.entityHitEntity.subscribe((event) => {
    const src = event.damagingEntity;
    const hit = event.hitEntity;
    if (!src || src.typeId !== "minecraft:player" || !hit) return;
    let held;
    try {
        held = src.getComponent("minecraft:equippable")?.getEquipment("Mainhand");
    } catch {
        held = undefined;
    }
    if (!held || held.typeId !== "rika:katana_rika") return;
    system.run(() => {
        if (!hit.isValid) return;
        try {
            src.dimension.spawnParticle("rika:cursed_burst", hit.location);
            src.dimension.spawnParticle("minecraft:blue_flame_particle", hit.location);
            src.dimension.playSound("random.anvil_land", hit.location, { volume: 0.35, pitch: 1.5 });
            src.dimension.playSound("mob.warden.sonic_charge", hit.location, { volume: 0.45, pitch: 1.3 });
        } catch {
            /* ignore */
        }
    });
});

world.beforeEvents.entityHurt.subscribe((ev) => {
    try {
        const ent = ev.hurtEntity;
        if (!ent || ent.typeId !== "minecraft:player") return;
        if (!PROTECTED.has(ent.id)) return;
        const cause = ev.damageSource ? ev.damageSource.cause : "";
        if (cause === EntityDamageCause.void || cause === "void") return;
        const src = ev.damageSource ? ev.damageSource.damagingEntity : undefined;
        const srcId = src && src.isValid ? src.id : "";
        const srcType = src && src.isValid ? src.typeId : "";
        const damage = ev.damage;
        const id = ent.id;
        ev.cancel = true;
        system.run(() => onOwnerHit(id, damage, srcId, srcType));
    } catch {
        /* ignore */
    }
});

world.afterEvents.entityDie.subscribe((ev) => {
    const dead = ev.deadEntity;
    if (!dead || dead.typeId !== RIKA) return;
    let ownerId = "";
    try {
        ownerId = str(dead, "rika:owner", "");
    } catch {
        ownerId = "";
    }
    if (!ownerId) return;
    const player = playersById(ownerId);
    if (!player) return;
    if (num(player, "rika:dismissed", 0) === 1) return;
    setProp(player, "rika:respawn", system.currentTick + 400);
    say(player, "§cRika caiu. Ela volta em 20 segundos, gritando.");
    title(player, "§520 SEGUNDOS", "§fela volta");
});

system.runInterval(() => {
    for (const job of RESTORE) {
        if (job.tick > system.currentTick) continue;
        job.done = true;
        for (const s of job.saved) {
            try {
                const b = job.dim.getBlock({ x: s.x, y: s.y, z: s.z });
                if (b && b.typeId === "minecraft:sculk") b.setType(s.id);
            } catch {
                /* ignore */
            }
        }
    }
    for (let i = RESTORE.length - 1; i >= 0; i--) if (RESTORE[i].done) RESTORE.splice(i, 1);

    PROTECTED.clear();
    for (const player of world.getPlayers()) {
        try {
            tickOne(player);
        } catch {
            /* one player must not stop the rest */
        }
    }
}, 1);

// ================= MORPH NJ v3.1.0 (acréscimo ao RIKAR — não toca na Rika) =================
// Como funciona (Bedrock, Scripting API estável, sem Beta APIs):
// - O jogador segura o Cristal Morph e USA (botão direito / toque longo):
//   painel de categorias -> lista de formas. Escolheu -> virou.
// - Usar o item de novo, já virado, abre um painel com APENAS
//   "Voltar ao normal".
// - Virado, o jogador fica invisível (efeito) e sem nametag, e um mob
//   vanilla de verdade (o "fantoche") é invocado e levado até o jogador
//   a cada 2 ticks com velocidade — por isso as animações do mob (andar,
//   nadar, voar) são as animações vanilla certas. O fantoche é cego +
//   fraco + resistente, então a IA dele nunca ataca ninguém; o dano e as
//   habilidades da forma são aplicados pelo script nos seus ataques.
// - O fantoche fica um pouco ATRÁS do jogador (nunca em cima dele):
//   se ficasse em cima, os seus próprios socos bateriam sempre nele
//   primeiro, como bater no seu próprio cachorro.
// - Vida: formas com mais de 20 de vida ganham Absorção (4 de vida por
//   nível); formas com menos de 20 tomam dano extra (fragilidade), porque
//   o script do Bedrock não consegue abaixar a vida máxima do jogador.
// - Voo é aproximado (pulo alto + queda lenta + levitação ao subir):
//   no survival do Bedrock não existe voo livre via script.
const MORPH_ITEM = "rika:cristal_morph";
const MORPH_FORM_OPEN = new Set();
const MORPH_PUPPET_TAG = "rika_morph_puppet";
const MORPH_FORMS = [{"id": "zombie", "name": "Zumbi", "cat": "hostil", "type": "minecraft:zombie", "hp": 20, "dmg": 3, "fx": [], "ab": null, "wk": "sun", "fly": false, "desc": "O clássico. Queima no sol.", "w": 0.35}, {"id": "husk", "name": "Husk", "cat": "hostil", "type": "minecraft:husk", "hp": 20, "dmg": 3, "fx": [], "ab": "hunger", "wk": null, "fly": false, "desc": "Zumbi do deserto — não queima no sol e dá fome no soco.", "w": 0.35}, {"id": "drowned", "name": "Afogado", "cat": "hostil", "type": "minecraft:drowned", "hp": 20, "dmg": 3, "fx": [["water_breathing", 0]], "ab": null, "wk": null, "fly": false, "desc": "Respira debaixo d'água.", "w": 0.35}, {"id": "zombie_villager", "name": "Zumbi Aldeão", "cat": "hostil", "type": "minecraft:zombie_villager", "hp": 20, "dmg": 3, "fx": [], "ab": null, "wk": "sun", "fly": false, "desc": "Aldeão zumbi. Queima no sol.", "w": 0.35}, {"id": "skeleton", "name": "Esqueleto", "cat": "hostil", "type": "minecraft:skeleton", "hp": 20, "dmg": 3, "fx": [], "ab": "arrow", "wk": "sun", "fly": false, "desc": "Atira flechas quando bate. Queima no sol.", "w": 0.35}, {"id": "stray", "name": "Errante (Stray)", "cat": "hostil", "type": "minecraft:stray", "hp": 20, "dmg": 3, "fx": [], "ab": "arrow_slow", "wk": "sun", "fly": false, "desc": "Flecha de lentidão. Queima no sol.", "w": 0.35}, {"id": "bogged", "name": "Encharcado (Bogged)", "cat": "hostil", "type": "minecraft:bogged", "hp": 16, "dmg": 3, "fx": [], "ab": "arrow_poison", "wk": "sun", "fly": false, "desc": "Flecha de veneno. Queima no sol.", "w": 0.35}, {"id": "parched", "name": "Ressecado (Parched)", "cat": "hostil", "type": "minecraft:parched", "hp": 16, "dmg": 3, "fx": [], "ab": "arrow", "wk": "sun", "fly": false, "desc": "Esqueleto novo do deserto — pode não existir em versões mais velhas.", "w": 0.35}, {"id": "spider", "name": "Aranha", "cat": "hostil", "type": "minecraft:spider", "hp": 16, "dmg": 2, "fx": [["jump_boost", 1], ["speed", 0]], "ab": null, "wk": null, "fly": false, "desc": "Pulo alto e rápida. Escalar parede não dá no Bedrock — vira pulo alto.", "w": 0.7}, {"id": "cave_spider", "name": "Aranha das Cavernas", "cat": "hostil", "type": "minecraft:cave_spider", "hp": 12, "dmg": 2, "fx": [["jump_boost", 1]], "ab": "poison", "wk": null, "fly": false, "desc": "Soco com veneno.", "w": 0.35}, {"id": "creeper", "name": "Creeper", "cat": "hostil", "type": "minecraft:creeper", "hp": 20, "dmg": 0, "fx": [], "ab": "explode", "wk": null, "fly": false, "desc": "Explode quando morre. Soco quase não dá dano — a explosão é o poder.", "w": 0.35}, {"id": "enderman", "name": "Enderman", "cat": "hostil", "type": "minecraft:enderman", "hp": 40, "dmg": 7, "fx": [], "ab": "teleport", "wk": "water", "fly": false, "desc": "Teletransporta quando toma dano. Água machuca.", "w": 0.35}, {"id": "endermite", "name": "Endermite", "cat": "hostil", "type": "minecraft:endermite", "hp": 8, "dmg": 2, "fx": [], "ab": "teleport", "wk": null, "fly": false, "desc": "Mini-Enderman: teletransporta quando toma dano, mas tem pouca vida.", "w": 0.35}, {"id": "silverfish", "name": "Traça (Silverfish)", "cat": "hostil", "type": "minecraft:silverfish", "hp": 8, "dmg": 1, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Pequena e rápida, quase sem dano.", "w": 0.35}, {"id": "blaze", "name": "Blaze", "cat": "hostil", "type": "minecraft:blaze", "hp": 20, "dmg": 5, "fx": [["fire_resistance", 0]], "ab": "fireball", "wk": "water", "fly": true, "desc": "Imune a fogo, solta bola de fogo e voa. Água machuca.", "w": 0.35}, {"id": "ghast", "name": "Ghast", "cat": "hostil", "type": "minecraft:ghast", "hp": 10, "dmg": 6, "fx": [["fire_resistance", 0]], "ab": "fireball", "wk": null, "fly": true, "desc": "Bola de fogo grande e voa. Pouca vida.", "w": 2.0}, {"id": "magma_cube", "name": "Cubo de Magma", "cat": "hostil", "type": "minecraft:magma_cube", "hp": 16, "dmg": 4, "fx": [["fire_resistance", 0], ["jump_boost", 1]], "ab": "fire", "wk": null, "fly": false, "desc": "Põe fogo em quem bate. Pula alto.", "w": 1.0}, {"id": "slime", "name": "Slime", "cat": "hostil", "type": "minecraft:slime", "hp": 16, "dmg": 4, "fx": [["jump_boost", 1]], "ab": null, "wk": null, "fly": false, "desc": "Pula alto.", "w": 1.0}, {"id": "witch", "name": "Bruxa", "cat": "hostil", "type": "minecraft:witch", "hp": 26, "dmg": 4, "fx": [["regeneration", 0]], "ab": "poison", "wk": null, "fly": false, "desc": "Se cura com o tempo e envenena no soco.", "w": 0.35}, {"id": "pillager", "name": "Saqueador (Pillager)", "cat": "hostil", "type": "minecraft:pillager", "hp": 24, "dmg": 5, "fx": [], "ab": "arrow", "wk": null, "fly": false, "desc": "Atira flecha de besta quando bate.", "w": 0.35}, {"id": "vindicator", "name": "Vingador (Vindicator)", "cat": "hostil", "type": "minecraft:vindicator", "hp": 24, "dmg": 13, "fx": [["strength", 0]], "ab": null, "wk": null, "fly": false, "desc": "Machado pesado: 13 de dano no soco.", "w": 0.35}, {"id": "evoker", "name": "Invocador (Evoker)", "cat": "hostil", "type": "minecraft:evoker", "hp": 24, "dmg": 6, "fx": [], "ab": "vex", "wk": null, "fly": false, "desc": "Invoca Vex aliados quando bate.", "w": 0.35}, {"id": "vex", "name": "Vex", "cat": "hostil", "type": "minecraft:vex", "hp": 14, "dmg": 5, "fx": [], "ab": null, "wk": null, "fly": true, "desc": "Pequeno, voa e atravessa o ar.", "w": 0.35}, {"id": "ravager", "name": "Devastador (Ravager)", "cat": "hostil", "type": "minecraft:ravager", "hp": 100, "dmg": 12, "fx": [["strength", 0]], "ab": "roar", "wk": null, "fly": false, "desc": "Urro que empurra tudo pra longe. 100 de vida.", "w": 1.0}, {"id": "piglin_brute", "name": "Piglin Bruto", "cat": "hostil", "type": "minecraft:piglin_brute", "hp": 50, "dmg": 7, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Machado dourado, 50 de vida.", "w": 0.35}, {"id": "hoglin", "name": "Hoglin", "cat": "hostil", "type": "minecraft:hoglin", "hp": 40, "dmg": 6, "fx": [], "ab": "ram", "wk": null, "fly": false, "desc": "Investida que empurra.", "w": 0.7}, {"id": "zoglin", "name": "Zoglin", "cat": "hostil", "type": "minecraft:zoglin", "hp": 40, "dmg": 6, "fx": [], "ab": "ram", "wk": null, "fly": false, "desc": "Hoglin zumbi. Investida que empurra.", "w": 0.7}, {"id": "wither_skeleton", "name": "Esqueleto Wither", "cat": "hostil", "type": "minecraft:wither_skeleton", "hp": 20, "dmg": 5, "fx": [["fire_resistance", 0]], "ab": "wither", "wk": null, "fly": false, "desc": "Soco dá efeito Wither. Imune a fogo.", "w": 0.35}, {"id": "guardian", "name": "Guardião", "cat": "hostil", "type": "minecraft:guardian", "hp": 30, "dmg": 6, "fx": [["water_breathing", 0]], "ab": "thorns", "wk": null, "fly": false, "desc": "Espinhos: quem te bate toma dano de volta. Respira na água.", "w": 0.45}, {"id": "elder_guardian", "name": "Guardião Ancião", "cat": "hostil", "type": "minecraft:elder_guardian", "hp": 80, "dmg": 8, "fx": [["water_breathing", 0]], "ab": "thorns", "wk": null, "fly": false, "desc": "Guardião gigante, 80 de vida, espinhos.", "w": 1.0}, {"id": "shulker", "name": "Shulker", "cat": "hostil", "type": "minecraft:shulker", "hp": 30, "dmg": 4, "fx": [], "ab": "levitate", "wk": null, "fly": false, "desc": "Soco faz o inimigo levitar.", "w": 0.5}, {"id": "phantom", "name": "Fantasma (Phantom)", "cat": "hostil", "type": "minecraft:phantom", "hp": 20, "dmg": 6, "fx": [], "ab": null, "wk": "sun", "fly": true, "desc": "Voa e mergulha. Queima no sol.", "w": 0.45}, {"id": "breeze", "name": "Brisa (Breeze)", "cat": "hostil", "type": "minecraft:breeze", "hp": 30, "dmg": 3, "fx": [["jump_boost", 1]], "ab": "wind", "wk": null, "fly": false, "desc": "Rajadas de vento que empurram. Pula alto.", "w": 0.35}, {"id": "creaking", "name": "Rangente (Creaking)", "cat": "hostil", "type": "minecraft:creaking", "hp": 30, "dmg": 3, "fx": [["resistance", 0]], "ab": null, "wk": null, "fly": false, "desc": "Na vida real ele tem 1 de vida mas é invulnerável; no morph ganha 30 de vida + resistência.", "w": 0.45}, {"id": "warden", "name": "Warden", "cat": "hostil", "type": "minecraft:warden", "hp": 500, "dmg": 30, "fx": [["strength", 1], ["resistance", 0]], "ab": "sonic", "wk": null, "fly": false, "desc": "500 de vida, 30 de dano e o grito sônico que ignora armadura.", "w": 0.45}, {"id": "piglin", "name": "Piglin", "cat": "hostil", "type": "minecraft:piglin", "hp": 16, "dmg": 5, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Porco do Nether.", "w": 0.35}, {"id": "zombified_piglin", "name": "Piglin Zumbi", "cat": "hostil", "type": "minecraft:zombified_piglin", "hp": 20, "dmg": 5, "fx": [["fire_resistance", 0]], "ab": null, "wk": null, "fly": false, "desc": "Imune a fogo.", "w": 0.35}, {"id": "ender_dragon", "name": "Dragão do End", "cat": "chefe", "type": "minecraft:ender_dragon", "hp": 200, "dmg": 10, "fx": [["fire_resistance", 0], ["regeneration", 0]], "ab": "dragonball", "wk": null, "fly": true, "desc": "200 de vida, bola de fogo de dragão, voa e se cura.", "w": 8.0}, {"id": "wither", "name": "Wither", "cat": "chefe", "type": "minecraft:wither", "hp": 300, "dmg": 8, "fx": [["fire_resistance", 0], ["regeneration", 0]], "ab": "skull", "wk": null, "fly": true, "desc": "300 de vida, caveira Wither explosiva, voa e se cura.", "w": 0.9}, {"id": "cow", "name": "Vaca", "cat": "animal", "type": "minecraft:cow", "hp": 10, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Só pra passear.", "w": 0.45}, {"id": "pig", "name": "Porco", "cat": "animal", "type": "minecraft:pig", "hp": 10, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Só pra passear.", "w": 0.45}, {"id": "sheep", "name": "Ovelha", "cat": "animal", "type": "minecraft:sheep", "hp": 8, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Só pra passear.", "w": 0.45}, {"id": "chicken", "name": "Galinha", "cat": "animal", "type": "minecraft:chicken", "hp": 4, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Pequena e frágil — 4 de vida.", "w": 0.35}, {"id": "horse", "name": "Cavalo", "cat": "animal", "type": "minecraft:horse", "hp": 20, "dmg": 0, "fx": [["speed", 1], ["jump_boost", 1]], "ab": null, "wk": null, "fly": false, "desc": "Rápido e pula alto.", "w": 0.7}, {"id": "donkey", "name": "Burro", "cat": "animal", "type": "minecraft:donkey", "hp": 20, "dmg": 0, "fx": [["speed", 0], ["jump_boost", 0]], "ab": null, "wk": null, "fly": false, "desc": "Um pouco mais lento que o cavalo.", "w": 0.7}, {"id": "mule", "name": "Mula", "cat": "animal", "type": "minecraft:mule", "hp": 20, "dmg": 0, "fx": [["speed", 0], ["jump_boost", 0]], "ab": null, "wk": null, "fly": false, "desc": "Um pouco mais lenta que o cavalo.", "w": 0.7}, {"id": "llama", "name": "Lhama", "cat": "animal", "type": "minecraft:llama", "hp": 20, "dmg": 1, "fx": [], "ab": "spit", "wk": null, "fly": false, "desc": "Cospe quando bate.", "w": 0.45}, {"id": "camel", "name": "Camelo", "cat": "animal", "type": "minecraft:camel", "hp": 32, "dmg": 0, "fx": [["speed", 0], ["jump_boost", 1]], "ab": null, "wk": null, "fly": false, "desc": "32 de vida, anda no deserto.", "w": 0.85}, {"id": "goat", "name": "Cabra", "cat": "animal", "type": "minecraft:goat", "hp": 10, "dmg": 2, "fx": [["jump_boost", 1]], "ab": "ram", "wk": null, "fly": false, "desc": "Investida que empurra.", "w": 0.35}, {"id": "wolf", "name": "Lobo", "cat": "animal", "type": "minecraft:wolf", "hp": 8, "dmg": 4, "fx": [["speed", 0]], "ab": null, "wk": null, "fly": false, "desc": "Rápido e morde 4.", "w": 0.35}, {"id": "cat", "name": "Gato", "cat": "animal", "type": "minecraft:cat", "hp": 6, "dmg": 0, "fx": [["speed", 0]], "ab": null, "wk": null, "fly": false, "desc": "Pequeno e rápido.", "w": 0.35}, {"id": "ocelot", "name": "Jaguatirica", "cat": "animal", "type": "minecraft:ocelot", "hp": 10, "dmg": 0, "fx": [["speed", 0]], "ab": null, "wk": null, "fly": false, "desc": "Rápida e arisca.", "w": 0.35}, {"id": "fox", "name": "Raposa", "cat": "animal", "type": "minecraft:fox", "hp": 10, "dmg": 2, "fx": [["speed", 0], ["jump_boost", 0]], "ab": null, "wk": null, "fly": false, "desc": "Rápida, pula bem.", "w": 0.35}, {"id": "rabbit", "name": "Coelho", "cat": "animal", "type": "minecraft:rabbit", "hp": 3, "dmg": 0, "fx": [["jump_boost", 2], ["speed", 0]], "ab": null, "wk": null, "fly": false, "desc": "Pula muito alto, mas só 3 de vida.", "w": 0.35}, {"id": "turtle", "name": "Tartaruga", "cat": "animal", "type": "minecraft:turtle", "hp": 30, "dmg": 0, "fx": [["water_breathing", 0]], "ab": null, "wk": null, "fly": false, "desc": "30 de vida, respira na água.", "w": 0.6}, {"id": "panda", "name": "Panda", "cat": "animal", "type": "minecraft:panda", "hp": 20, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Só pra passear.", "w": 0.7}, {"id": "polar_bear", "name": "Urso Polar", "cat": "animal", "type": "minecraft:polar_bear", "hp": 30, "dmg": 6, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "30 de vida, morde 6.", "w": 0.7}, {"id": "parrot", "name": "Papagaio", "cat": "animal", "type": "minecraft:parrot", "hp": 6, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": true, "desc": "Voa e imita som.", "w": 0.35}, {"id": "bat", "name": "Morcego", "cat": "animal", "type": "minecraft:bat", "hp": 6, "dmg": 0, "fx": [["night_vision", 0]], "ab": null, "wk": null, "fly": true, "desc": "Voa no escuro e enxerga no escuro.", "w": 0.35}, {"id": "bee", "name": "Abelha", "cat": "animal", "type": "minecraft:bee", "hp": 10, "dmg": 2, "fx": [], "ab": "sting", "wk": null, "fly": true, "desc": "Ferroada com veneno. Voa.", "w": 0.35}, {"id": "frog", "name": "Sapo", "cat": "animal", "type": "minecraft:frog", "hp": 10, "dmg": 0, "fx": [["jump_boost", 2]], "ab": null, "wk": null, "fly": false, "desc": "Pula muito alto.", "w": 0.35}, {"id": "tadpole", "name": "Girino", "cat": "animal", "type": "minecraft:tadpole", "hp": 6, "dmg": 0, "fx": [["water_breathing", 0]], "ab": null, "wk": "dry", "fly": false, "desc": "Vive na água — fora dela sufoca.", "w": 0.35}, {"id": "axolotl", "name": "Axolote", "cat": "animal", "type": "minecraft:axolotl", "hp": 14, "dmg": 2, "fx": [["water_breathing", 0]], "ab": null, "wk": "dry", "fly": false, "desc": "Respira na água. Fora dela sufoca.", "w": 0.35}, {"id": "sniffer", "name": "Farejador (Sniffer)", "cat": "animal", "type": "minecraft:sniffer", "hp": 14, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Grande e calmo.", "w": 0.95}, {"id": "armadillo", "name": "Tatu", "cat": "animal", "type": "minecraft:armadillo", "hp": 12, "dmg": 0, "fx": [["resistance", 0]], "ab": null, "wk": null, "fly": false, "desc": "Casca dura: resistência a dano.", "w": 0.35}, {"id": "allay", "name": "Allay", "cat": "animal", "type": "minecraft:allay", "hp": 20, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": true, "desc": "Voa e flutua.", "w": 0.35}, {"id": "villager", "name": "Aldeão", "cat": "animal", "type": "minecraft:villager", "hp": 20, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Só pra passear.", "w": 0.35}, {"id": "trader", "name": "Comerciante Errante", "cat": "animal", "type": "minecraft:wandering_trader", "hp": 20, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Só pra passear.", "w": 0.35}, {"id": "iron_golem", "name": "Golem de Ferro", "cat": "animal", "type": "minecraft:iron_golem", "hp": 100, "dmg": 15, "fx": [["strength", 1], ["resistance", 0]], "ab": "slam", "wk": null, "fly": false, "desc": "100 de vida, soco de 15 que joga o inimigo longe.", "w": 0.7}, {"id": "snow_golem", "name": "Golem de Neve", "cat": "animal", "type": "minecraft:snow_golem", "hp": 4, "dmg": 0, "fx": [], "ab": "snowball", "wk": "water", "fly": false, "desc": "Atira bola de neve. Água derrete ele.", "w": 0.35}, {"id": "strider", "name": "Strider", "cat": "animal", "type": "minecraft:strider", "hp": 20, "dmg": 2, "fx": [["fire_resistance", 0]], "ab": null, "wk": null, "fly": false, "desc": "Anda na lava, imune a fogo.", "w": 0.55}, {"id": "mooshroom", "name": "Cogumelo (Mooshroom)", "cat": "animal", "type": "minecraft:mooshroom", "hp": 10, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Vaca de cogumelo.", "w": 0.45}, {"id": "skeleton_horse", "name": "Cavalo Esqueleto", "cat": "animal", "type": "minecraft:skeleton_horse", "hp": 15, "dmg": 0, "fx": [["speed", 1], ["jump_boost", 1]], "ab": null, "wk": null, "fly": false, "desc": "Rápido e pula alto.", "w": 0.7}, {"id": "zombie_horse", "name": "Cavalo Zumbi", "cat": "animal", "type": "minecraft:zombie_horse", "hp": 15, "dmg": 0, "fx": [["speed", 1], ["jump_boost", 1]], "ab": null, "wk": null, "fly": false, "desc": "Rápido e pula alto.", "w": 0.7}, {"id": "cod", "name": "Bacalhau", "cat": "aquatico", "type": "minecraft:cod", "hp": 3, "dmg": 0, "fx": [["water_breathing", 0]], "ab": null, "wk": "dry", "fly": false, "desc": "Peixe — fora d'água sufoca.", "w": 0.35}, {"id": "salmon", "name": "Salmão", "cat": "aquatico", "type": "minecraft:salmon", "hp": 3, "dmg": 0, "fx": [["water_breathing", 0]], "ab": null, "wk": "dry", "fly": false, "desc": "Peixe — fora d'água sufoca.", "w": 0.35}, {"id": "pufferfish", "name": "Baiacu", "cat": "aquatico", "type": "minecraft:pufferfish", "hp": 3, "dmg": 0, "fx": [["water_breathing", 0]], "ab": "poison_touch", "wk": "dry", "fly": false, "desc": "Quem te bate toma veneno. Fora d'água sufoca.", "w": 0.35}, {"id": "tropical_fish", "name": "Peixe Tropical", "cat": "aquatico", "type": "minecraft:tropical_fish", "hp": 3, "dmg": 0, "fx": [["water_breathing", 0]], "ab": null, "wk": "dry", "fly": false, "desc": "Peixe colorido — fora d'água sufoca.", "w": 0.35}, {"id": "squid", "name": "Lula", "cat": "aquatico", "type": "minecraft:squid", "hp": 10, "dmg": 0, "fx": [["water_breathing", 0]], "ab": "ink", "wk": "dry", "fly": false, "desc": "Solta tinta (cegueira) em quem te bate. Fora d'água sufoca.", "w": 0.4}, {"id": "glow_squid", "name": "Lula Brilhante", "cat": "aquatico", "type": "minecraft:glow_squid", "hp": 10, "dmg": 0, "fx": [["water_breathing", 0]], "ab": "ink", "wk": "dry", "fly": false, "desc": "Solta tinta em quem te bate. Fora d'água sufoca.", "w": 0.4}, {"id": "dolphin", "name": "Golfinho", "cat": "aquatico", "type": "minecraft:dolphin", "hp": 10, "dmg": 2, "fx": [["water_breathing", 0], ["dolphins_grace", 0]], "ab": null, "wk": "dry", "fly": false, "desc": "Nada super rápido. Fora d'água sufoca.", "w": 0.45}, {"id": "block_grass", "name": "Bloco de Grama", "cat": "bloco", "type": "rika:morph_block_grass", "hp": 10, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Se esconde no meio da grama.", "w": 0.35}, {"id": "block_stone", "name": "Pedra", "cat": "bloco", "type": "rika:morph_block_stone", "hp": 20, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Um bloco de pedra no meio do nada.", "w": 0.35}, {"id": "block_log", "name": "Tronco de Carvalho", "cat": "bloco", "type": "rika:morph_block_log", "hp": 10, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Parece um tronco caído.", "w": 0.35}, {"id": "block_planks", "name": "Tábuas de Carvalho", "cat": "bloco", "type": "rika:morph_block_planks", "hp": 10, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Tábuas paradas.", "w": 0.35}, {"id": "block_tnt", "name": "TNT", "cat": "bloco", "type": "rika:morph_block_tnt", "hp": 4, "dmg": 0, "fx": [], "ab": "explode", "wk": null, "fly": false, "desc": "Explode quando morre. Cuidado.", "w": 0.35}, {"id": "block_sand", "name": "Areia", "cat": "bloco", "type": "rika:morph_block_sand", "hp": 5, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Um monte de areia.", "w": 0.35}, {"id": "block_glass", "name": "Vidro", "cat": "bloco", "type": "rika:morph_block_glass", "hp": 5, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "Quase transparente.", "w": 0.35}, {"id": "block_obsidian", "name": "Obsidiana", "cat": "bloco", "type": "rika:morph_block_obsidian", "hp": 50, "dmg": 0, "fx": [], "ab": null, "wk": null, "fly": false, "desc": "50 de vida. Ninguém desconfia.", "w": 0.35}];
const MORPH_CATS = [{"id": "hostil", "name": "Hostis", "color": "§c"}, {"id": "chefe", "name": "Chefes", "color": "§5"}, {"id": "animal", "name": "Passivos e Animais", "color": "§a"}, {"id": "aquatico", "name": "Aquáticos", "color": "§b"}, {"id": "bloco", "name": "Blocos", "color": "§e"}];
const MORPH_ALL_EFFECTS = ["invisibility", "absorption", "speed", "slowness",
    "haste", "strength", "jump_boost", "regeneration", "resistance",
    "fire_resistance", "water_breathing", "night_vision", "slow_falling",
    "levitation", "dolphins_grace", "poison", "wither", "hunger", "blindness",
    "weakness", "mining_fatigue"];
const morphState = new Map(); // player.id -> {form, puppet, origName, lastAbility, lastVex, drySince, lastDir}
const morphHurting = new Set(); // player.id em janela de fragilidade (anti-recursão)

function morphForm(id) { return MORPH_FORMS.find((f) => f.id === id); }
function morphGet(p) { try { return morphState.get(p.id); } catch { return undefined; } }
function morphIsValid(e) {
    if (!e) return false;
    try { return typeof e.isValid === "function" ? e.isValid() : !!e.isValid; } catch { return false; }
}
function morphHeal(e) {
    try { const h = e.getComponent("minecraft:health"); if (h) h.resetToMaxValue(); } catch {}
}
function morphFx(e, id, dur, amp) {
    try { e.addEffect("minecraft:" + id, dur, { amplifier: amp, showParticles: false }); } catch {}
}
function morphFxShow(e, id, dur, amp) {
    try { e.addEffect("minecraft:" + id, dur, { amplifier: amp, showParticles: true }); } catch {}
}
function morphClearFx(p) {
    for (const id of MORPH_ALL_EFFECTS) { try { p.removeEffect("minecraft:" + id); } catch {} }
}
function morphInWater(p) {
    try {
        const b = p.dimension.getBlock(p.location);
        if (b && b.typeId === "minecraft:water") return true;
        const h = p.dimension.getBlock(p.getHeadLocation());
        return !!(h && h.typeId === "minecraft:water");
    } catch { return false; }
}
function morphSkyOpen(p) {
    try {
        const loc = p.location;
        for (let i = 1; i <= 4; i++) {
            const b = p.dimension.getBlock({ x: Math.floor(loc.x), y: Math.floor(loc.y) + i, z: Math.floor(loc.z) });
            if (!b || b.typeId !== "minecraft:air") return false;
        }
        return true;
    } catch { return false; }
}
// Ponto onde o fantoche deve ficar: um pouco atrás do jogador (direção do olhar).
function morphBehind(p, st) {
    let x = 0, z = 1;
    try {
        const dir = p.getViewDirection();
        const len = Math.sqrt(dir.x * dir.x + dir.z * dir.z);
        if (len > 0.15) { x = dir.x / len; z = dir.z / len; }
        else if (st.lastDir) { x = st.lastDir.x; z = st.lastDir.z; }
    } catch {}
    st.lastDir = { x: x, z: z };
    const off = (st.form.w || 0.35) + 0.2;
    return { x: p.location.x - x * off, y: p.location.y, z: p.location.z - z * off };
}

function morphSpawnPuppet(p, st) {
    try {
        const at = morphBehind(p, st);
        const ent = p.dimension.spawnEntity(st.form.type, at);
        if (!ent) throw new Error("spawn devolveu nulo");
        ent.addTag(MORPH_PUPPET_TAG);
        try { ent.nameTag = ""; } catch {}
        // Fantoche neutro: cego (não mira em ninguém), fraco (não dá dano)
        // e resistente (não morre para os ataques dos outros).
        morphFx(ent, "resistance", 1000000, 5);
        morphFx(ent, "weakness", 1000000, 255);
        morphFx(ent, "blindness", 1000000, 0);
        st.puppet = ent;
        return ent;
    } catch (e) {
        p.sendMessage("§cEssa forma não existe nesta versão do jogo (" + st.form.type + ").");
        return null;
    }
}

function morphApply(p, form) {
    try {
        morphRemove(p, true);
        const st = { form: form, puppet: null, origName: "", lastAbility: 0, lastVex: 0, drySince: 0, lastDir: null };
        try { st.origName = p.nameTag || p.name; } catch {}
        morphState.set(p.id, st);
        p.nameTag = ""; // ninguém vê quem você é enquanto está virado
        try { const h = p.getComponent("minecraft:health"); if (h) h.resetToMaxValue(); } catch {}
        morphFx(p, "invisibility", 200, 0);
        const extra = form.hp - 20;
        if (extra > 0) morphFx(p, "absorption", 200, Math.min(255, Math.floor(extra / 4)));
        if (!morphSpawnPuppet(p, st)) { morphRemove(p, true); return; }
        try { p.dimension.spawnParticle("minecraft:portal_directional", p.location); } catch {}
        try { p.playSound("random.levelup"); } catch {}
        p.sendMessage("§d◆ Você virou " + form.name + "! §r§f❤ " + form.hp + " de vida • ⚔ " + form.dmg + " de dano");
        if (form.desc) p.sendMessage("§7" + form.desc);
        if (form.hp < 20) p.sendMessage("§eCuidado: essa forma é frágil — você toma mais dano que o normal!");
        if (form.fly) p.sendMessage("§7Voo aproximado: pule várias vezes para subir e plane com a queda lenta.");
    } catch (e) {
        try { p.sendMessage("§cNão consegui virar " + form.name + " agora. Tenta de novo."); } catch {}
    }
}

function morphRemove(p, silent) {
    const st = morphGet(p);
    if (!st) return;
    morphState.delete(p.id);
    try { if (morphIsValid(st.puppet)) st.puppet.remove(); } catch {}
    try { p.nameTag = st.origName || p.name; } catch {}
    morphClearFx(p);
    try {
        const h = p.getComponent("minecraft:health");
        if (h && h.currentValue > 20) h.setCurrentValue(20);
    } catch {}
    if (!silent) { try { p.sendMessage("§aVocê voltou ao normal!"); } catch {} }
}

function morphSyncPuppet(p, st) {
    try {
        let pup = st.puppet;
        if (!morphIsValid(pup)) {
            pup = morphSpawnPuppet(p, st);
            if (!pup) return;
        }
        if (pup.dimension.id !== p.dimension.id) {
            try { pup.remove(); } catch {}
            pup = morphSpawnPuppet(p, st);
            if (!pup) return;
        }
        morphHeal(pup);
        const target = morphBehind(p, st);
        const ql = pup.location;
        const dx = target.x - ql.x, dy = target.y - ql.y, dz = target.z - ql.z;
        const dist = Math.sqrt(dx * dx + dz * dz);
        if (st.form.cat === "bloco") {
            // Blocos não andam: teleporta direto (não têm animação de andar).
            try { pup.teleport({ x: target.x, y: target.y, z: target.z }); } catch {}
            return;
        }
        if (dist > 6 || Math.abs(dy) > 6) {
            try { pup.teleport({ x: target.x, y: target.y, z: target.z }); } catch {}
            try { pup.clearVelocity(); } catch {}
            return;
        }
        if (dist > 0.4) {
            // Velocidade de verdade -> a animação de andar/nadar do mob toca.
            const sp = Math.min(0.28, Math.max(0.06, dist * 0.12));
            try {
                pup.clearVelocity();
                pup.applyImpulse({ x: dx / dist * sp, y: dy > 0.6 ? 0.32 : 0, z: dz / dist * sp });
            } catch {}
        } else {
            try { pup.clearVelocity(); } catch {}
        }
    } catch {}
}

function morphTickSlow() {
    for (const p of world.getAllPlayers()) {
        const st = morphGet(p);
        if (!st) continue;
        try {
            const form = st.form;
            morphFx(p, "invisibility", 60, 0);
            const extra = form.hp - 20;
            if (extra > 0) morphFx(p, "absorption", 60, Math.min(255, Math.floor(extra / 4)));
            for (const fx of form.fx) morphFx(p, fx[0], 60, fx[1]);
            if (form.fly) {
                morphFx(p, "slow_falling", 60, 0);
                morphFx(p, "jump_boost", 60, 2);
                let v = null;
                try { v = p.getVelocity(); } catch {}
                if (v && v.y > 0.25) morphFx(p, "levitation", 30, 0);
            }
            if (form.id === "armadillo" && p.isSneaking) morphFx(p, "resistance", 60, 2);
            if (form.wk === "sun") {
                let t = 0;
                try { t = world.getTimeOfDay(); } catch {}
                if (t < 12000 && morphSkyOpen(p) && !morphInWater(p)) {
                    try { p.setOnFire(2); } catch {}
                }
            } else if (form.wk === "water") {
                if (morphInWater(p)) { try { p.applyDamage(2, { cause: "magic" }); } catch {} }
            } else if (form.wk === "dry") {
                if (morphInWater(p)) { st.drySince = 0; }
                else {
                    st.drySince = (st.drySince || 0) + 1;
                    if (st.drySince >= 5) { try { p.applyDamage(2, { cause: "drowning" }); } catch {} }
                }
            }
            const pup = st.puppet;
            if (morphIsValid(pup)) {
                morphFx(pup, "resistance", 1000000, 5);
                morphFx(pup, "weakness", 1000000, 255);
                morphFx(pup, "blindness", 1000000, 0);
            }
        } catch {}
    }
}

function morphShoot(p, type, speed) {
    try {
        const dir = p.getViewDirection();
        const head = p.getHeadLocation();
        const ent = p.dimension.spawnEntity(type, { x: head.x + dir.x, y: head.y + dir.y, z: head.z + dir.z });
        if (!ent) return;
        ent.applyImpulse({ x: dir.x * speed, y: dir.y * speed, z: dir.z * speed });
    } catch {}
}

function morphKnockbackAround(p, radius, power) {
    try {
        for (const e of p.dimension.getEntities({ location: p.location, maxDistance: radius })) {
            if (e === p) continue;
            try { if (e.hasTag && e.hasTag(MORPH_PUPPET_TAG)) continue; } catch {}
            try {
                const dx = e.location.x - p.location.x, dz = e.location.z - p.location.z;
                const d = Math.max(0.5, Math.sqrt(dx * dx + dz * dz));
                e.applyKnockback(dx / d, dz / d, power, 0.6);
            } catch {}
        }
    } catch {}
}

function morphOnHit(ev) {
    try {
        const damager = ev.damagingEntity;
        const target = ev.hitEntity;
        if (!damager || !target) return;
        try { if (damager.hasTag && damager.hasTag(MORPH_PUPPET_TAG)) return; } catch {}
        try { if (target.hasTag && target.hasTag(MORPH_PUPPET_TAG)) return; } catch {}
        const st = morphGet(damager);
        if (!st) return;
        const form = st.form;
        const now = Date.now();
        const extra = Math.max(0, form.dmg - 1); // o soco normal já dá 1
        if (extra > 0) {
            try { target.applyDamage(extra, { cause: "entityAttack", damagingEntity: damager }); } catch {}
        }
        if (!form.ab) return;
        const ranged = ["fireball", "dragonball", "skull", "arrow", "arrow_slow", "arrow_poison", "snowball", "spit"];
        if (ranged.indexOf(form.ab) >= 0 && now - st.lastAbility < 1500) return;
        switch (form.ab) {
            case "fire": try { target.setOnFire(5); } catch {} break;
            case "fireball":
                morphShoot(damager, form.id === "ghast" ? "minecraft:fireball" : "minecraft:small_fireball", 1.6);
                st.lastAbility = now; break;
            case "dragonball": morphShoot(damager, "minecraft:dragon_fireball", 1.6); st.lastAbility = now; break;
            case "skull": morphShoot(damager, "minecraft:wither_skull", 1.6); st.lastAbility = now; break;
            case "arrow": morphShoot(damager, "minecraft:arrow", 2.2); st.lastAbility = now; break;
            case "arrow_slow":
                morphShoot(damager, "minecraft:arrow", 2.2);
                morphFxShow(target, "slowness", 100, 1); st.lastAbility = now; break;
            case "arrow_poison":
                morphShoot(damager, "minecraft:arrow", 2.2);
                morphFxShow(target, "poison", 100, 0); st.lastAbility = now; break;
            case "snowball": morphShoot(damager, "minecraft:snowball", 1.8); st.lastAbility = now; break;
            case "spit": morphShoot(damager, "minecraft:llama_spit", 1.8); st.lastAbility = now; break;
            case "poison": morphFxShow(target, "poison", 120, 0); break;
            case "wither": morphFxShow(target, "wither", 120, 0); break;
            case "hunger": morphFxShow(target, "hunger", 120, 0); break;
            case "levitate": morphFxShow(target, "levitation", 100, 0); break;
            case "sting": morphFxShow(target, "poison", 100, 0); break;
            case "ram": case "slam": case "roar": case "wind":
                try {
                    const dx = target.location.x - damager.location.x, dz = target.location.z - damager.location.z;
                    const d = Math.max(0.5, Math.sqrt(dx * dx + dz * dz));
                    target.applyKnockback(dx / d, dz / d, form.ab === "slam" ? 2.0 : 1.2, 0.7);
                } catch {}
                if (form.ab === "roar") morphKnockbackAround(damager, 4, 1.5);
                break;
            case "sonic":
                try { target.applyDamage(10, { cause: "sonicBoom", damagingEntity: damager }); }
                catch { try { target.applyDamage(10, { cause: "entityAttack", damagingEntity: damager }); } catch {} }
                morphFxShow(target, "blindness", 100, 0);
                break;
            case "vex":
                if (now - (st.lastVex || 0) > 8000) {
                    st.lastVex = now;
                    try {
                        const n = damager.dimension.getEntities({ type: "minecraft:vex", location: damager.location, maxDistance: 24 }).length;
                        if (n < 3) damager.dimension.spawnEntity("minecraft:vex", damager.location);
                    } catch {}
                }
                break;
            default: break;
        }
    } catch {}
}

function morphOnHurt(ev) {
    try {
        const hurt = ev.hurtEntity;
        if (!hurt) return;
        const st = morphGet(hurt);
        if (!st) return;
        const form = st.form;
        const src = ev.damageSource || {};
        const attacker = src.damagingEntity;
        // Formas frágeis (menos de 20 de vida): dano extra.
        if (form.hp < 20 && !morphHurting.has(hurt.id)) {
            const mult = 20 / form.hp - 1;
            const extra = Math.max(1, Math.round((ev.damage || 1) * mult));
            morphHurting.add(hurt.id);
            system.runTimeout(() => {
                try { if (morphIsValid(hurt)) hurt.applyDamage(extra, { cause: src.cause || "entityAttack", damagingEntity: attacker }); } catch {}
            }, 1);
            system.runTimeout(() => { morphHurting.delete(hurt.id); }, 6);
        }
        if (form.ab === "thorns" && attacker && morphIsValid(attacker)) {
            try { attacker.applyDamage(4, { cause: "thorns", damagingEntity: hurt }); } catch {}
        }
        if (form.ab === "teleport") {
            try {
                const r = () => (Math.random() * 32 - 16);
                hurt.teleport({ x: hurt.location.x + r(), y: hurt.location.y, z: hurt.location.z + r() });
                try { hurt.dimension.spawnParticle("minecraft:portal_directional", hurt.location); } catch {}
            } catch {}
        }
        if (form.ab === "poison_touch" && attacker) morphFxShow(attacker, "poison", 100, 0);
        if (form.ab === "ink" && attacker) morphFxShow(attacker, "blindness", 80, 0);
    } catch {}
}

function morphOnDie(ev) {
    try {
        const dead = ev.deadEntity;
        if (!dead) return;
        const st = morphGet(dead);
        if (!st) return;
        if (st.form.ab === "explode") {
            try { dead.dimension.createExplosion(dead.location, 3, { breaksBlocks: false, causesFire: false, source: dead }); } catch {}
        }
        morphRemove(dead, true);
    } catch {}
}

function morphOpenMenu(p) {
    if (MORPH_FORM_OPEN.has(p.id)) return;
    MORPH_FORM_OPEN.add(p.id);
    const _morphDone = () => MORPH_FORM_OPEN.delete(p.id);
    const st = morphGet(p);
    if (st) {
        const form = new ActionFormData()
            .title("§d◆ MORPH NJ ◆")
            .body("Você está virado em §d" + st.form.name + "§f.\n❤ " + st.form.hp + " de vida • ⚔ " + st.form.dmg + " de dano\n\n" + (st.form.desc || ""));
        form.button("§aVoltar ao normal");
        form.show(p).then((res) => {
            _morphDone();
            if (!res || res.canceled) return;
            morphRemove(p, false);
        }).catch(() => { _morphDone(); });
        return;
    }
    const form = new ActionFormData()
        .title("§d◆ MORPH NJ ◆")
        .body("Escolhe uma categoria para virar.\n\nSem o Cristal Morph na mão, nada disso abre — o jogo fica normal.\nDica: jogue em 3ª pessoa para ver a sua forma. Seu nome some de cima enquanto estiver virado.");
    for (const c of MORPH_CATS) form.button(c.color + c.name);
    form.show(p).then((res) => {
        _morphDone();
        if (!res || res.canceled || res.selection === undefined) return;
        morphOpenList(p, MORPH_CATS[res.selection].id);
    }).catch(() => { _morphDone(); });
}

function morphOpenList(p, catId) {
    const cat = MORPH_CATS.find((c) => c.id === catId);
    const list = MORPH_FORMS.filter((f) => f.cat === catId);
    const form = new ActionFormData()
        .title("§d◆ " + (cat ? cat.name : catId) + " ◆")
        .body("Escolhe em que você vai virar.\n\nDica: jogue em 3ª pessoa para ver sua forma. Seu nome some de cima enquanto estiver virado.");
    for (const f of list) form.button("§f" + f.name + " §7❤" + f.hp + " ⚔" + f.dmg);
    form.button("§7← Voltar");
    form.show(p).then((res) => {
        if (!res || res.canceled || res.selection === undefined) return;
        if (res.selection === list.length) { morphOpenMenu(p); return; }
        morphApply(p, list[res.selection]);
    }).catch(() => {});
}

system.beforeEvents.startup.subscribe((init) => {
    try {
        init.itemComponentRegistry.registerCustomComponent("rika:morph_panel", {
            onUse(event) {
                const player = event.source;
                system.run(() => morphOpenMenu(player));
            },
        });
    } catch {}
});

world.afterEvents.itemUse.subscribe((event) => {
    const player = event.source;
    if (!player || !event.itemStack || event.itemStack.typeId !== MORPH_ITEM) return;
    system.run(() => morphOpenMenu(player));
});
world.afterEvents.entityHitEntity.subscribe(morphOnHit);
world.afterEvents.entityHurt.subscribe(morphOnHurt);
world.afterEvents.entityDie.subscribe(morphOnDie);
world.afterEvents.playerSpawn.subscribe((ev) => {
    try { if (ev.player && morphGet(ev.player)) morphRemove(ev.player, true); } catch {}
});
system.runInterval(() => {
    for (const p of world.getAllPlayers()) {
        const st = morphGet(p);
        if (!st) continue;
        try { morphSyncPuppet(p, st); } catch {}
    }
}, 2);
system.runInterval(() => { morphTickSlow(); }, 20);
