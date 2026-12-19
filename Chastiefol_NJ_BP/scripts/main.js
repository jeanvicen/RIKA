import { world, system, ItemStack, ItemLockMode, BlockPermutation, EquipmentSlot } from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";

const CONTROL_ITEM = "njking:lanca_do_rei";
const DOMAIN_ITEM = "njking:poderes_dominio";   // v1.4.0 — item dos Poderes do Domínio
const T = {
  spear: "njking:spear_guardian",
  bear: "njking:moss_bear",
  fossil: "njking:fossil_spear",
  sunflower: "njking:sunflower",
  dagger: "njking:spear_dagger",
  cloth: "njking:yggdra_cloth",
  orb: "njking:luminosity_orb",
  dome: "njking:pollen_dome",
  pillow: "njking:pillow",
  seat: "njking:trono_assento",   // v1.4.0 — assento montável do Trono do Rei
};
const CLOTH_ITEM = "njking:yggdra_cloth_armor";
const CLOTH_TRUE = "njking:yggdra_cloth_armor_true";
const SPEAR = T.spear;
const DAGGER = T.dagger;
const TYPES = Object.values(T);
const DAGGER_COUNT = 12;   // quantidade de adagas (mude aqui)
const DIMS = ["overworld", "nether", "the_end"];
const LEASH = 20;          // adagas (ataque até 15 blocos)
const LEASH_SPEAR = 20;    // lança (ataque até 15 blocos)
const BEAR_LEASH = 80;     // urso livre: só volta para perto do dono se estiver MUITO longe — v1.3.0: era 28

// escala das versões evoluídas (Verdadeira Lança Espiritual) – igual ao BP
// (o domo NÃO usa este valor: a escala visual dele é 3,05 normal / 12,2 evoluído,
// aplicada por component groups — ver pollen_dome.json e o caso "pollen" em setMode)
const EVO_SCALE = { [T.spear]: 1.5, [T.dagger]: 1.4, [T.bear]: 1.7, [T.fossil]: 1.5, [T.sunflower]: 3.4,
                    [T.cloth]: 1.05, [T.orb]: 1.6, [T.dome]: 1.7, [T.pillow]: 1.0 };
const DOME_RADIUS = 25;    // blocos (antes da escala) — v1.1.0: era 8
const DOME_RADIUS_EVO = 100;   // blocos com True Spirit Spear ligado — v1.1.0 (correção do Jean)

// raio real do domo: normal = DOME_RADIUS; com True Spirit Spear = DOME_RADIUS_EVO
function domeRadius(dome) {
  try { if (dome.getProperty("njking:evolved") === true) return DOME_RADIUS_EVO; } catch (err) { /* ignora */ }
  return DOME_RADIUS * evoScale(dome);
}

// v1.4.0 — Domínio do Jardim: dentro do domo o dono controla tudo — agora nos
// DOIS modos (normal 25 blocos e evoluído 100 blocos). Antes só valia no normal;
// o Jean pediu o domínio completo nos dois, mais forte, com voo no evoluído
// também, flores mais rápidas, chão indestrutível e sem spawn de mobs lá dentro.
function findDome(player) {
  try { return player.dimension.getEntities({ type: T.dome, tags: ["owner_" + player.id] })[0]; }
  catch (err) { return undefined; }
}
function domainOf(player) {
  if (player.getDynamicProperty("njking:form") !== "pollen") return null;
  const dome = findDome(player);
  if (!dome) return null;
  const r = domeRadius(dome);   // 25 normal, 100 com True Spirit Spear
  const c = dome.location, p = player.location;
  const h = Math.hypot(p.x - c.x, p.z - c.z);
  const dy = Math.max(0, p.y - c.y);
  if (Math.hypot(h, dy) >= r) return null;   // fora do domo — sem domínio
  return { dome, r };
}

const FORMS = [
  { key: "spear",     n: 1, name: "Lança",                 desc: "Lança voadora que ataca sozinha" },
  { key: "guardian",  n: 2, name: "Guardian (Guardião)",   desc: "Urso de musgo gigante" },
  { key: "fossil",    n: 3, name: "Fossilization",         desc: "Pinça dupla que petrifica" },
  { key: "sunflower", n: 4, name: "Sunflower (Girassol)",  desc: "Raio dourado em área (recarga 5s)" },
  { key: "daggers",   n: 5, name: "Adagas",                desc: "12 adagas guardiãs" },
  { key: "cloth",     n: 6, name: "Yggdra Cloth",          desc: "Armadura leve vestida + manoplas" },
  { key: "luminosity",n: 7, name: "Luminosity",            desc: "Esfera luminosa com anel" },
  { key: "pollen",    n: 8, name: "Pollen Garden",         desc: "Domo selado + Domínio (2 modos): voo, força e Trono do Rei" },
  { key: "pillow",    n: 9, name: "Travesseiro",           desc: "Modo descanso" },
];
const FORM_KEYS = FORMS.map((f) => f.key);

const BASE_SCALE = { [T.sunflower]: 2.2 };   // tamanho normal (igual ao BP)
function evoScale(e) {
  return e.getProperty("njking:evolved") === true ? (EVO_SCALE[e.typeId] ?? 1) : (BASE_SCALE[e.typeId] ?? 1);
}
function isEvolved(player) {
  return player.getDynamicProperty("njking:true") === true;
}

function findMine(player, types, except) {
  const tag = "owner_" + player.id;
  const found = [];
  for (const d of DIMS) {
    const dim = world.getDimension(d);
    for (const t of types) {
      for (const e of dim.getEntities({ type: t, tags: [tag] })) {
        if (!except || e.id !== except.id) found.push(e);
      }
    }
  }
  return found;
}

function bind(entity, player) {
  entity.addTag("owner_" + player.id);
  entity.getComponent("minecraft:tameable")?.tame(player);
}

function summon(dim, type, loc, player) {
  const e = dim.spawnEntity(type, loc);
  bind(e, player);
  return e;
}

function hasControlItem(player) {
  const inv = player.getComponent("minecraft:inventory").container;
  for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === CONTROL_ITEM) return true;
  return false;
}

function giveControlItem(player) {
  if (hasControlItem(player)) return;
  const item = new ItemStack(CONTROL_ITEM, 1);
  item.keepOnDeath = true;                  // não perde ao morrer
  item.lockMode = ItemLockMode.inventory;   // não dá para jogar fora
  item.nameTag = "§6Lança do King";
  item.setLore(["§7Usar: abre o menu de formas", "§7Agachar + usar: sobe na lança"]);
  player.getComponent("minecraft:inventory").container.addItem(item);
}

function removeControlItem(player) {
  const inv = player.getComponent("minecraft:inventory").container;
  for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === CONTROL_ITEM) inv.setItem(i, undefined);
}

function cushion(player, ticks) {
  try { player.addEffect("slow_falling", ticks, { showParticles: false }); } catch (err) { /* ignora */ }
}

// ------------------------------------------------------------------ luz (Luminosity)
const lights = new Map();   // id da esfera -> { dim, x, y, z }

function clearLight(id) {
  const l = lights.get(id);
  if (!l) return;
  try {
    const b = world.getDimension(l.dim).getBlock({ x: l.x, y: l.y, z: l.z });
    if (b && b.typeId.startsWith("minecraft:light_block")) b.setType("minecraft:air");
  } catch (err) { /* chunk descarregado */ }
  lights.delete(id);
}

function placeLight(block) {
  const tries = [
    () => block.setType("minecraft:light_block_15"),
    () => block.setPermutation(BlockPermutation.resolve("minecraft:light_block", { block_light_level: 15 })),
    () => block.setType("minecraft:light_block"),
  ];
  for (const t of tries) {
    try { t(); if (block.typeId.startsWith("minecraft:light_block")) return true; } catch (err) { /* tenta o próximo */ }
  }
  return false;
}

system.runInterval(() => {
  const seen = new Set();
  for (const d of DIMS) {
    const dim = world.getDimension(d);
    for (const orb of dim.getEntities({ type: T.orb })) {
      try {
        seen.add(orb.id);
        const l = orb.location;
        const pos = { x: Math.floor(l.x), y: Math.floor(l.y + 0.5), z: Math.floor(l.z) };
        const old = lights.get(orb.id);
        if (old && old.x === pos.x && old.y === pos.y && old.z === pos.z && old.dim === d) continue;
        const blk = dim.getBlock(pos);
        if (!blk || blk.typeId !== "minecraft:air") continue;
        clearLight(orb.id);
        if (placeLight(blk)) lights.set(orb.id, { dim: d, ...pos });
      } catch (err) { /* chunk descarregado */ }
    }
  }
  for (const id of [...lights.keys()]) if (!seen.has(id)) clearLight(id);
}, 4);


// ------------------------------------------------------------------ armadura vestida (Yggdra Cloth)
function isClothItem(it) { return !!it && (it.typeId === CLOTH_ITEM || it.typeId === CLOTH_TRUE); }

function equipCloth(player, evo) {
  const eq = player.getComponent("minecraft:equippable");
  if (!eq) return;
  const cur = eq.getEquipment(EquipmentSlot.Chest);
  if (cur && isClothItem(cur) && cur.typeId === (evo ? CLOTH_TRUE : CLOTH_ITEM)) return;   // já está certa
  if (cur && !isClothItem(cur)) {            // guarda o peitoral que o jogador usava
    const left = player.getComponent("minecraft:inventory").container.addItem(cur);
    if (left) player.dimension.spawnItem(left, player.location);
    player.sendMessage("§a[Yggdra Cloth] §7Seu peitoral foi guardado no inventário.");
  }
  const item = new ItemStack(evo ? CLOTH_TRUE : CLOTH_ITEM, 1);
  item.keepOnDeath = true;
  item.lockMode = ItemLockMode.slot;           // não sai do slot do peito
  item.nameTag = evo ? "§6Yggdra Cloth §e(Verdadeira)" : "§aYggdra Cloth";
  item.setLore(["§7Armadura leve do King", "§7Pulo duplo: voar (também no survival)", "§7Troque de forma para removê-la"]);
  eq.setEquipment(EquipmentSlot.Chest, item);
}

function unequipCloth(player) {
  const eq = player.getComponent("minecraft:equippable");
  if (!eq) return;
  if (isClothItem(eq.getEquipment(EquipmentSlot.Chest))) eq.setEquipment(EquipmentSlot.Chest, undefined);
}

// ------------------------------------------------------------------ voo da Yggdra Cloth (modo sobrevivência)
// Pulo duplo liga/desliga o voo. Espaço (segurado) sobe, agachar desce, sem nada fica parado no ar.
// Em criativo/espectador não faz nada (eles já voam). Sem dano de queda ao parar de voar.
const flyState = new Map();   // id do jogador -> { flying, lastJump, wasJumping }
const FLY_WINDOW = 10;        // ticks entre os dois toques do pulo
const FLY_UP = 0.30;          // blocos/tick subindo
const FLY_DOWN = -0.30;       // blocos/tick descendo

function isCreativeLike(player) {
  try {
    const gm = String(player.getGameMode()).toLowerCase();
    return gm === "creative" || gm === "spectator";
  } catch (err) { return false; }
}

function wearingCloth(player) {
  try { return isClothItem(player.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Chest)); }
  catch (err) { return false; }
}

function stopFlying(player, st, msg) {
  if (st.flying) {
    st.flying = false;
    try { player.removeEffect("levitation"); } catch (err) { /* ignora */ }
    cushion(player, 100);   // queda suave
    if (msg) player.onScreenDisplay.setActionBar(msg);
  }
}

