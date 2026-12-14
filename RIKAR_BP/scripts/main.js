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