system.runInterval(() => {
  const tick = system.currentTick;
  const online = new Set();
  for (const player of world.getAllPlayers()) {
    try {
      online.add(player.id);
      let st = flyState.get(player.id);
      if (!st) { st = { flying: false, lastJump: -100, wasJumping: false }; flyState.set(player.id, st); }
      const jumping = player.isJumping;

      // v1.4.0 — o voo também vale dentro do Domínio do Jardim (domo normal E
      // evoluído): pulo duplo liga/desliga, espaço sobe, agachar desce — igual ao da Yggdra Cloth
      const inDomain = domainOf(player) !== null;
      const canFly = wearingCloth(player) || inDomain;
      if (!canFly || isCreativeLike(player) || player.getComponent("minecraft:riding")) {
        stopFlying(player, st, "§7Voo desativado");
        st.wasJumping = jumping;
        continue;
      }

      // toque duplo no pulo
      if (jumping && !st.wasJumping && !player.isOnGround) {
        if (tick - st.lastJump <= FLY_WINDOW) {
          st.lastJump = -100;
          if (st.flying) stopFlying(player, st, "§7Voo desativado");
          else { st.flying = true; player.onScreenDisplay.setActionBar("§aVoo ativado §7(espaço sobe, agachar desce, pulo duplo desliga)"); }
        } else st.lastJump = tick;
      } else if (jumping && !st.wasJumping) {
        st.lastJump = tick;   // primeiro toque, ainda no chão
      }
      st.wasJumping = jumping;

      // proteção contra queda: com a armadura, qualquer queda rápida ganha queda lenta (sem dano ao pousar)
      if (!player.isOnGround && player.getVelocity().y < -0.5) player.addEffect("slow_falling", 60, { amplifier: 0, showParticles: false });

      if (!st.flying) continue;
      if (player.isOnGround) { stopFlying(player, st); continue; }   // pousou

      // controle vertical: persegue a velocidade desejada alternando levitação / queda lenta
      const target = jumping ? FLY_UP : (player.isSneaking ? FLY_DOWN : 0);
      const vy = player.getVelocity().y;
      if (vy < target - 0.03) {
        player.addEffect("levitation", 3, { amplifier: jumping ? 5 : 0, showParticles: false });
      } else {
        try { player.removeEffect("levitation"); } catch (err) { /* ignora */ }
      }
      player.addEffect("slow_falling", 10, { amplifier: 0, showParticles: false });   // sempre ativo: zera o dano de queda
      // partículas leves de folhas ao voar
      if (tick % 6 === 0) { const p = player.location; vfx(player.dimension, "minecraft:villager_happy", { x: p.x, y: p.y + 0.2, z: p.z }); }
    } catch (err) { /* jogador saiu */ }
  }
  for (const id of [...flyState.keys()]) if (!online.has(id)) flyState.delete(id);
}, 1);

// ------------------------------------------------------------------ efeitos visuais (anime)
function vfx(dim, name, loc) { try { dim.spawnParticle(name, loc); } catch (err) { /* partícula inexistente */ } }
function snd(dim, id, loc, volume, pitch) { try { dim.playSound(id, loc, { volume, pitch }); } catch (err) { /* ignora */ } }

// explosão de brilho + anel de pétalas na troca de forma
function transformBurst(player, evo) {
  const dim = player.dimension, p = player.location;
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    vfx(dim, "minecraft:totem_particle", { x: p.x + Math.cos(a) * 1.4, y: p.y + 0.2, z: p.z + Math.sin(a) * 1.4 });
    vfx(dim, "minecraft:end_rod", { x: p.x + Math.cos(a) * 0.8, y: p.y + 0.4 + (i % 4) * 0.45, z: p.z + Math.sin(a) * 0.8 });
  }
  for (let i = 0; i < 10; i++) vfx(dim, "minecraft:villager_happy", { x: p.x + (Math.random() - 0.5) * 2, y: p.y + Math.random() * 2.2, z: p.z + (Math.random() - 0.5) * 2 });
  snd(dim, "random.levelup", p, 0.7, evo ? 1.5 : 1.2);
  snd(dim, "beacon.power", p, 0.6, 1.9);
}

// brilho ambiente de cada forma (a cada 6 ticks)
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      const form = player.getDynamicProperty("njking:form");
      const dim = player.dimension, p = player.location;
      const mine = dim.getEntities({ tags: ["owner_" + player.id] });
      for (const e of mine) {
        if (!TYPES.includes(e.typeId)) continue;
        const l = e.location;
        if (e.typeId === T.pillow) {
          if (Math.random() < 0.35) vfx(dim, "minecraft:villager_happy", { x: l.x + (Math.random() - 0.5) * 1.1, y: l.y + 0.2 + Math.random() * 1.1, z: l.z + (Math.random() - 0.5) * 0.6 });
          if (Math.random() < 0.12) vfx(dim, "minecraft:heart_particle", { x: l.x, y: l.y + 1.3, z: l.z });
        } else if (e.typeId === T.sunflower) {
          if (Math.random() < 0.5) vfx(dim, "minecraft:totem_particle", { x: l.x + (Math.random() - 0.5), y: l.y + (2 + Math.random() * 3.3) * evoScale(e), z: l.z + (Math.random() - 0.5) });
        } else if (e.typeId === T.orb) {
          vfx(dim, "minecraft:end_rod", { x: l.x + (Math.random() - 0.5) * 0.9, y: l.y + 0.3 + (Math.random() - 0.5) * 0.9, z: l.z + (Math.random() - 0.5) * 0.9 });
        } else if (e.typeId === T.spear || e.typeId === T.fossil || e.typeId === DAGGER) {
          const v = e.getVelocity();
          if (Math.hypot(v.x, v.y, v.z) > 0.12) vfx(dim, "minecraft:end_rod", { x: l.x, y: l.y + 0.4, z: l.z });
        } else if (e.typeId === T.bear && Math.random() < 0.25) {
          vfx(dim, "minecraft:villager_happy", { x: l.x + (Math.random() - 0.5) * 2, y: l.y + 0.3 + Math.random() * 2.2, z: l.z + (Math.random() - 0.5) * 2 });
        }
      }
      if (form === "cloth") {      // folhas de Yggdra girando em volta do corpo
        const t = system.currentTick * 0.18;
        vfx(dim, "minecraft:totem_particle", { x: p.x + Math.cos(t) * 0.9, y: p.y + 0.3 + ((system.currentTick * 0.03) % 1.6), z: p.z + Math.sin(t) * 0.9 });
        if (Math.random() < 0.3) vfx(dim, "minecraft:villager_happy", { x: p.x + (Math.random() - 0.5) * 1.2, y: p.y + 1 + Math.random(), z: p.z + (Math.random() - 0.5) * 1.2 });
      }
    } catch (err) { /* chunk descarregado */ }
  }
}, 6);

// garante que a armadura só existe na forma Yggdra Cloth (morte, relogar, troca de dimensão...)
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      const form = player.getDynamicProperty("njking:form");
      if (form === "cloth" && hasControlItem(player)) equipCloth(player, isEvolved(player));
      else if (form !== "cloth") unequipCloth(player);
    } catch (err) { /* jogador saiu */ }
  }
}, 40);

// ------------------------------------------------------------------ troca de forma
function safeFront(player, dist) {
  const p = player.location;
  const yaw = player.getRotation().y * Math.PI / 180;
  const loc = { x: p.x - Math.sin(yaw) * dist, y: p.y, z: p.z + Math.cos(yaw) * dist };
  const b = player.dimension.getBlock(loc);
  const b2 = player.dimension.getBlock({ x: loc.x, y: loc.y + 1, z: loc.z });
  return (b && !b.isSolid && b2 && !b2.isSolid) ? loc : { x: p.x, y: p.y, z: p.z };
}

function groundBelow(dim, loc) {
  try {
    const hit = dim.getBlockFromRay({ x: loc.x, y: loc.y + 2, z: loc.z }, { x: 0, y: -1, z: 0 },
      { maxDistance: 8, includeLiquidBlocks: false });
    if (hit) return { x: loc.x, y: hit.block.location.y + 1, z: loc.z };
  } catch (err) { /* ignora */ }
  return loc;
}

// v1.2.0 — altura livre acima de um ponto (para o urso não nascer dentro de teto/árvore)
function clearAbove(dim, loc, h) {
  for (let i = 0; i < h; i++) {
    const b = dim.getBlock({ x: loc.x, y: loc.y + i, z: loc.z });
    if (!b || b.isSolid) return false;
  }
  return true;
}

// v1.4.0 — direção (horizontal, unitária) para onde o jogador está olhando
function viewDir2(player) {
  const yaw = player.getRotation().y * Math.PI / 180;
  return { x: -Math.sin(yaw), z: Math.cos(yaw) };
}
// o ponto (x, z) está dentro do cone de visão do jogador? (frente, ~60° para cada lado)
function inViewCone(p, dir, x, z) {
  const dx = x - p.x, dz = z - p.z;
  const d = Math.hypot(dx, dz);
  if (d < 0.001) return true;
  return (dx * dir.x + dz * dir.z) / d > 0.5;
}
// ponto DO LADO do jogador (perpendicular à visão), a dist blocos, com chão livre;
// se os dois lados falharem, tenta atrás. Nunca à frente, nunca em cima do dono.
function bearSideSpot(player, dist, evo) {
  const p = player.location;
  const dir = viewDir2(player);
  const side = { x: -dir.z, z: dir.x };   // perpendicular (lado direito)
  const H = evo ? 4 : 3;
  for (const s of [1, -1]) {
    const c = { x: p.x + side.x * s * dist, y: p.y, z: p.z + side.z * s * dist };
    const g = groundBelow(player.dimension, c);
    if (clearAbove(player.dimension, g, H)) return g;
  }
  const back = { x: p.x - dir.x * dist, y: p.y, z: p.z - dir.z * dist };
  const g2 = groundBelow(player.dimension, back);
  if (clearAbove(player.dimension, g2, H)) return g2;
  return null;
}

// v1.4.0 — ponto de surgimento do urso (a CAUSA RAIZ do "grudado na cara" que
// sobreviveu às v1.1.0–v1.3.0): o safeBearSpot tentava a FRENTE primeiro, e como
// TODAS as correções eram radiais (empurrar ao longo da direção urso→dono, ou
// devolver para um anel centrado no dono), o urso ficava para sempre no cone de
// visão — nascer na frente + ser empurrado para frente = grudado na cara, e o
// dh ~ 0 ainda empurrava PARA A FRENTE. O urso é gigante (2,1 blocos de altura,
// focinho a 2,4/4,1) e a câmera do celular é perto, então qualquer urso na
// frente domina a tela. Agora os candidatos são os LADOS primeiro (perpendicular
// à visão), depois ATRÁS, e nunca à frente — nem o anel de reserva entra no cone.
function safeBearSpot(player) {
  const evo = isEvolved(player);
  const R = evo ? 7 : 6;                    // focinho a 2,4/4,1 + folga de ~2 blocos
  const H = evo ? 4 : 3;                    // altura livre (urso tem 2,1 / 3,6 de altura)
  const p = player.location;
  const dir = viewDir2(player);
  const side = { x: -dir.z, z: dir.x };
  const cands = [
    { x: p.x + side.x * R, y: p.y, z: p.z + side.z * R },      // lado direito
    { x: p.x - side.x * R, y: p.y, z: p.z - side.z * R },      // lado esquerdo
    { x: p.x - dir.x * R, y: p.y, z: p.z - dir.z * R },        // atrás
  ];
  for (let k = 0; k < 8; k++) {
    const a = (k / 8) * Math.PI * 2;
    const cx = p.x + Math.cos(a) * R, cz = p.z + Math.sin(a) * R;
    if (inViewCone(p, dir, cx, cz)) continue;   // fora do cone de visão
    cands.push({ x: cx, y: p.y, z: cz });
  }
  for (const c of cands) {
    const g = groundBelow(player.dimension, c);
    if (clearAbove(player.dimension, g, H)) return g;
  }
  return groundBelow(player.dimension, cands[0]);   // último recurso: de lado, nunca em cima do dono
}

const FORM_MSG = {
  spear: "§6Forma 1: Lança Guardiã",
  guardian: "§2Forma 2: Guardian — Urso de Musgo",
  fossil: "§7Forma 3: Fossilization",
  sunflower: "§eForma 4: Sunflower",
  daggers: "§bForma 5: Adagas",
  cloth: "§aForma 6: Yggdra Cloth",
  luminosity: "§fForma 7: Luminosity",
  pollen: "§6Forma 8: Pollen Garden",
  pillow: "§dForma 9: Travesseiro",
};

function setMode(player, mode) {
  if (player.getComponent("minecraft:riding")) cushion(player, 200);   // evita queda se estiver montado
  cleanupQuake(player);   // v1.4.0 — trocar de forma desliga o Trono do Rei e restaura os blocos do terremoto
  const old = findMine(player, TYPES);
  if (mode !== "cloth") { try { unequipCloth(player); } catch (err) { /* ignora */ } }
  old.forEach((e) => { if (e.typeId === T.orb) clearLight(e.id); });
  old.forEach((e) => e.remove());                                       // some a forma anterior
  if (player.getDynamicProperty("njking:form") === "luminosity" && mode !== "luminosity") {
    try { player.removeEffect("night_vision"); } catch (err) { /* ignora */ }
  }
  const evo = isEvolved(player);
  const dim = player.dimension;
  const p = player.location;
  const spawned = [];
  const mk = (type, loc) => { const e = summon(dim, type, loc, player); spawned.push(e); return e; };

  switch (mode) {
    case "spear":
      mk(SPEAR, { x: p.x, y: p.y + 2, z: p.z });
      break;
    case "guardian":
      mk(T.bear, safeBearSpot(player));   // v1.2.0: 6 blocos (7 evoluído), nunca colado
      break;
    case "fossil":
      mk(T.fossil, { x: p.x, y: p.y + 2, z: p.z });
      break;
    case "sunflower":
      {
        const sf = mk(T.sunflower, groundBelow(dim, safeFront(player, 5)));
        if (sunCooldownLeft(player) > 0) setProp(sf, "njking:recharging", true);   // ainda recarregando
      }
      break;
    case "daggers":
      for (let i = 0; i < DAGGER_COUNT; i++) {
        const a = (i / DAGGER_COUNT) * Math.PI * 2;
        const dg = mk(DAGGER, { x: p.x + Math.cos(a) * 1.5, y: p.y + 1.5 + (i % 2) * 0.5, z: p.z + Math.sin(a) * 1.5 });
        dg.addTag("dslot_" + i);
      }
      break;
    case "cloth":
      equipCloth(player, evo);   // agora é armadura de verdade (segue o corpo e os braços)
      break;
    case "luminosity":
      mk(T.orb, { x: p.x, y: p.y + 2.5, z: p.z });
      break;
    case "pollen":
      {
        const dome = mk(T.dome, groundBelow(dim, p));   // o domo fica plantado onde foi ativado
        // v1.2.0 — escala visual acompanha o raio real da barreira (25 normal / 100
        // evoluído): o modelo tem raio ~8,2 blocos, então escala 3,05 / 12,2 via
        // component groups. Com True ligado o evento njking:evolve (disparado logo
        // abaixo) aplica a escala 12,2; sem True, aplica a escala 3,05 aqui.
        if (!evo) { try { dome.triggerEvent("njking:dome_normal"); } catch (err) { /* ignora */ } }
        player.sendMessage("§6[Chastiefol NJ] §fDomo selado: ninguém entra nem sai até você trocar de forma.");
        // v1.4.0 — Domínio do Jardim nos DOIS modos (normal 25 e evoluído 100):
        // dentro do domo tu voa com pulo duplo, fica muito mais forte, o chão é
        // indestrutível para quem está fora, os mobs não surgem lá dentro — e o
        // item "Poderes do Domínio" aparece no teu inventário para o Terremoto.
        player.sendMessage("§6[Domínio do Jardim] §fDentro do domo tu és o rei: voo, Força V, chão selado e mobs não surgem aqui. Usa o item §6Poderes do Domínio§f para o Terremoto.");
      }
      break;
    case "pillow":
      mk(T.pillow, { x: p.x, y: p.y + 0.7, z: p.z });
      break;
    default:
      return;
  }
  if (evo) spawned.forEach((e) => { try { e.triggerEvent("njking:evolve"); } catch (err) { /* ignora */ } });
  player.setDynamicProperty("njking:form", mode);
  transformBurst(player, evo);
  player.onScreenDisplay.setActionBar((FORM_MSG[mode] ?? "") + (evo ? " §6✦ Verdadeira" : ""));
}

// ------------------------------------------------------------------ menu de formas
const menuOpen = new Set();

async function showMenu(player, tries = 0) {
  const cur = player.getDynamicProperty("njking:form");
  const evo = isEvolved(player);
  const form = new ActionFormData()
    .title("§6Chastiefol NJ")
    .body("Escolha a forma da lança." + (evo ? "\n§6✦ Verdadeira Lança Espiritual ativa" : ""));
  for (const f of FORMS) form.button(`§l${f.n}ª — ${f.name}${cur === f.key ? " §2(ativa)" : ""}§r\n§8${f.desc}`);
  form.button(evo ? "§l10ª — True Spirit Spear\n§aATIVADA §8(toque para desativar)" : "§l10ª — True Spirit Spear\n§8Liberar o Tesouro Sagrado");
  const res = await form.show(player);
  if (res.canceled) {
    if (res.cancelationReason === FormCancelationReason.UserBusy && tries < 10) {
      await new Promise((r) => system.runTimeout(r, 10));
      return showMenu(player, tries + 1);
    }
    return;
  }
  if (res.selection < FORMS.length) {
    setMode(player, FORMS[res.selection].key);
  } else {
    const now = !isEvolved(player);
    player.setDynamicProperty("njking:true", now);
    player.sendMessage(now
      ? "§6[Chastiefol NJ] §eTesouro Sagrado liberado! §fAs formas agora são evoluídas."
      : "§6[Chastiefol NJ] §fVerdadeira Lança Espiritual desativada.");
    const f = player.getDynamicProperty("njking:form");
    if (FORM_KEYS.includes(f)) setMode(player, f);
  }
}

// Poema de boas-vindas no chat (aparece linha por linha ao entrar no mapa)
const POEM = [
  "§6§l✦ Chastiefol ✦",
  "§eDa lança que corta o vento,",
  "§enasce a luz do amanhecer;",
  "§eno musgo, no fóssil e no girassol,",
  "§edorme a força de quem soube crescer.",
  "§6Nove formas, um só coração,",
  "§6forjadas com fogo e devoção.",
  "§7— §f0neajx §7• baseado em §fEmbermora Studio",
];
function sendPoem(player) {
  POEM.forEach((line, i) => {
    system.runTimeout(() => {
      try { player.sendMessage(line); } catch (err) { /* jogador saiu */ }
    }, i * 30);
  });
}

// Mensagem de crédito ao entrar no mundo (e restaura a última forma)
world.afterEvents.playerSpawn.subscribe((ev) => {
  if (!ev.initialSpawn) return;
  const player = ev.player;
  system.runTimeout(() => {
    try {
      sendPoem(player);
      const f = player.getDynamicProperty("njking:form");
      if (hasControlItem(player) && FORM_KEYS.includes(f)) setMode(player, f);
    } catch (err) { /* jogador saiu */ }
  }, 60);
});

// Ao spawnar a lança (ovo ou /summon): vincula ao jogador mais próximo e dá o item
world.afterEvents.entitySpawn.subscribe((ev) => {
  try {
    const e = ev.entity;
    if (!TYPES.includes(e.typeId)) return;
    if (e.getTags().some((t) => t.startsWith("owner_"))) return;   // já veio do script
    const player = e.dimension.getPlayers({ location: e.location, closest: 1, maxDistance: 20 })[0];
    if (!player) { e.remove(); return; }
    if (e.typeId !== SPEAR) { e.remove(); return; }
    findMine(player, TYPES, e).forEach((o) => o.remove());       // só uma forma por vez
    bind(e, player);
    giveControlItem(player);
    player.setDynamicProperty("njking:form", "spear");
    if (isEvolved(player)) e.triggerEvent("njking:evolve");
    player.onScreenDisplay.setActionBar("§6Lança do King vinculada! Use o item para abrir o menu de formas.");
  } catch (err) { console.warn(err); }
});

// ------------------------------------------------------------------ v1.4.0 — Item "Poderes do Domínio" + Terremoto / Trono do Rei
// O item aparece no inventário enquanto o domo (Pollen Garden) está ativo, nos
// 2 modos. Usar abre o menu de poderes — por enquanto só o TERREMOTO:
// os blocos do chão ao redor do centro do domo sobem e flutuam, depois voltam
// ao chão, e um TRONO DE REI se ergue flutuando no centro do domo, onde o Jean
// pode sentar (assento montável quase invisível). Desligar o trono some com ele
// e o Jean desce com queda suave.
//
// Como funciona no Bedrock (limites honestos): não dá para "mover" blocos reais
// do terreno sem risco de destruir o mundo — então o terremoto move blocos REAIS
// por script (setBlock, guardando a permutação original de cada um e restaurando
// ao fim), e o trono é montado com blocos colocados no ar (só onde o bloco atual
// é ar, para não destruir construção) + um assento montável de escala 0,01. Se
// algo interromper no meio (troca de forma, morte, saída), a limpeza restaura
// tudo. O trono fica no centro do domo, flutuando a 10 blocos do chão.
function hasDomainItem(player) {
  const inv = player.getComponent("minecraft:inventory").container;
  for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === DOMAIN_ITEM) return true;
  return false;
}
function giveDomainItem(player) {
  if (hasDomainItem(player)) return;
  const item = new ItemStack(DOMAIN_ITEM, 1);
  item.keepOnDeath = true;
  item.lockMode = ItemLockMode.inventory;   // não dá para jogar fora
  item.nameTag = "§6Poderes do Domínio";
  item.setLore(["§7Usar: abre o menu de poderes do domo", "§7Terremoto: ergue o Trono do Rei"]);
  player.getComponent("minecraft:inventory").container.addItem(item);
}
function removeDomainItem(player) {
  const inv = player.getComponent("minecraft:inventory").container;
  for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === DOMAIN_ITEM) inv.setItem(i, undefined);
}

const QUAKE_RING = 16;         // blocos do chão que sobem no terremoto
const QUAKE_RING_R = 6;        // raio do anel ao redor do centro do domo
const QUAKE_HEIGHT = 8;        // altura que os blocos sobem
const QUAKE_RISE_TICKS = 40;   // ~2 s subindo
const QUAKE_HOLD_TICKS = 30;   // flutuando no alto
const QUAKE_FALL_TICKS = 40;   // ~2 s descendo de volta
const THRONE_HEIGHT = 10;      // altura do trono acima do chão do centro do domo
const quakeState = new Map();  // id do jogador -> { phase, tick, dim, domeId, center, groundY, ring, throne, seat, seatPos }

function blockTypeAt(dim, pos) {
  try { return dim.getBlock(pos)?.typeId; } catch (err) { return undefined; }
}
function setBlockPerm(dim, pos, perm) {
  try { dim.getBlock(pos)?.setPermutation(perm); return true; } catch (err) { return false; }
}
function setBlockAir(dim, pos) {
  try { dim.getBlock(pos)?.setType("minecraft:air"); return true; } catch (err) { return false; }
}
function setBlockType(dim, pos, typeId) {
  try { dim.getBlock(pos)?.setType(typeId); return true; } catch (err) { return false; }
}

// restaura tudo do terremoto/trono (blocos de volta ao chão, trono some, assento some)
function cleanupQuakeById(playerId) {
  const st = quakeState.get(playerId);
  if (!st) return false;
  const dim = st.dim;
  try {
    for (const rb of st.ring) {
      if (!rb.lost && blockTypeAt(dim, rb.cur) === rb.typeId) setBlockAir(dim, rb.cur);
      if (blockTypeAt(dim, rb.home) === "minecraft:air") setBlockPerm(dim, rb.home, rb.perm);
    }
    for (const tb of st.throne) {
      if (blockTypeAt(dim, tb.pos) === tb.typeId) setBlockAir(dim, tb.pos);
    }
    if (st.seat) { try { st.seat.remove(); } catch (err) { /* ignora */ } }
  } catch (err) { /* ignora */ }
  quakeState.delete(playerId);
  return true;
}
function cleanupQuake(player) {
  if (cleanupQuakeById(player.id)) { try { cushion(player, 100); } catch (err) { /* ignora */ } }
}
function quakeOff(player) {
  if (!quakeState.has(player.id)) return;
  cleanupQuake(player);
  player.sendMessage("§6[Trono do Rei] §fO trono se desfez e os blocos voltaram ao chão.");
}

// trono de rei flutuante no centro do domo: base dourada 3x3, assento de quartzo,
// encosto dourado atrás e lanternas do mar nas pontas. Só coloca bloco onde o
// atual é ar (não destrói construção). Devolve os blocos colocados + a posição do assento.
function buildThrone(dim, center, groundY) {
  const y0 = groundY + THRONE_HEIGHT;
  const cx = Math.floor(center.x), cz = Math.floor(center.z);
  const layout = [];
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++)
    layout.push({ pos: { x: cx + dx, y: y0, z: cz + dz }, type: "minecraft:gold_block" });
  layout.push({ pos: { x: cx, y: y0 + 1, z: cz }, type: "minecraft:quartz_block" });       // assento
  layout.push({ pos: { x: cx - 1, y: y0 + 1, z: cz }, type: "minecraft:gold_block" });     // braço esquerdo
  layout.push({ pos: { x: cx + 1, y: y0 + 1, z: cz }, type: "minecraft:gold_block" });     // braço direito
  layout.push({ pos: { x: cx - 1, y: y0 + 1, z: cz - 1 }, type: "minecraft:gold_block" }); // encosto
  layout.push({ pos: { x: cx, y: y0 + 1, z: cz - 1 }, type: "minecraft:gold_block" });
  layout.push({ pos: { x: cx + 1, y: y0 + 1, z: cz - 1 }, type: "minecraft:gold_block" });
  layout.push({ pos: { x: cx, y: y0 + 2, z: cz - 1 }, type: "minecraft:gold_block" });     // topo do encosto
  layout.push({ pos: { x: cx - 1, y: y0 + 2, z: cz - 1 }, type: "minecraft:sea_lantern" }); // luz esquerda
  layout.push({ pos: { x: cx + 1, y: y0 + 2, z: cz - 1 }, type: "minecraft:sea_lantern" }); // luz direita
  const placed = [];
  for (const b of layout) {
    if (blockTypeAt(dim, b.pos) === "minecraft:air" && setBlockType(dim, b.pos, b.type)) {
      placed.push({ pos: b.pos, typeId: b.type });
    }
  }
  return { placed, seatPos: { x: cx + 0.5, y: y0 + 1.4, z: cz + 0.5 } };
}

function quakeStart(player) {
  if (quakeState.has(player.id)) { player.sendMessage("§6[Trono do Rei] §fO terremoto já está ativo."); return; }
  if (player.getDynamicProperty("njking:form") !== "pollen") {
    player.sendMessage("§6[Domínio do Jardim] §fAtiva o Jardim de Pólen primeiro para usar o Terremoto.");
    return;
  }
  const dome = findDome(player);
  if (!dome || !insideDome(dome, player.location)) {
    player.sendMessage("§6[Domínio do Jardim] §fEntra dentro do domo para usar o Terremoto.");
    return;
  }
  const dim = player.dimension;
  const c = dome.location;
  // anel de blocos do chão que vão subir: 16 blocos ao redor do centro
  const ring = [];
  for (let k = 0; k < QUAKE_RING; k++) {
    const a = (k / QUAKE_RING) * Math.PI * 2;
    const gx = Math.floor(c.x + Math.cos(a) * QUAKE_RING_R);
    const gz = Math.floor(c.z + Math.sin(a) * QUAKE_RING_R);
    const top = groundBelow(dim, { x: gx, y: c.y + 2, z: gz });
    const g = { x: top.x, y: top.y - 1, z: top.z };
    const b = dim.getBlock(g);
    if (!b || b.typeId === "minecraft:air" || b.typeId === "minecraft:bedrock") continue;
    ring.push({ home: { x: g.x, y: g.y, z: g.z }, perm: b.permutation, typeId: b.typeId, cur: { x: g.x, y: g.y, z: g.z }, lost: false });
  }
  if (!ring.length) { player.sendMessage("§6[Trono do Rei] §fNão achei chão firme ao redor para o terremoto."); return; }
  // o trono fica 10 blocos acima do chão REAL ao redor do centro (não do centro
  // do domo, que pode ter sido ativado no ar enquanto o Jean voava)
  const groundY = ring[0].home.y;
  quakeState.set(player.id, { phase: "rise", tick: 0, dim, domeId: dome.id, center: { x: c.x, y: c.y, z: c.z }, groundY, ring, throne: [], seat: null, seatPos: null });
  snd(dim, "random.explode", player.location, 1.5, 0.5);
  snd(dim, "ambient.weather.thunder", player.location, 1.0, 0.7);
  player.sendMessage("§6⛰ TERREMOTO! §fO chão está subindo...");
}

// o terremoto roda aqui, 1 tick por vez: sobe, flutua, desce e ergue o trono
system.runInterval(() => {
  for (const [playerId, st] of [...quakeState.entries()]) {
    const player = world.getAllPlayers().find((p) => p.id === playerId);
    const dome = player ? findDome(player) : undefined;
    if (!player || player.getDynamicProperty("njking:form") !== "pollen" || !dome || dome.id !== st.domeId) {
      cleanupQuakeById(playerId);   // domo sumiu / trocou de forma / jogador saiu
      continue;
    }
    const dim = st.dim;
    st.tick++;
    try {
      if (st.phase === "rise") {
        if (st.tick % 2 === 0) {
          for (const rb of st.ring) {
            if (rb.lost) continue;
            if (rb.cur.y - rb.home.y >= QUAKE_HEIGHT) continue;
            if (blockTypeAt(dim, rb.cur) === rb.typeId) setBlockAir(dim, rb.cur);
            else { rb.lost = true; continue; }
            rb.cur = { x: rb.cur.x, y: rb.cur.y + 1, z: rb.cur.z };
            setBlockPerm(dim, rb.cur, rb.perm);
            if (st.tick % 6 === 0) vfx(dim, "minecraft:villager_happy", { x: rb.cur.x + 0.5, y: rb.cur.y + 0.5, z: rb.cur.z + 0.5 });
          }
        }
        if (st.tick >= QUAKE_RISE_TICKS) { st.phase = "hold"; st.tick = 0; }
      } else if (st.phase === "hold") {
        if (st.tick % 4 === 0) {
          for (const rb of st.ring) {
            if (rb.lost) continue;
            vfx(dim, "minecraft:totem_particle", { x: rb.cur.x + 0.5, y: rb.cur.y + 0.5, z: rb.cur.z + 0.5 });
          }
        }
        if (st.tick >= QUAKE_HOLD_TICKS) {
          // ergue o trono no centro do domo
          const built = buildThrone(dim, st.center, st.groundY);
          st.throne = built.placed;
          const seat = dim.spawnEntity(T.seat, built.seatPos);
          bind(seat, player);
          st.seat = seat;
          st.seatPos = built.seatPos;
          st.phase = "fall";
          st.tick = 0;
          snd(dim, "beacon.power", built.seatPos, 1.5, 1.2);
          snd(dim, "random.levelup", built.seatPos, 1.0, 1.0);
          player.sendMessage("§6👑 O Trono do Rei se ergueu! §fTu vais sentar nele agora — usa o item §6Poderes do Domínio§f para desligar quando quiser.");
          system.runTimeout(() => {
            try {
              const st2 = quakeState.get(playerId);
              if (!st2 || !st2.seat) return;
              st2.seat.getComponent("minecraft:rideable")?.addRider(player);
            } catch (err) { /* ignora */ }
          }, 10);
        }
      } else if (st.phase === "fall") {
        if (st.tick % 2 === 0) {
          let done = true;
          for (const rb of st.ring) {
            if (rb.lost) continue;
            if (rb.cur.y - rb.home.y <= 0) continue;
            done = false;
            if (blockTypeAt(dim, rb.cur) === rb.typeId) setBlockAir(dim, rb.cur);
            else { rb.lost = true; continue; }
            rb.cur = { x: rb.cur.x, y: rb.cur.y - 1, z: rb.cur.z };
            setBlockPerm(dim, rb.cur, rb.perm);
          }
          if (done || st.tick >= QUAKE_FALL_TICKS) {
            for (const rb of st.ring) {
              if (rb.lost) continue;
              if (blockTypeAt(dim, rb.cur) === rb.typeId) setBlockAir(dim, rb.cur);
              if (blockTypeAt(dim, rb.home) === "minecraft:air") setBlockPerm(dim, rb.home, rb.perm);
            }
            st.phase = "throne";
            st.tick = 0;
            snd(dim, "random.explode", player.location, 1.0, 0.8);
            player.sendMessage("§6[Trono do Rei] §fOs blocos voltaram ao chão — e tu ficas sentado no teu trono. 👑");
          }
        }
      } else if (st.phase === "throne") {
        // mantém o assento flutuando no lugar (a física não o derruba, mas garante)
        if (st.seat) {
          try { st.seat.teleport(st.seatPos); } catch (err) { /* assento sumiu */ }
          if (st.tick % 20 === 0) vfx(dim, "minecraft:totem_particle", { x: st.seatPos.x, y: st.seatPos.y + 1, z: st.seatPos.z });
        }
      }
    } catch (err) { cleanupQuakeById(playerId); }
  }
}, 1);

async function showDomainMenu(player) {
  const active = quakeState.has(player.id);
  const form = new ActionFormData()
    .title("§6Poderes do Domínio")
    .body(active
      ? "O Trono do Rei está erguido no centro do domo. Tu és o rei aqui dentro."
      : "Dentro do domo, tu és o rei. Escolhe um poder do domínio.");
  form.button(active ? "§lDesligar o Trono\n§8O trono some e tu desces" : "§l⛰ Terremoto — Trono do Rei\n§8Os blocos sobem, flutuam e formam o teu trono");
  form.button("§l⚡ Mais poderes\n§8Em breve");
  const res = await form.show(player);
  if (res.canceled) return;
  if (res.selection === 0) {
    if (active) quakeOff(player);
    else quakeStart(player);
  }
}

// Usar o item: abre o menu de formas; agachado, sobe na lança
world.afterEvents.itemUse.subscribe((ev) => {
  // v1.4.0 — item "Poderes do Domínio": abre o menu de poderes do domo
  if (ev.itemStack?.typeId === DOMAIN_ITEM) {
    const player = ev.source;
    try {
      if (player.getDynamicProperty("njking:form") !== "pollen" || !findDome(player)) {
        player.sendMessage("§6[Domínio do Jardim] §fAtiva o Jardim de Pólen primeiro para usar os Poderes do Domínio.");
        return;
      }
      showDomainMenu(player).catch((err) => console.warn(err));
    } catch (err) { console.warn(err); }
    return;
  }
  if (ev.itemStack?.typeId !== CONTROL_ITEM) return;
  const player = ev.source;
  try {
    if (player.isSneaking) {                 // agachado + usar: sobe na lança
      if (player.getComponent("minecraft:riding")) return;
      let spear = findMine(player, [SPEAR])[0];
      if (!spear) { setMode(player, "spear"); }
      system.runTimeout(() => {
        try {
          spear = findMine(player, [SPEAR])[0];
          if (!spear) return;
          const p = player.location;
          spear.teleport({ x: p.x, y: p.y, z: p.z });
          spear.getComponent("minecraft:rideable")?.addRider(player);
        } catch (err) { console.warn(err); }
      }, 2);
      return;
    }
    if (menuOpen.has(player.id)) return;
    menuOpen.add(player.id);
    showMenu(player).catch((err) => console.warn(err)).finally(() => menuOpen.delete(player.id));
  } catch (err) { console.warn(err); }
});

// ------------------------------------------------------------------ habilidades
// 3. Fossilization: quem é perfurado fica petrificado
function petrify(target, ticks) {
  const eff = ["slowness", "weakness", "mining_fatigue", "jump_boost"];
  for (const id of eff) { try { target.addEffect(id, ticks, { amplifier: 250, showParticles: false }); } catch (err) { /* ignora */ } }
  try {
    const l = target.location;
    for (let i = 0; i < 14; i++) {
      target.dimension.spawnParticle("minecraft:basic_smoke_particle",
        { x: l.x + (Math.random() - 0.5) * 1.2, y: l.y + Math.random() * 1.8, z: l.z + (Math.random() - 0.5) * 1.2 });
    }
    target.dimension.playSound("dig.stone", l, { volume: 1.2, pitch: 0.7 });
  } catch (err) { /* ignora */ }
}

world.afterEvents.entityHurt.subscribe((ev) => {
  try {
    const att = ev.damageSource.damagingEntity;
    if (!att || att.typeId !== T.fossil) return;
    petrify(ev.hurtEntity, att.getProperty("njking:evolved") === true ? 240 : 120);
  } catch (err) { /* ignora */ }
});

// 3. Fossilization: mob morto pela lança vira pedra (estátua de pedra no lugar onde morreu)
world.afterEvents.entityDie.subscribe((ev) => {
  try {
    const killer = ev.damageSource.damagingEntity;
    if (!killer || killer.typeId !== T.fossil) return;
    const dead = ev.deadEntity;
    if (!dead || dead.typeId === "minecraft:player") return;
    const dim = dead.dimension;
    const loc = dead.location;
    let h = 1;
    try { h = Math.ceil(dead.getHeadLocation().y - loc.y); } catch (err) { /* ignora */ }
    h = Math.max(1, Math.min(4, h));
    const bx = Math.floor(loc.x), by = Math.floor(loc.y), bz = Math.floor(loc.z);
    system.run(() => {
      try {
        for (let i = 0; i < h; i++) {
          const b = dim.getBlock({ x: bx, y: by + i, z: bz });
          if (b && (b.isAir || b.isLiquid)) b.setType("minecraft:stone");
        }
        for (let i = 0; i < 16; i++) {
          dim.spawnParticle("minecraft:basic_smoke_particle",
            { x: loc.x + (Math.random() - 0.5) * 1.2, y: loc.y + Math.random() * 1.8, z: loc.z + (Math.random() - 0.5) * 1.2 });
        }
        dim.playSound("dig.stone", loc, { volume: 1.3, pitch: 0.6 });
      } catch (err) { /* ignora */ }
    });
  } catch (err) { /* ignora */ }
});

// 2. Guardian: IMORTAL. Nada machuca o urso (o damage_sensor bloqueia tudo); aqui ficam as redes de segurança
function healBear(e) {
  try {
    const h = e.getComponent("minecraft:health");
    if (h && h.currentValue < h.effectiveMax) h.resetToMaxValue();
  } catch (err) { /* ignora */ }
}

world.afterEvents.entityHurt.subscribe((ev) => {
  if (ev.hurtEntity?.typeId === T.bear) healBear(ev.hurtEntity);
});

// se por algum motivo o urso morrer (ex.: /kill), ele é refeito no mesmo lugar enquanto a forma Guardian estiver ativa
const bearRespawnCool = new Map();   // id do dono -> tick liberado para refazer
world.afterEvents.entityDie.subscribe((ev) => {
  try {
    const dead = ev.deadEntity;
    if (dead.typeId !== T.bear) return;
    const tag = dead.getTags().find((t) => t.startsWith("owner_"));
    const owner = tag ? world.getAllPlayers().find((pl) => "owner_" + pl.id === tag) : undefined;
    if (!owner || owner.getDynamicProperty("njking:form") !== "guardian") return;
    if (system.currentTick < (bearRespawnCool.get(owner.id) ?? 0)) return;
    bearRespawnCool.set(owner.id, system.currentTick + 20);
    let loc, dim;
    try { loc = { x: dead.location.x, y: dead.location.y, z: dead.location.z }; dim = dead.dimension; } catch (err) { loc = undefined; dim = undefined; }
    system.run(() => {
      try {
        if (findMine(owner, [T.bear]).length) return;
        const where = loc && dim && loc.y > -58 ? { d: dim, l: loc } : { d: owner.dimension, l: safeBearSpot(owner) };
        const bear = summon(where.d, T.bear, where.l, owner);
        if (isEvolved(owner)) bear.triggerEvent("njking:evolve");
      } catch (err) { /* ignora */ }
    });
  } catch (err) { /* ignora */ }
});

// cura total a cada 5 ticks e resgata do vazio
system.runInterval(() => {
  for (const d of DIMS) {
    for (const bear of world.getDimension(d).getEntities({ type: T.bear })) {
      try {
        healBear(bear);
        if (bear.location.y < -58) {
          const tag = bear.getTags().find((t) => t.startsWith("owner_"));
          const owner = tag ? world.getAllPlayers().find((pl) => "owner_" + pl.id === tag) : undefined;
          if (owner) bear.teleport(safeBearSpot(owner), { dimension: owner.dimension });   // v1.2.0: nunca em cima do dono
        }
      } catch (err) { /* chunk descarregado */ }
    }
  }
}, 5);

// 4. Sunflower: UM raio dourado em área (recarga de 5 s — v1.1.0: era 30 s)
const SUN_COOLDOWN_MS = 5000;
const SUN_CHARGE_TICKS = 30;          // 1,5 s de carga antes do raio cair
const sunBusy = new Set();            // girassóis que estão carregando
const sunFocus = new Map();           // id do dono -> { id, until }  (alvo que ele atacou / que o atacou)

// partícula dourada (usa a do RP; se falhar, cai para end_rod)
function beamParticle(dim, pos) {
  try { dim.spawnParticle("njking:sun_beam", pos); }
  catch (err) { try { dim.spawnParticle("minecraft:end_rod", pos); } catch (e2) { /* ignora */ } }
}

// muda uma propriedade do girassol (setProperty; se não existir, usa o evento equivalente)
function setProp(e, name, val) {
  try { e.setProperty(name, val); return; } catch (err) { /* tenta pelo evento */ }
  try { e.triggerEvent(`njking:${name.split(":")[1]}_${val ? "on" : "off"}`); } catch (err) { /* ignora */ }
}

function sunCooldownLeft(player) {
  const until = player.getDynamicProperty("njking:sun_cd");
  return typeof until === "number" ? Math.max(0, until - Date.now()) : 0;
}

const SF_HEAD_Y = 4.5;      // altura do centro da flor (blocos, antes da escala)

function aimAngles(from, to) {
  const dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
  return { yaw: Math.atan2(-dx, dz) * 180 / Math.PI, pitch: Math.atan2(-dy, Math.hypot(dx, dz)) * 180 / Math.PI };
}

// posição do centro da flor (um pouco à frente, na direção em que ela olha)
function sunHead(sf) {
  const sc = evoScale(sf), l = sf.location;
  const yaw = sf.getRotation().y * Math.PI / 180;
  return { x: l.x - Math.sin(yaw) * 0.5 * sc, y: l.y + SF_HEAD_Y * sc, z: l.z + Math.cos(yaw) * 0.5 * sc };
}

function distToSegment(p, a, b) {
  const abx = b.x - a.x, aby = b.y - a.y, abz = b.z - a.z;
  const apx = p.x - a.x, apy = p.y - a.y, apz = p.z - a.z;
  const len2 = abx * abx + aby * aby + abz * abz || 1;
  const t = Math.max(0, Math.min(1, (apx * abx + apy * aby + apz * abz) / len2));
  return Math.hypot(p.x - (a.x + abx * t), p.y - (a.y + aby * t), p.z - (a.z + abz * t));
}

function entOk(e) {
  try {
    e.location;
    const h = e.getComponent("minecraft:health");
    return !h || h.currentValue > 0;
  } catch (err) { return false; }
}

// guarda quem o dono atacou (ou quem o atacou) para o girassol mirar
world.afterEvents.entityHurt.subscribe((ev) => {
  try {
    const att = ev.damageSource.damagingEntity, vic = ev.hurtEntity;
    if (!att || !vic || vic.typeId.startsWith("njking:") || att.typeId.startsWith("njking:")) return;
    if (att.typeId === "minecraft:player" && vic.typeId !== "minecraft:player") {
      sunFocus.set(att.id, { id: vic.id, until: system.currentTick + 240 });
    } else if (vic.typeId === "minecraft:player" && att.typeId !== "minecraft:player") {
      sunFocus.set(vic.id, { id: att.id, until: system.currentTick + 240 });
    }
  } catch (err) { /* ignora */ }
});

// escolhe o alvo: 1º o que o dono atacou / que o atacou, 2º o monstro hostil mais próximo
function pickSunTarget(sf, player, range) {
  const dim = sf.dimension;
  const focus = sunFocus.get(player.id);
  if (focus && focus.until > system.currentTick) {
    const f = dim.getEntities({ location: sf.location, maxDistance: range }).find((e) => e.id === focus.id);
    if (f && entOk(f)) return f;
  }
  let best = null, bd = Infinity;
  for (const t of dim.getEntities({ location: sf.location, maxDistance: range, families: ["monster"] })) {
    if (!entOk(t)) continue;
    const d = Math.hypot(t.location.x - sf.location.x, t.location.z - sf.location.z);
    if (d < bd) { bd = d; best = t; }
  }
  return best;
}

function ring(dim, c, r, n, y) {
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    beamParticle(dim, { x: c.x + Math.cos(a) * r, y, z: c.z + Math.sin(a) * r });
  }
}

// o raio sai da cabeça do girassol, desce até o alvo e explode em área
function fireSunRay(sf, player, aim, target, evo) {
  const dim = sf.dimension;
  const R = evo ? 11 : 7;
  const dmg = evo ? 500 : 200;        // dano fixo
  const pct = evo ? 0.9 : 0.5;          // + % da vida máxima (derruba até mobs fortes)
  const head = sunHead(sf);
  const hit0 = { x: aim.x, y: aim.y + 0.9, z: aim.z };
  const ang = aimAngles(head, hit0);
  const len = Math.min(95, Math.hypot(hit0.x - head.x, hit0.y - head.y, hit0.z - head.z) + 1.2);
  try { sf.teleport(sf.location, { rotation: { x: ang.pitch, y: ang.yaw } }); } catch (err) { /* ignora */ }
  // 1) o feixe (modelo) sai da flor
  try {
    const beam = dim.spawnEntity("njking:sun_beam", head);
    try { beam.teleport(head, { rotation: { x: ang.pitch, y: ang.yaw } }); } catch (err) { /* ignora */ }
    setProp(beam, "njking:pitch", Math.max(-90, Math.min(90, ang.pitch)));
    setProp(beam, "njking:len", len);
    setProp(beam, "njking:wide", evo ? 1.7 : 1);
    if (evo) setProp(beam, "njking:evolved", true);
  } catch (err) { console.warn("sun_beam: " + err); }
  // 2) explosão dourada no ponto de impacto
  const g = groundBelow(dim, aim);
  const base = Math.abs(g.y - aim.y) < 12 ? { x: aim.x, y: g.y, z: aim.z } : { x: aim.x, y: aim.y, z: aim.z };
  try {
    const plume = dim.spawnEntity("njking:sun_ray", base);
    if (evo) plume.triggerEvent("njking:evolve");
  } catch (err) { console.warn("sun_ray: " + err); }
  try {
    dim.playSound("beacon.power", head, { volume: 3, pitch: 1.5 });
    dim.playSound("random.explode", base, { volume: 1.6, pitch: 0.7 });
    dim.playSound("ambient.weather.thunder", base, { volume: 1.2, pitch: 1.6 });
    dim.spawnParticle("minecraft:huge_explosion_emitter", base);
    for (let i = 0; i < 3; i++) ring(dim, base, R * (0.4 + i * 0.3), 28, base.y + 0.3);
    for (let i = 0; i < 24; i++) beamParticle(dim, { x: head.x + (Math.random() - 0.5), y: head.y + (Math.random() - 0.5), z: head.z + (Math.random() - 0.5) });
  } catch (err) { /* ignora */ }
  // luz temporária no impacto
  try {
    const blk = dim.getBlock({ x: Math.floor(base.x), y: Math.floor(base.y) + 1, z: Math.floor(base.z) });
    if (blk && blk.typeId === "minecraft:air" && placeLight(blk)) {
      const pos = blk.location;
      system.runTimeout(() => {
        try { const b = dim.getBlock(pos); if (b && b.typeId.startsWith("minecraft:light_block")) b.setType("minecraft:air"); } catch (err) { /* ignora */ }
      }, 30);
    }
  } catch (err) { /* ignora */ }
  // 3) dano: ao longo do feixe (60%) e em área no impacto (100%)
  system.runTimeout(() => {
    try {
      const wid = evo ? 2.2 : 1.4;
      const hits = new Map();
      const mid = { x: (head.x + hit0.x) / 2, y: (head.y + hit0.y) / 2, z: (head.z + hit0.z) / 2 };
      for (const t of dim.getEntities({ location: mid, maxDistance: len / 2 + wid + 2, families: ["monster"] })) {
        const c = { x: t.location.x, y: t.location.y + 1, z: t.location.z };
        if (distToSegment(c, head, hit0) <= wid) hits.set(t.id, { t, k: 0.6 });
      }
      for (const t of dim.getEntities({ location: base, maxDistance: R, families: ["monster"] })) hits.set(t.id, { t, k: 1 });
      if (target && entOk(target)) {
        const tl = target.location;
        if (Math.hypot(tl.x - base.x, tl.z - base.z) <= R + 1) hits.set(target.id, { t: target, k: 1 });
      }
      for (const { t, k } of hits.values()) {
        if (t.typeId === "minecraft:player" || t.typeId.startsWith("njking:")) continue;
        try {
          let mx = 0;
          try { mx = t.getComponent("minecraft:health")?.effectiveMax ?? 0; } catch (e0) { /* ignora */ }
          t.applyDamage((dmg + mx * pct) * k, { cause: "magic", damagingEntity: sf });
          const tl = t.location;
          const dx = tl.x - base.x, dz = tl.z - base.z, d = Math.hypot(dx, dz) || 1;
          try { t.applyKnockback(dx / d, dz / d, 1.6 * k * (1 - Math.min(1, d / R) * 0.6), 0.9); } catch (e2) { /* ignora */ }
          for (let i = 0; i < 10; i++) beamParticle(dim, { x: tl.x + (Math.random() - 0.5), y: tl.y + Math.random() * 2, z: tl.z + (Math.random() - 0.5) });
        } catch (err) { /* ignora */ }
      }
    } catch (err) { /* ignora */ }
  }, 3);
  setProp(sf, "njking:recharging", true);
  system.runTimeout(() => { setProp(sf, "njking:attacking", false); }, 24);
}

// carga: energia sobe para a cabeça e o chão do alvo mostra a área do raio
function startSun(sf, player, target, evo) {
  sunBusy.add(sf.id);
  player.setDynamicProperty("njking:sun_cd", Date.now() + SUN_COOLDOWN_MS);   // a recarga começa já
  setProp(sf, "njking:attacking", true);
  const dim = sf.dimension;
  const sc = evoScale(sf);
  const R = evo ? 11 : 7;
  let aim = { x: target.location.x, y: target.location.y, z: target.location.z };
  try { player.onScreenDisplay.setActionBar("§e☀ O Girassol está carregando o raio..."); } catch (err) { /* ignora */ }
  try { dim.playSound("beacon.activate", sf.location, { volume: 3, pitch: 1.3 }); } catch (err) { /* ignora */ }
  let t = 0;
  const handle = system.runInterval(() => {
    t += 2;
    try {
      if (entOk(target)) aim = { x: target.location.x, y: target.location.y, z: target.location.z };
      const sl = sf.location;
      const ang = aimAngles(sunHead(sf), { x: aim.x, y: aim.y + 0.9, z: aim.z });
      try { sf.teleport(sl, { rotation: { x: ang.pitch, y: ang.yaw } }); } catch (err) { /* ignora */ }
      const head = sunHead(sf);
      // energia subindo para a cabeça
      for (let i = 0; i < 8; i++) {
        const a = Math.random() * Math.PI * 2, r = (2 + Math.random() * 3.5) * sc * 0.6;
        beamParticle(dim, { x: head.x + Math.cos(a) * r, y: head.y + (Math.random() - 0.5) * sc * 0.8, z: head.z + Math.sin(a) * r });
      }
      // área de impacto no chão (anel que fecha até o raio cair)
      if (t % 4 === 0) {
        const gy = groundBelow(dim, aim).y + 0.2;
        ring(dim, aim, R, 36, gy);
        ring(dim, aim, R * (1 - t / SUN_CHARGE_TICKS), 20, gy);
      }
      if (t >= SUN_CHARGE_TICKS) {
        system.clearRun(handle);
        sunBusy.delete(sf.id);
        fireSunRay(sf, player, aim, target, evo);
      }
    } catch (err) {              // girassol sumiu (troca de forma) – cancela a carga
      system.clearRun(handle);
      sunBusy.delete(sf.id);
    }
  }, 2);
}

// procura alvos (hostil ou o que o dono atacou) a cada meio segundo
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      if (sunCooldownLeft(player) > 0) continue;
      const dim = player.dimension;
      for (const sf of dim.getEntities({ type: T.sunflower, tags: ["owner_" + player.id] })) {
        if (sunBusy.has(sf.id)) continue;
        const evo = sf.getProperty("njking:evolved") === true;
        const target = pickSunTarget(sf, player, evo ? 52 : 36);
        if (target) startSun(sf, player, target, evo);
      }
    } catch (err) { /* ignora */ }
  }
}, 10);

// aviso de recarga (barra de ação) e "flor pronta" quando acabar os 5 s
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      if (player.getDynamicProperty("njking:form") !== "sunflower") continue;
      const left = sunCooldownLeft(player);
      for (const sf of player.dimension.getEntities({ type: T.sunflower, tags: ["owner_" + player.id] })) {
        if (sunBusy.has(sf.id)) continue;
        if (left > 0) {
          player.onScreenDisplay.setActionBar(`§e☀ Girassol recarregando: §f${Math.ceil(left / 1000)}s`);
        } else if (sf.getProperty("njking:recharging") === true) {
          setProp(sf, "njking:recharging", false);
          player.onScreenDisplay.setActionBar("§6☀ Girassol pronto! §fO próximo inimigo leva o raio.");
          try { sf.dimension.playSound("random.levelup", sf.location, { volume: 1.5, pitch: 1.5 }); } catch (err) { /* ignora */ }
        }
      }
    } catch (err) { /* ignora */ }
  }
}, 20);

// Pollen Garden: "farinha de osso" automática dentro do domo (grama, flores e plantações crescem)
const CROP_IDS = new Set(["minecraft:wheat", "minecraft:carrots", "minecraft:potatoes", "minecraft:beetroot",
                          "minecraft:melon_stem", "minecraft:pumpkin_stem"]);
const FLOWER_IDS = ["minecraft:poppy", "minecraft:dandelion", "minecraft:azure_bluet", "minecraft:cornflower",
                    "minecraft:oxeye_daisy", "minecraft:allium", "minecraft:red_tulip", "minecraft:pink_tulip",
                    "minecraft:orange_tulip", "minecraft:white_tulip", "minecraft:blue_orchid"];
const GRASS_IDS = ["minecraft:short_grass", "minecraft:tallgrass"];

function placeFirst(block, ids) {
  for (const id of ids) {
    try { block.setPermutation(BlockPermutation.resolve(id)); return true; } catch (err) { /* id inválido nesta versão */ }
  }
  return false;
}

function growInside(dome, r, evo) {
  const dim = dome.dimension;
  const c = dome.location;
  const tries = evo ? 32 : 20;   // v1.4.0 — flores/plantas crescem bem mais rápido no domínio (era 16/8)
  for (let n = 0; n < tries; n++) {
    const a = Math.random() * Math.PI * 2, d = Math.sqrt(Math.random()) * (r - 1);
    const x = Math.floor(c.x + Math.cos(a) * d), z = Math.floor(c.z + Math.sin(a) * d);
    for (let y = Math.floor(c.y) + 4; y >= Math.floor(c.y) - 4; y--) {
      try {
        const b = dim.getBlock({ x, y, z });
        const below = dim.getBlock({ x, y: y - 1, z });
        if (!b || !below) break;
        let done = false;
        if (CROP_IDS.has(b.typeId)) {                       // plantação: avança o crescimento
          const g = b.permutation.getState("growth");
          if (typeof g === "number" && g < 7) {
            b.setPermutation(b.permutation.withState("growth", Math.min(7, g + 2 + Math.floor(Math.random() * 4))));
            done = true;
          }
        } else if (b.isAir && below.typeId === "minecraft:grass_block") {   // grama ou flor, como a farinha de osso
          done = Math.random() < 0.45 ? placeFirst(b, [FLOWER_IDS[Math.floor(Math.random() * FLOWER_IDS.length)], "minecraft:poppy"])
                                      : placeFirst(b, GRASS_IDS);
        }
        if (done) {
          const pos = { x: x + 0.5, y: y + 0.3, z: z + 0.5 };
          try { dim.spawnParticle("minecraft:crop_growth_emitter", pos); } catch (err) { /* ignora */ }
          if (n === 0) { try { dim.playSound("item.bone_meal.use", pos, { volume: 0.6, pitch: 1.1 }); } catch (err) { /* ignora */ } }
          break;
        }
      } catch (err) { break; }
    }
  }
}

// Efeitos passivos (Yggdra Cloth, Luminosity, Pollen Garden, Travesseiro)
const BAD_EFFECTS = ["poison", "wither", "nausea", "slowness", "weakness", "mining_fatigue", "blindness", "hunger", "fatal_poison"];

function fx(entity, id, ticks, amp) {
  try { entity.addEffect(id, ticks, { amplifier: amp, showParticles: false }); } catch (err) { /* ignora */ }
}

// v1.3.0 — rastreia quem está dentro do Domínio do Jardim (para a mensagem de entrar/sair)
const domainOn = new Map();   // id do jogador -> estava dentro do domínio?

system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      const form = player.getDynamicProperty("njking:form");
      const evo = isEvolved(player);
      if (form !== "pollen") removeDomainItem(player);   // v1.4.0 — item dos Poderes do Domínio só existe com o domo ativo
      if (form === "cloth") {
        fx(player, "speed", 60, evo ? 4 : 2);
        fx(player, "strength", 60, evo ? 4 : 2);
        fx(player, "jump_boost", 60, evo ? 2 : 1);
        fx(player, "resistance", 60, evo ? 1 : 0);
      } else if (form === "luminosity") {
        fx(player, "night_vision", 400, 0);
      } else if (form === "pillow") {
        fx(player, "regeneration", 60, evo ? 1 : 0);
        if (evo) fx(player, "saturation", 60, 0);
      } else if (form === "pollen") {
        const dome = player.dimension.getEntities({ type: T.dome, tags: ["owner_" + player.id] })[0];
        if (!dome) { domainOn.delete(player.id); removeDomainItem(player); continue; }   // domo sumiu — sem domínio
        const r = domeRadius(dome);   // 25 normal, 100 com True Spirit Spear
        const dl = dome.location;
        for (const ally of dome.dimension.getPlayers({ location: dl, maxDistance: r })) {
          fx(ally, "regeneration", 60, evo ? 3 : 1);
          fx(ally, "resistance", 60, evo ? 4 : 3);
          fx(ally, "absorption", 60, evo ? 2 : 0);
          for (const bad of BAD_EFFECTS) { try { ally.removeEffect(bad); } catch (err) { /* ignora */ } }
        }
        // v1.4.0 — Domínio do Jardim (agora nos DOIS modos, normal e evoluído):
        // quem está dentro do domo fica muito mais forte e rápido, e os inimigos
        // lá dentro ficam lentos e fracos. O voo dentro do domo está no loop de
        // voo (pulo duplo liga/desliga, igual ao da Yggdra Cloth).
        const dom = domainOf(player);
        const wasDom = domainOn.get(player.id) === true;
        if (dom && !wasDom) {
          domainOn.set(player.id, true);
          player.sendMessage("§6[Domínio do Jardim] §fTu és o rei aqui dentro: voo com pulo duplo, força e regeneração — os inimigos ficam lentos e fracos. Usa o item §6Poderes do Domínio§f para o Terremoto.");
        } else if (!dom && wasDom) {
          domainOn.set(player.id, false);
          player.sendMessage("§7[Domínio do Jardim] §fTu saiu do domo — o domínio acabou.");
        }
        if (dom) {
          for (const ally of dome.dimension.getPlayers({ location: dl, maxDistance: r })) {
            fx(ally, "strength", 60, 4);   // Força V (v1.4.0: era Força III)
            fx(ally, "speed", 60, 2);      // Velocidade III (v1.4.0: era Velocidade II)
          }
          for (const mob of dome.dimension.getEntities({ location: dl, maxDistance: r, families: ["monster"] })) {
            if (!entOk(mob)) continue;
            fx(mob, "slowness", 60, 2);    // Lentidão III (v1.4.0: era Lentidão II)
            fx(mob, "weakness", 60, 2);    // Fraqueza III (v1.4.0: era Fraqueza II)
          }
        }
        // (o pólen em si é gerado pelo loop rápido logo abaixo)
        growInside(dome, r, evo);
        giveDomainItem(player);   // v1.4.0 — item dos Poderes do Domínio enquanto o domo está ativo
      } else {
        domainOn.delete(player.id);   // trocou de forma — sem domínio
      }
    } catch (err) { /* ignora */ }
  }
}, 20);

// Pollen Garden: pólen dourado subindo continuamente dentro da cúpula
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      if (player.getDynamicProperty("njking:form") !== "pollen") continue;
      const dome = player.dimension.getEntities({ type: T.dome, tags: ["owner_" + player.id] })[0];
      if (!dome) continue;
      const r = domeRadius(dome) * 0.92;
      const dl = dome.location;
      for (let i = 0; i < 6; i++) {
        const a = Math.random() * Math.PI * 2, d = Math.sqrt(Math.random()) * r;
        const pos = { x: dl.x + Math.cos(a) * d, y: dl.y + 0.2 + Math.random() * 1.2, z: dl.z + Math.sin(a) * d };
        try { dome.dimension.spawnParticle("njking:pollen", pos); }
        catch (err) { dome.dimension.spawnParticle("minecraft:totem_particle", pos); }
      }
      // v1.1.0: anel visível na borda do domo — a barreira (25 blocos) é maior que o
      // modelo da cúpula, então o anel mostra onde a parede selada realmente está
      if (system.currentTick % 8 === 0) {
        const ringN = domeRadius(dome) > 50 ? 56 : 28;   // v1.3.0: anel mais denso no domo de 100
        for (let j = 0; j < ringN; j++) {
          const a2 = (j / ringN) * Math.PI * 2;
          try {
            dome.dimension.spawnParticle("minecraft:totem_particle",
              { x: dl.x + Math.cos(a2) * r, y: dl.y + 0.5 + Math.random() * 1.5, z: dl.z + Math.sin(a2) * r });
          } catch (err) { /* ignora */ }
        }
      }
      // v1.3.0 — marcadores da parede PERTO do jogador: a entidade do domo fica
      // no centro e o cliente para de desenhá-la longe — na beira do domo de 100
      // blocos o jogador está a ~100 blocos da entidade (além da distância de
      // renderização de entidades), então o domo "some" mesmo estando lá. As
      // partículas nascem no mundo perto do jogador e sempre aparecem: uma coluna
      // vertical brilhante no ponto da parede mais próximo do jogador + um arco
      // curto mostrando a curva da parede. Vale para os dois modos (25 e 100).
      {
        const rWall = domeRadius(dome);   // raio real da barreira (25 / 100)
        const pp = player.location;
        const pdx = pp.x - dl.x, pdz = pp.z - dl.z;
        const pdh = Math.hypot(pdx, pdz);
        if (pdh > 1) {
          const ux = pdx / pdh, uz = pdz / pdh;
          const wx = dl.x + ux * rWall, wz = dl.z + uz * rWall;
          for (let h = 0; h <= 10; h += 2) {
            try { dome.dimension.spawnParticle("minecraft:end_rod", { x: wx, y: dl.y + 0.5 + h, z: wz }); } catch (err) { /* ignora */ }
          }
          for (let k = -2; k <= 2; k++) {
            if (k === 0) continue;
            const a3 = Math.atan2(pdz, pdx) + k * 0.15;
            for (const hh of [0.5, 2.5, 4.5]) {
              try { dome.dimension.spawnParticle("minecraft:totem_particle", { x: dl.x + Math.cos(a3) * rWall, y: dl.y + hh, z: dl.z + Math.sin(a3) * rWall }); } catch (err) { /* ignora */ }
            }
          }
        }
      }
    } catch (err) { /* ignora */ }
  }
}, 4);

// ------------------------------------------------------------------ Pollen Garden: domo selado
// Fica plantado onde foi ativado. Quem está dentro (inclusive o dono) não sai; quem está fora não entra.
const domeState = new Map();   // id do domo -> Map(id da entidade -> está dentro?)
const wallCool = new Map();    // id da entidade -> próximo tick em que pode mostrar o efeito de parede

function removeDomesOf(ownerId) {
  for (const d of DIMS) {
    try { for (const e of world.getDimension(d).getEntities({ type: T.dome, tags: ["owner_" + ownerId] })) { domeState.delete(e.id); e.remove(); } }
    catch (err) { /* ignora */ }
  }
}

function trappable(e) {
  try {
    if (e.typeId === "minecraft:player") return true;
    if (TYPES.includes(e.typeId) || e.typeId === "minecraft:armor_stand") return false;
    return !!e.getComponent("minecraft:health");
  } catch (err) { return false; }
}

function freeSpot(dim, p) {
  try {
    const a = dim.getBlock({ x: p.x, y: p.y, z: p.z });
    const b = dim.getBlock({ x: p.x, y: p.y + 1, z: p.z });
    return !!a && !!b && !a.isSolid && !b.isSolid;
  } catch (err) { return false; }
}

system.runInterval(() => {
  const live = new Set();
  const players = world.getAllPlayers();
  for (const dimId of DIMS) {
    const dim = world.getDimension(dimId);
    let domes = [];
    try { domes = dim.getEntities({ type: T.dome }); } catch (err) { continue; }
    for (const dome of domes) {
      try {
        const ownerTag = dome.getTags().find((t) => t.startsWith("owner_"));
        const owner = ownerTag ? players.find((pl) => "owner_" + pl.id === ownerTag) : undefined;
        if (!owner || owner.getDynamicProperty("njking:form") !== "pollen") { domeState.delete(dome.id); dome.remove(); continue; }
        live.add(dome.id);
        const c = dome.location;
        const r = domeRadius(dome);   // 25 normal, 100 com True Spirit Spear
        const fresh = !domeState.has(dome.id);
        if (fresh) domeState.set(dome.id, new Map());
        const st = domeState.get(dome.id);
        const seen = new Map();
        for (const e of dim.getEntities({ location: c, maxDistance: r + 12 })) if (trappable(e)) seen.set(e.id, e);
        for (const pl of dim.getPlayers()) seen.set(pl.id, pl);
        // v1.4.0 — mobs NÃO aparecem lá dentro: monstros dentro do raio são
        // forçados para fora, mesmo que já estivessem lá quando o domo foi
        // ativado (o selo antigo marcava quem estava dentro na ativação como
        // "dentro" e deixava ficar). O selo já empurrava quem surgia depois;
        // agora nenhum monstro fica dentro, nos 2 modos.
        const monsters = new Set(dim.getEntities({ location: c, maxDistance: r + 12, families: ["monster"] }).map((m) => m.id));
        for (const e of seen.values()) {
          const l = e.location;
          const dx = l.x - c.x, dz = l.z - c.z;
          const dy = Math.max(0, l.y - c.y);              // abaixo do chão vira cilindro (sem fuga cavando)
          const h = Math.hypot(dx, dz);
          const d = Math.hypot(h, dy);
          if (!st.has(e.id)) st.set(e.id, fresh && d < r);  // quem aparece depois conta como "fora"
          let inside = st.get(e.id);
          if (monsters.has(e.id)) { inside = false; st.set(e.id, false); }   // monstro: sempre "fora" — vai para fora do domo
          let want = null;
          if (inside && d > r - 0.6) want = r - 1.0;
          else if (!inside && d < r + 0.6) want = r + 1.0;
          if (want === null || d < 0.001) continue;
          const k = want / d;
          const target = { x: c.x + dx * k, y: dy > 0 ? c.y + dy * k : l.y, z: c.z + dz * k };
          if (!freeSpot(dim, target)) continue;
          try { e.teleport(target, { keepVelocity: false }); } catch (err) { continue; }
          if (system.currentTick >= (wallCool.get(e.id) ?? 0)) {
            wallCool.set(e.id, system.currentTick + 8);
            try {
              for (let i = 0; i < 4; i++) dim.spawnParticle("minecraft:totem_particle", { x: c.x + dx * k + (Math.random() - 0.5), y: l.y + 0.5 + Math.random() * 1.5, z: c.z + dz * k + (Math.random() - 0.5) });
              dim.playSound("random.fizz", l, { volume: 0.5, pitch: 1.5 });
            } catch (err) { /* ignora */ }
          }
        }
        if (system.currentTick % 40 === 0) {
          for (const [id, ins] of st) {
            if (!ins) continue;
            const pl = seen.get(id);
            if (pl && pl.typeId === "minecraft:player") pl.onScreenDisplay.setActionBar("§6Pollen Garden §7— domo selado (troque de forma para abrir)");
          }
        }
      } catch (err) { /* chunk descarregado / entidade sumiu */ }
    }
  }
  for (const id of [...domeState.keys()]) if (!live.has(id)) domeState.delete(id);
}, 1);

// Blindagem do domo: se algo conseguir machucar ou matar o domo, ele se cura / é refeito no mesmo lugar
const domeRespawnCool = new Map();   // id do dono -> tick liberado para refazer
world.afterEvents.entityHurt.subscribe((ev) => {
  try { if (ev.hurtEntity.typeId === T.dome) ev.hurtEntity.getComponent("minecraft:health").resetToMaxValue(); }
  catch (err) { /* ignora */ }
});
world.afterEvents.entityDie.subscribe((ev) => {
  try {
    const dead = ev.deadEntity;
    if (dead.typeId !== T.dome) return;
    const tag = dead.getTags().find((t) => t.startsWith("owner_"));
    const loc = { x: dead.location.x, y: dead.location.y, z: dead.location.z };
    const dim = dead.dimension;
    domeState.delete(dead.id);
    const owner = tag ? world.getAllPlayers().find((pl) => "owner_" + pl.id === tag) : undefined;
    if (!owner || owner.getDynamicProperty("njking:form") !== "pollen") return;
    if (system.currentTick < (domeRespawnCool.get(owner.id) ?? 0)) return;
    domeRespawnCool.set(owner.id, system.currentTick + 20);
    system.run(() => {
      try {
        if (findMine(owner, [T.dome]).length) return;
        const dome = summon(dim, T.dome, loc, owner);
        if (isEvolved(owner)) dome.triggerEvent("njking:evolve");
      } catch (err) { /* ignora */ }
    });
  } catch (err) { /* ignora */ }
});

// ------------------------------------------------------------------ v1.4.0 — chão indestrutível dentro do domo + escudo contra dano de fora
// Tudo que está dentro do domo fica indestrutível: só quem está DENTRO do domo
// pode quebrar (ou colocar) blocos lá dentro; quem está fora não quebra nada lá
// dentro — nem com a mão, nem com explosão — e não consegue ferir o Jean lá
// dentro. A API estável do Bedrock 26.70 permite cancelar a quebra/colocação
// (world.beforeEvents.playerBreakBlock / playerPlaceBlock) e filtrar os blocos
// atingidos por explosões (explosion.setImpactedBlocks). Não existe
// beforeEvents.entityHurt na API estável, então o dano ao Jean é devolvido na
// hora (a vida volta) — o número pode piscar e o empurrão ainda acontece, mas
// a vida não baixa. Limites: explosões de outros mods que não passam pelo
// evento, e enderman pegando bloco lá dentro (raro) não são cobertos.
function domeAt(dim, loc) {
  // devolve o domo ativo cuja área contém loc (qualquer dono), ou undefined
  for (const d of dim.getEntities({ type: T.dome, location: loc, maxDistance: 120 })) {
    try {
      const r = domeRadius(d);
      const c = d.location;
      const h = Math.hypot(loc.x - c.x, loc.z - c.z);
      const dy = Math.max(0, loc.y - c.y);
      if (Math.hypot(h, dy) < r) return d;
    } catch (err) { /* ignora */ }
  }
  return undefined;
}
function insideDome(dome, loc) {
  try {
    const r = domeRadius(dome);
    const c = dome.location;
    const h = Math.hypot(loc.x - c.x, loc.z - c.z);
    const dy = Math.max(0, loc.y - c.y);
    return Math.hypot(h, dy) < r;
  } catch (err) { return false; }
}
const breakWarnCool = new Map();   // id do jogador -> tick do último aviso
function domeBreakBlocked(player, blockLoc) {
  const dome = domeAt(player.dimension, blockLoc);
  if (!dome) return false;
  if (insideDome(dome, player.location)) return false;   // dentro: pode quebrar
  const now = system.currentTick;
  if (now >= (breakWarnCool.get(player.id) ?? 0)) {
    breakWarnCool.set(player.id, now + 40);
    player.sendMessage("§6[Domínio do Jardim] §fEsse chão está selado — só quem está dentro do domo pode quebrá-lo.");
  }
  return true;
}
try {
  world.beforeEvents.playerBreakBlock.subscribe((ev) => {
    try { if (domeBreakBlocked(ev.player, ev.block.location)) ev.cancel = true; } catch (err) { /* ignora */ }
  });
} catch (err) { /* beforeEvents indisponível nesta versão */ }
try {
  world.beforeEvents.playerPlaceBlock.subscribe((ev) => {
    try { if (domeBreakBlocked(ev.player, ev.block.location)) ev.cancel = true; } catch (err) { /* ignora */ }
  });
} catch (err) { /* ignora */ }
try {
  if (world.beforeEvents.explosion) {
    world.beforeEvents.explosion.subscribe((ev) => {
      try {
        const dim = ev.dimension;
        if (!dim) return;
        const impacted = ev.getImpactedBlocks();
        const kept = impacted.filter((b) => !domeAt(dim, b.location));
        if (kept.length !== impacted.length) ev.setImpactedBlocks(kept);
      } catch (err) { /* ignora */ }
    });
  }
} catch (err) { /* ignora */ }

// escudo do domo: dentro do próprio domo ativo, o dono não toma dano de
// nenhuma entidade (mob, jogador ou projétil) — a vida volta na hora
world.afterEvents.entityHurt.subscribe((ev) => {
  try {
    const victim = ev.hurtEntity;
    if (!victim || victim.typeId !== "minecraft:player") return;
    const src = ev.damageSource.damagingEntity;
    if (!src || src.id === victim.id) return;   // sem atacante (queda, efeito...) ou dano próprio: não é "de fora"
    if (src.typeId.startsWith("njking:")) return;   // formas do próprio Jean não contam
    if (victim.getDynamicProperty("njking:form") !== "pollen") return;
    const dome = findDome(victim);
    if (!dome || !insideDome(dome, victim.location)) return;
    const h = victim.getComponent("minecraft:health");
    if (h) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + ev.damage));
  } catch (err) { /* ignora */ }
});

// domo some se o dono morrer ou sair do mundo (senão ficaria selado para sempre)
world.afterEvents.entityDie.subscribe((ev) => {
  try {
    if (ev.deadEntity.typeId === "minecraft:player") {
      removeDomesOf(ev.deadEntity.id);
      cleanupQuakeById(ev.deadEntity.id);   // v1.4.0 — o trono some junto
    }
  } catch (err) { /* ignora */ }
});
world.afterEvents.playerLeave.subscribe((ev) => { removeDomesOf(ev.playerId); cleanupQuakeById(ev.playerId); });

// Montaria: troca o comportamento quando alguém sobe/desce da lança
const lastRiders = new Map();
system.runInterval(() => {
  for (const d of DIMS) {
    for (const e of world.getDimension(d).getEntities({ type: SPEAR })) {
      try {
        const riders = e.getComponent("minecraft:rideable")?.getRiders() ?? [];
        const tagged = e.hasTag("njking_ridden");
        if (riders.length > 0) {
          lastRiders.set(e.id, riders.map((r) => r.id));
          if (!tagged) { e.addTag("njking_ridden"); e.triggerEvent("njking:ride_on"); }
        } else if (tagged) {
          e.removeTag("njking_ridden");
          e.triggerEvent("njking:ride_off");
          for (const id of lastRiders.get(e.id) ?? []) {
            const p = world.getAllPlayers().find((x) => x.id === id);
            if (p) cushion(p, 100);          // queda suave ao descer
          }
          lastRiders.delete(e.id);
        }
      } catch (err) { /* entidade descarregada */ }
    }
  }
}, 4);

// Remove entidades cujo dono saiu do mundo
system.runInterval(() => {
  const owners = new Set(world.getAllPlayers().map((p) => "owner_" + p.id));
  for (const d of DIMS) {
    for (const t of TYPES) {
      for (const e of world.getDimension(d).getEntities({ type: t })) {
        if (!e.getTags().some((tag) => owners.has(tag))) e.remove();
      }
    }
  }
}, 100);

// Ociosas (sem alvo, sem ninguém montado): ficam paradas ao lado do dono
const SPEAR_SIDE = 1.3;      // lança: lado direito
const SPEAR_HEIGHT = 1.3;
const SPEAR_BACK = 0.2;

// Adagas: 3 de cada lado, em leque (as de fora mais altas e mais afastadas)
function daggerSpot(slot) {
  const side = slot % 2 === 0 ? 1 : -1;
  const k = Math.floor(slot / 2);
  return {
    lateral: side * (0.85 + 0.38 * k),
    back: 0.35 + 0.12 * k,
    height: 0.7 + 0.25 * k,   // y da entidade (o centro do modelo fica ~0.5 acima)
  };
}

function slotOf(e, fallback) {
  const t = e.getTags().find((x) => x.startsWith("dslot_"));
  return t ? parseInt(t.slice(6), 10) : fallback % DAGGER_COUNT;
}

function glideTo(e, target, rotY) {
  const el = e.location;
  const dx = target.x - el.x, dy = target.y - el.y, dz = target.z - el.z;
  const dist = Math.hypot(dx, dy, dz);
  let next = target;
  if (dist > 0.6) {                       // volta deslizando e depois trava no lugar
    const step = Math.min(dist, Math.max(0.6, dist * 0.2)) / dist;
    next = { x: el.x + dx * step, y: el.y + dy * step, z: el.z + dz * step };
  }
  e.clearVelocity();
  e.teleport(next, { rotation: { x: 0, y: rotY } });
}

// Formas que ficam plantadas / andam sozinhas não são reposicionadas
const FREE_TYPES = new Set([T.bear, T.sunflower, T.dome]);

system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      const pl = player.location;
      const rotY = player.getRotation().y;
      const yaw = rotY * Math.PI / 180;
      const fx_ = -Math.sin(yaw), fz = Math.cos(yaw);   // frente
      const rx = -Math.cos(yaw), rz = -Math.sin(yaw);   // direita
      const at = (lateral, back, height) => ({
        x: pl.x + rx * lateral - fx_ * back,
        y: pl.y + height,
        z: pl.z + rz * lateral - fz * back,
      });
      const tag = "owner_" + player.id;
      const mine = player.dimension.getEntities({ tags: [tag] });
      const daggers = mine.filter((e) => e.typeId === DAGGER);

      for (const e of mine) {
        if (!TYPES.includes(e.typeId) || FREE_TYPES.has(e.typeId)) continue;
        if (e.hasTag("njking_ridden") || e.getProperty("njking:attacking")) continue;
        const s = evoScale(e);
        switch (e.typeId) {
          case T.spear:
            glideTo(e, at(SPEAR_SIDE * s, SPEAR_BACK, SPEAR_HEIGHT), rotY); break;
          case T.fossil:
            glideTo(e, at(-SPEAR_SIDE * s, SPEAR_BACK, SPEAR_HEIGHT), rotY); break;
          case T.dagger: {
            const sp = daggerSpot(slotOf(e, daggers.indexOf(e)));
            const k = 1 + (s - 1) * 0.7;
            glideTo(e, at(sp.lateral * k, sp.back * k, sp.height * k), rotY);   // deitada, apontando para a frente
            break;
          }
          case T.orb:
            glideTo(e, at(0.7 * s, 0.1, 2.3 + 0.4 * s), rotY); break;
          case T.cloth:
            glideTo(e, at(0, 0, 0), rotY); break;
          case T.dome:
            glideTo(e, at(0, 0, 0), rotY); break;
          case T.pillow:
            glideTo(e, at(0, 0.62, 0.68), rotY); break;
          default: break;
        }
      }
    } catch (err) { /* chunk descarregado / entidade sumiu */ }
  }
}, 1);

// Coleira: mantém perto do dono (também entre dimensões)
//
// v1.1.0 — correção do urso grudado (causa raiz encontrada):
// 1) a coleira antiga teleportava o urso para 1,5 bloco do dono — ou PARA CIMA
//    da posição exata do jogador quando o ponto era sólido. É isso que grudava
//    o urso nele (principalmente ao trocar de mundo / quando o urso se afastava
//    lutando e a coleira puxava de volta). Agora o urso volta num anel a 4
//    blocos do dono e NUNCA cai em cima dele (tenta 4 ângulos; se nenhum for
//    livre, espera o próximo ciclo em vez de cair no jogador).
// 2) o urso também tinha minecraft:behavior.follow_owner no JSON (foi removido
//    em moss_bear.json) — o comportamento vanilla de seguir o dono inclui
//    teleportar o bicho para junto do dono quando ele se afasta, o que também
//    grudava. Sem ele, o urso fica onde está (lutando / passeando) e só a
//    coleira o traz de volta, a 4 blocos.
// 3) guarda de distância mínima: se o urso estiver a menos de 3 blocos do dono
//    e NÃO estiver lutando, ele é afastado para 4 blocos. Lutando, não mexe
//    (o combate não pode ser interrompido).
//
// v1.2.0 — o problema persistiu NA ATIVAÇÃO, e a causa estava no spawn, não na
// coleira: o urso nascia a 2,5 blocos à frente, mas o focinho do modelo fica a
// 2,4 blocos da origem (4,1 evoluído) e o urso olha para o dono — o focinho já
// nascia colado na cara do jogador, e evoluído o corpo atravessava o jogador.
// Além disso o safeFront devolvia a posição exata do jogador quando a frente
// estava bloqueada (dh = 0, e a guarda ignorava dh ~ 0), e o resgate do vazio
// teleportava o urso para owner.location. Agora o urso nasce com safeBearSpot
// (6 blocos / 7 evoluído, ponto livre, nunca em cima do dono), o resgate e o
// respawn usam o mesmo ponto, e a guarda usa distâncias do focinho (mínimo 4/6,
// empurrão 5/7) e corrige dh ~ 0 mesmo lutando.
//
// v1.3.0 — o urso AINDA parecia arrastado: a causa era a coleira de 28 blocos.
// O dono anda mais rápido do que o urso passeia (0,32 x 0,6 ≈ 3,8 blocos/s
// contra ~4,3 andando / ~5,6 correndo), então a cada 10 ticks a coleira
// teleportava o urso de volta para um anel a 5 blocos DO DONO — ele era
// recentralizado no jogador o tempo todo e parecia grudado/arrastado na frente.
// Além disso o look_at_player (moss_bear.json) fazia o urso virar a cara para o
// dono sempre que estava a menos de 8 blocos, reforçando a impressão de grudado.
// Agora: coleira de 80 blocos (só volta se estiver MUITO longe), anel de retorno
// a 10/12 blocos num ponto livre, guarda de distância só em dh < 2 e sem lutar,
// e o look_at_player foi removido — o urso olha para os alvos que ataca.
//
// v1.4.0 — o urso AINDA estava "grudado no rosto, na visão": investigação
// profunda de TODOS os caminhos que colocam o urso na frente da câmera —
// (1) o safeBearSpot tentava a FRENTE primeiro (nascer na frente); (2) a guarda
// empurrava RADIALMENTE, então urso na frente era empurrado PARA A FRENTE e o
// dh ~ 0 empurrava para frente também; (3) o anel de retorno da coleira era
// centrado no dono sem checar a visão; (4) o urso é gigante e a câmera do
// celular é perto, então qualquer urso na frente domina a tela — e atrás, a
// menos de 6 blocos, ele tampa a câmera de terceira pessoa. Verificado na
// documentação: o tame (bind) NÃO faz o urso seguir o dono sozinho — seguir é
// o behavior follow_owner, que o urso não tem (foi removido na v1.1.0).
// Correção: o urso NUNCA fica no cone de visão quando não está lutando —
// nasce de lado/atrás (safeBearSpot), a guarda de visão o manda PARA O LADO,
// e o anel de retorno pula os candidatos à frente. Lutando, não mexe nele.
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    const pl = player.location;
    const mine = findMine(player, TYPES);
    mine.forEach((e, i) => {
      if (e.hasTag("njking_ridden")) return;   // montada: não puxa de volta
      if ((e.typeId === T.sunflower || e.typeId === T.dome) && e.dimension.id === player.dimension.id) return;   // plantado
      const el = e.location;
      const sameDim = e.dimension.id === player.dimension.id;
      const dist = Math.hypot(el.x - pl.x, el.y - pl.y, el.z - pl.z);
      const leash = e.typeId === SPEAR ? LEASH_SPEAR : (e.typeId === T.bear ? BEAR_LEASH : LEASH);

      // Urso: nunca grudado no dono — e NUNCA no cone de visão dele
      // v1.4.0 — a guarda antiga empurrava o urso RADIALMENTE (ao longo da
      // direção urso→dono): se o urso estava na frente, era empurrado PARA A
      // FRENTE e ficava lá para sempre; e o dh ~ 0 empurrava para frente
      // também. Era o "grudado na cara" que sobreviveu a todas as versões.
      // Agora a guarda é de VISÃO: se o urso não está lutando e está no cone de
      // visão (até 10 blocos à frente), muito perto (menos de 2 blocos) ou na
      // zona da câmera (atrás, a menos de 6 blocos — onde a câmera do celular
      // fica), ele vai PARA O LADO (perpendicular à visão), nunca para frente.
      // Lutando, não mexe nele de jeito nenhum — o combate é o trabalho dele.
      if (e.typeId === T.bear && sameDim) {
        try {
          const attacking = e.getProperty("njking:attacking") === true;
          const evoBear = e.getProperty("njking:evolved") === true;
          const pushD = evoBear ? 7 : 6;
          const dh = Math.hypot(el.x - pl.x, el.z - pl.z);
          const dir = viewDir2(player);
          const dot = dh > 0.001 ? ((el.x - pl.x) * dir.x + (el.z - pl.z) * dir.z) / dh : 1;
          const inCone = dot > 0.5;                    // na frente, dentro do cone de visão
          const behindCam = dh < 6 && dot < -0.85;      // atrás, na zona da câmera do celular
          if (!attacking && ((dh < 2) || (dh <= 10 && inCone) || behindCam)) {
            const side = bearSideSpot(player, pushD, evoBear);
            if (side) e.teleport(side);
          }
        } catch (err) { /* ignora */ }
      }

      if (sameDim && dist <= leash) return;
      const a = (i / Math.max(mine.length, 1)) * Math.PI * 2;
      const ground = e.typeId === T.bear || e.typeId === T.sunflower;
      try {
        if (e.typeId === T.bear) {
          // v1.4.0 — urso LIVRE: a coleira antiga (28 blocos) puxava o urso de
          // volta a cada 10 ticks para um anel a 5 blocos do dono — e como o dono
          // anda mais rápido do que o urso passeia (0,32 x 0,6), o urso era
          // teleportado o tempo todo para junto do dono: era o "arrastado" que o
          // Jean via. Agora o urso só volta se estiver a mais de 80 blocos (ou
          // noutra dimensão), num anel a 10 blocos (12 evoluído) num ponto livre.
          // Perto do dono ele fica por conta própria: passeia (random_stroll),
          // luta sozinho (melee + nearest_attackable_target) e defende o dono.
          // v1.4.0 — o anel de retorno também nunca cai no cone de visão: os
          // candidatos à frente são pulados, e só viram último recurso se não
          // houver nenhum ponto de lado/atrás livre.
          const evoBear = e.getProperty("njking:evolved") === true;
          const R = evoBear ? 12 : 10;
          const dir = viewDir2(player);
          let fallback = null;
          for (let k = 0; k < 8; k++) {
            const ang = a + k * Math.PI / 4;
            const cx = pl.x + Math.cos(ang) * R, cz = pl.z + Math.sin(ang) * R;
            const cand = groundBelow(player.dimension, { x: cx, y: pl.y, z: cz });
            if (!clearAbove(player.dimension, cand, evoBear ? 4 : 3)) continue;
            const dot = Math.cos(ang) * dir.x + Math.sin(ang) * dir.z;
            if (dot > 0.3) { if (!fallback) fallback = cand; continue; }   // frente: só em último caso
            e.teleport(cand, { dimension: player.dimension });
            fallback = null;
            break;
          }
          if (fallback) e.teleport(fallback, { dimension: player.dimension });
          return;
        }
        let target = { x: pl.x + Math.cos(a) * 1.5, y: pl.y + (ground ? 0 : 1.8), z: pl.z + Math.sin(a) * 1.5 };
        // se o ponto estiver dentro de um bloco sólido, usa a posição do jogador
        const blk = player.dimension.getBlock(target);
        if (!blk || blk.isSolid) target = { x: pl.x, y: pl.y + (ground ? 0 : 1.8), z: pl.z };
        e.teleport(target, { dimension: player.dimension });
      } catch (err) { /* chunk descarregado */ }
    });
  }
}, 10);
