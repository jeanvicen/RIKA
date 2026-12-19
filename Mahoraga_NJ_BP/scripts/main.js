// Mahoraga NJ v1.0.0 — Bedrock conversion of Mahoraga Modulo (JJK) v0.4.3 (NeoForge 1.20.1, by L).
// Faithful rebuild: Eight-Handled Wheel, solo ritual, taming, transformation,
// adaptation wheel, Sword of Extermination, World Slash, Black Flash, 33 skins,
// Binding Vows, Shadow Gates, Divine Dogs + Toad, ally summon.
// MOBILE ONLY: no keyboard controls. Everything runs through usable items +
// ActionForm menus (touch). See ANALYSIS.md for the PC-key -> mobile mapping.
import { world, system, ItemStack, EquipmentSlot } from "@minecraft/server";
import { ActionFormData, MessageFormData } from "@minecraft/server-ui";

// ---------------------------------------------------------------- constants
const NS = "njmaho";
const VERSION = "1.0.0";

const SKINS = [
  ["red","Crimson",0,10],["green","Verdant",0,10],["stone","Stone",0,10],
  ["wood","Oak",0,10],["dirt","Dirt",0,10],["cherry","Cherry",0,10],["ice","Ice",0,10],
  ["gold","Gilded",1,5],["black","Ink Black",1,5],["diamond","Diamond",1,5],
  ["creeper","Creeper",1,5],["skeleton","Skeleton",1,5],["glass","Glass",1,5],
  ["amethyst","Amethyst",1,5],["netherite","Netherite",1,5],["kintsugi","Kintsugi",1,5],
  ["ruin","Ruin",1,5],["villager","Villager",1,5],["copper","Copper",1,5],
  ["ender","Ender",1,5],["abyss","Abyss",1,5],["storm","Storm",1,5],
  ["shirotsuyu","Shirotsuyu",1,5],["obsidian","Obsidian Magma",1,5],
  ["alienx","Alien X",2,2],["slime","Slime",2,2],["zombie","Undead",2,2],
  ["fire","Inferno",2,2],["warden","Warden",2,2],["majin","Majin",2,2],
  ["suit","Suit",2,2],["knight","Knight",2,2],["saltmoor","Saltmoor",2,2],
];
const SKIN_ID = {}; SKINS.forEach((s, i) => SKIN_ID[s[0]] = i + 1); // variant index (0 = plain)
const RARITY_NAME = ["Common", "Rare", "Legendary"];

const ADAPT_KINDS = {
  "slash.sword": "Sword cuts", "slash.claw": "Claws and fangs", "slash.axe": "Axe chops",
  "blunt.fist": "Fists", "blunt.heavy": "Heavy impacts", "blunt.ram": "Rams and charges",
  "pierce.arrow": "Arrows and bolts", "pierce.magic": "Magic shots", "pierce.trident": "Tridents",
  "fire": "Fire", "fire.soul": "Soul fire", "explosion": "Explosions", "explosion.energy": "Energy blasts",
  "fall": "Falling", "lightning": "Lightning", "poison": "Poison", "freeze": "Freezing",
  "knockback": "Knockback", "magic.potion": "Harming brews", "magic.wither": "Withering",
  "magic.fangs": "Evoker fangs", "magic.laser": "Guardian beams", "sonic": "Sonic waves",
  "thorns": "Thorns", "drown": "Drowning", "env.cold": "Cold", "env.dark": "Darkness",
  "env.heat": "Heat", "env.ice": "Slippery ice", "env.lava": "Lava", "env.snare": "Snaring ground",
  "env.sticky": "Sticky ground", "env.water": "Underwater", "blood": "Blood", "curse": "Curses",
  "darkness": "Darkness", "earth": "Earth and stone", "energy": "Energy beams", "light": "Holy light",
  "mind": "Mind attacks", "shadow": "Shadow",
};
const ADAPT_STAGE_HITS = 5;      // hits of progress per stage (focus x1.5)
const ADAPT_MAX_SPOKES = 8;

const VOWS = [
  ["fast_wheel", "Fast Wheel", "The wheel turns 50% faster."],
  ["thick_hide", "Thick Hide", "+10 max health while transformed."],
  ["heavy_hand", "Heavy Hand", "+25% melee damage in form."],
  ["fleet", "Fleet", "+10% movement speed in form."],
  ["quick_study", "Quick Study", "Adaptation progress fills twice as fast."],
  ["second_life", "Second Life", "First fall while transformed: rise at half health."],
  ["foresight", "Foresight", "+25% resistance to everything while transformed."],
  ["relentless", "Relentless", "+20% damage while your health is low."],
];

const SKILLS = [
  ["combo", "Divine Combo", 0, "Punch, jab, kick, slash. Your fists while transformed."],
  ["exterminate", "Sword of Extermination", 120, "Wide holy slash. 3x damage + burning to undead and cursed foes."],
  ["barrage", "Punch Barrage", 420, "A storm of ghost fists, then one heavy blow."],
  ["roar", "Roar", 300, "Taunt: every hostile mob within 32 blocks turns on you."],
  ["dash", "Shadow Dash", 60, "A quick dash forward, untouchable for a moment."],
  ["shadow", "Shadow Dive", 260, "Sink into the shadow and reappear 10 blocks ahead."],
  ["grab", "Grab", 30, "Lift what is in front of you. Use again to throw it."],
  ["world_slash", "World Slash", 40, "A cut that slices the world itself. 64 blocks long."],
  ["forced_turn", "Forced Turn", 0, "Spend 25% gauge: turn the wheel now for your focus."],
];
const SKILL_CD = {}; SKILLS.forEach(s => SKILL_CD[s[0]] = s[2]);

// ---------------------------------------------------------------- state
function defaultState() {
  return {
    tamed: false, form: false, gauge: 100, wsGauge: 0, wsStacks: 0, wsUnlocked: false,
    skin: "plain", owned: ["plain"], adapt: {}, focus: "auto", pins: [], drop: [],
    vows: [], vowPoints: 0, bf100: false, guardOn: false, guardMeter: 100,
    breakBlocks: false, noLimit: false, allyMode: "guard", secondLifeUsed: false,
  };
}
function getState(p) {
  try {
    const raw = p.getDynamicProperty("maho:state");
    if (raw) { const s = JSON.parse(raw); return Object.assign(defaultState(), s); }
  } catch (e) {}
  return defaultState();
}
function saveState(p, s) {
  try { p.setDynamicProperty("maho:state", JSON.stringify(s)); } catch (e) {}
}
function skinVariant(s) { return s.skin === "plain" ? 0 : (SKIN_ID[s.skin] || 0); }
function skinName(id) {
  if (id === "plain") return "Plain";
  const f = SKINS.find(x => x[0] === id);
  return f ? f[1] : id;
}

// ---------------------------------------------------------------- utils
function msg(p, text) { try { p.sendMessage(text); } catch (e) {} }
function title(p, t, sub) { try { p.onScreenDisplay.setTitle(t, { subtitle: sub || "" }); } catch (e) {} }
function bar(p, text) { try { p.onScreenDisplay.setActionBar(text); } catch (e) {} }
function sound(dim, id, loc, vol, pitch) {
  try { dim.playSound(id, loc, { volume: vol ?? 1.0, pitch: pitch ?? 1.0 }); } catch (e) {}
}
function burst(dim, id, loc, n) {
  try { for (let i = 0; i < (n || 8); i++) dim.spawnParticle(id, { x: loc.x + (Math.random() - 0.5), y: loc.y + Math.random(), z: loc.z + (Math.random() - 0.5) }); } catch (e) {}
}
function fwd2D(p) {
  const v = p.getViewDirection();
  const len = Math.hypot(v.x, v.z) || 1;
  return { x: v.x / len, z: v.z / len };
}
function inFront(p, dist, yOff) {
  const v = p.getViewDirection();
  return { x: p.location.x + v.x * dist, y: p.location.y + (yOff ?? 1.5) + v.y * dist, z: p.location.z + v.z * dist };
}
function giveItem(p, id, n) {
  try {
    const inv = p.getComponent("minecraft:inventory");
    const c = inv.container;
    c.addItem(new ItemStack(id, n || 1));
  } catch (e) {}
}
function hasVow(s, id) { return s.vows.includes(id); }
function effMul(s) { return hasVow(s, "heavy_hand") ? 1.25 : 1.0; }

// runtime (not saved): rituals, gates, puppets, barrage, grab, boss adaptation
const RT = {
  rituals: [],   // {ownerId, ownerName, anchor, bossId, wheelId, wheelTicks, phase, dogs:[], toadId, endTick}
  gates: [],     // {anchor, bossId, wheelId, wheelTicks, rarity, skinId, openTick}
  puppets: {},   // playerId -> entity id
  barrage: {},   // playerId -> {ticks, hits}
  grab: {},      // playerId -> {targetId, ticks}
  bossAdapt: {}, // boss entity id -> {kind: stage}
  cooldowns: {}, // playerId -> {skill: tick}
  gateTimer: 0,
};
function entById(dim, id) {
  try { const es = dim.getEntities({}); for (const e of es) if (e.id === id) return e; } catch (e) {}
  return undefined;
}
function tickNow() { return system.currentTick; }
function onCd(p, skill) {
  const m = RT.cooldowns[p.id] || {};
  return (m[skill] || 0) > tickNow();
}
function setCd(p, skill, ticks) {
  if (!RT.cooldowns[p.id]) RT.cooldowns[p.id] = {};
  RT.cooldowns[p.id][skill] = tickNow() + ticks;
}
function cdLeft(p, skill) {
  const m = RT.cooldowns[p.id] || {};
  return Math.max(0, Math.ceil(((m[skill] || 0) - tickNow()) / 20));
}

// ---------------------------------------------------------------- menus (touch: ActionForm)
function openMainMenu(p) {
  const s = getState(p);
  const f = new ActionFormData();
  f.title("§l§6Mahoraga §r— Divine General");
  if (!s.tamed) {
    f.body("You do not hold the General's power yet.\nFind the Eight-Handled Wheel, summon the Divine General alone, and tame it.");
    f.button("§6§lSummon the General (Ritual)\n§rHold the wheel to call him");
    f.button("§bStatus\n§rGauge, adaptation, vows");
    f.button("§dSkins\n§r" + s.owned.length + " owned");
    f.button("§7Help\n§rHow to play, step by step");
  } else if (s.form) {
    f.body("§lIN FORM — Mahoraga§r\nCursed energy: " + Math.floor(s.gauge) + "%  ·  World Slash gauge: " + Math.floor(s.wsGauge) + "%\nSkin: " + skinName(s.skin));
    f.button("§c§lSkills\n§rExterminate, Barrage, World Slash...");
    f.button("§aAdaptation\n§rThe wheel: what it adapted to");
    f.button("§e§lRevert to human\n§rBack to your own body");
    f.button("§bStatus\n§rGauge, adaptation, vows");
    f.button("§dSkins\n§r" + s.owned.length + " owned");
  } else {
    f.body("The General answers to you.\nCursed energy: " + Math.floor(s.gauge) + "%  ·  Skin: " + skinName(s.skin) + "\nVow points: " + s.vowPoints);
    f.button("§6§lTRANSFORM\n§rBecome the Divine General");
    f.button("§aSummon Ally\n§rCall the General to fight beside you");
    f.button("§c§lSkills\n§rSee your skills and cooldowns");
    f.button("§aAdaptation\n§rThe wheel: Auto / Focus");
    f.button("§dSkins\n§r" + s.owned.length + " owned");
    f.button("§5Binding Vows\n§r" + s.vowPoints + " points to spend");
    f.button("§8Black Wheel\n§rRelease your bond (back to human)");
    f.button("§bStatus\n§rGauge, adaptation, vows");
  }
  f.show(p).then(r => {
    if (r.canceled) return;
    const st = getState(p);
    if (!st.tamed) {
      if (r.selection === 0) startRitual(p);
      else if (r.selection === 1) openStatus(p);
      else if (r.selection === 2) openSkins(p);
      else if (r.selection === 3) openHelp(p);
    } else if (st.form) {
      if (r.selection === 0) openSkills(p);
      else if (r.selection === 1) openAdapt(p);
      else if (r.selection === 2) revertForm(p, "You turn back to human.");
      else if (r.selection === 3) openStatus(p);
      else if (r.selection === 4) openSkins(p);
    } else {
      if (r.selection === 0) transform(p);
      else if (r.selection === 1) openAlly(p);
      else if (r.selection === 2) openSkills(p);
      else if (r.selection === 3) openAdapt(p);
      else if (r.selection === 4) openSkins(p);
      else if (r.selection === 5) openVows(p);
      else if (r.selection === 6) confirmRelease(p);
      else if (r.selection === 7) openStatus(p);
    }
  }).catch(() => {});
}

function openStatus(p) {
  const s = getState(p);
  const kinds = Object.keys(s.adapt);
  let body = "State: " + (s.form ? "§lIN FORM§r" : s.tamed ? "Human (tamed)" : "Not tamed yet") + "\n";
  body += "Cursed energy: " + Math.floor(s.gauge) + "%  ·  World Slash gauge: " + Math.floor(s.wsGauge) + "%\n";
  body += "World Slash: " + (s.wsUnlocked ? "UNLOCKED" : "locked — adapt 100% to slashing") + "  ·  Stacks: +" + (s.wsStacks * 5) + "%\n";
  body += "Skin: " + skinName(s.skin) + "  ·  Owned skins: " + s.owned.length + " / " + (SKINS.length + 1) + "\n";
  body += "Vow points: " + s.vowPoints + "  ·  Vows: " + (s.vows.length ? s.vows.join(", ") : "none") + "\n";
  body += "Black Flash 100%: " + (s.bf100 ? "ON" : "OFF") + "  ·  Break blocks: " + (s.breakBlocks ? "ON" : "OFF") + "\n\n";
  body += "— Adaptation wheel (" + kinds.length + "/8 spokes) —\n";
  if (!kinds.length) body += "Nothing adapted yet. Get hurt.\n";
  for (const k of kinds) {
    const a = s.adapt[k];
    body += "• " + (ADAPT_KINDS[k] || k) + ": stage " + a.stage + "/4 (" + (a.stage * 25) + "% resist)" + (s.focus === k ? " [FOCUS]" : "") + (s.pins.includes(k) ? " [PINNED]" : "") + "\n";
  }
  const f = new ActionFormData();
  f.title("§bStatus");
  f.body(body);
  f.button("§aBack to menu");
  f.button("§eToggle Break blocks: " + (s.breakBlocks ? "ON" : "OFF"));
  f.show(p).then(r => {
    if (r.canceled) return;
    if (r.selection === 0) openMainMenu(p);
    else if (r.selection === 1) { const st = getState(p); st.breakBlocks = !st.breakBlocks; saveState(p, st); msg(p, "Block breaking: " + (st.breakBlocks ? "ON — World Slash and slams WILL destroy blocks." : "OFF")); openStatus(p); }
  }).catch(() => {});
}

function openHelp(p) {
  const f = new ActionFormData();
  f.title("§eHow to play");
  f.body("1. Find the Eight-Handled Wheel (chests, Shadow Gates, Wandering Trader).\n2. Use the wheel: Summon the General — alone. Nobody may help.\n3. When its body falls, the WHEEL is its true self: break the wheel before a new body grows (5 seconds).\n4. Tamed! Use the wheel again to open this menu and TRANSFORM.\n5. In form, open Skills to fight: Sword of Extermination, Barrage, Roar, Dash, Grab, World Slash.\n6. Getting hurt turns the wheel: adapt to what hurts you. At 100% that thing does nothing to you.\n7. World Slash unlocks when you fully adapt to slashing.\n8. Skin Roulette (chests) gives new skins. Shadow Gates open at night, far from spawn — win one for its skin.\n9. Everything is touch: items + this menu. No keyboard needed.");
  f.button("§aBack");
  f.show(p).then(() => openMainMenu(p)).catch(() => {});
}

function openSkills(p) {
  const s = getState(p);
  const f = new ActionFormData();
  f.title("§cSkills");
  f.body(s.form ? "You are Mahoraga. Tap a skill to cast it." : "You must be transformed to use skills. (Forced Turn works as human too.)");
  for (const sk of SKILLS) {
    const cd = cdLeft(p, sk[0]);
    const lock = sk[0] === "world_slash" && !s.wsUnlocked ? " [LOCKED — adapt 100% to slashing]" :
                 sk[0] === "world_slash" && s.wsGauge < 100 ? " [needs 100% WS gauge]" : "";
    f.button("§l" + sk[1] + "§r" + (cd > 0 ? " (" + cd + "s)" : "") + lock + "\n§7" + sk[3]);
  }
  f.button("§7Back to menu");
  f.show(p).then(r => {
    if (r.canceled) return;
    if (r.selection === SKILLS.length) { openMainMenu(p); return; }
    castSkill(p, SKILLS[r.selection][0]);
  }).catch(() => {});
}

function openAdapt(p) {
  const s = getState(p);
  const f = new ActionFormData();
  f.title("§aAdaptation — the Wheel");
  let body = "Mode: " + (s.focus === "auto" ? "AUTO — the wheel works on what hurt you most lately" : "FOCUS — " + (ADAPT_KINDS[s.focus] || s.focus) + " (x1.5)") + "\n\nTap a kind to focus it. Tap again to go back to Auto.\n";
  const kinds = Object.keys(s.adapt);
  if (!kinds.length) body += "\nNothing adapted yet. Get hurt.\n";
  for (const k of kinds) {
    const a = s.adapt[k];
    body += "• " + (ADAPT_KINDS[k] || k) + " — stage " + a.stage + "/4 (" + (a.stage * 25) + "%)" + (s.focus === k ? " [FOCUS]" : "") + "\n";
  }
  f.body(body);
  f.button("§eMode: " + (s.focus === "auto" ? "AUTO" : "FOCUS") + " — tap to switch to " + (s.focus === "auto" ? "pick a focus" : "AUTO"));
  for (const k of kinds) f.button((ADAPT_KINDS[k] || k) + " — " + s.adapt[k].stage + "/4" + (s.focus === k ? " [FOCUS]" : ""));
  f.button("§7Back to menu");
  f.show(p).then(r => {
    if (r.canceled) return;
    const st = getState(p);
    if (r.selection === 0) {
      if (st.focus !== "auto") { st.focus = "auto"; saveState(p, st); msg(p, "Wheel: AUTO."); }
      else msg(p, "Tap a kind below to focus it.");
      openAdapt(p); return;
    }
    const idx = r.selection - 1;
    if (idx === kinds.length) { openMainMenu(p); return; }
    const k = kinds[idx];
    st.focus = st.focus === k ? "auto" : k;
    saveState(p, st);
    msg(p, st.focus === "auto" ? "Wheel: AUTO." : "Wheel focused on " + (ADAPT_KINDS[k] || k) + " (x1.5).");
    openAdapt(p);
  }).catch(() => {});
}

function openSkins(p) {
  const s = getState(p);
  const f = new ActionFormData();
  f.title("§dSkins");
  f.body("Owned " + s.owned.length + " / " + (SKINS.length + 1) + ". Wearing: " + skinName(s.skin) + ".\nGet more from Skin Roulette (chests, Wandering Trader) or by winning Shadow Gates.");
  f.button("Plain (original)\n§7" + (s.skin === "plain" ? "WEARING" : "Tap to wear"));
  for (const sk of SKINS) {
    const owned = s.owned.includes(sk[0]);
    f.button(sk[1] + " §8[" + RARITY_NAME[sk[2]] + "]§r\n§7" + (s.skin === sk[0] ? "WEARING" : owned ? "Tap to wear" : "Locked — roulette / Shadow Gate"));
  }
  f.button("§7Back to menu");
  f.show(p).then(r => {
    if (r.canceled) return;
    if (r.selection === SKINS.length + 1) { openMainMenu(p); return; }
    const st = getState(p);
    const id = r.selection === 0 ? "plain" : SKINS[r.selection - 1][0];
    if (!st.owned.includes(id)) { msg(p, "Locked. Get it from the Skin Roulette or a Shadow Gate."); openSkins(p); return; }
    st.skin = id; saveState(p, st);
    msg(p, "Wearing: " + skinName(id) + ".");
    openSkins(p);
  }).catch(() => {});
}

function openVows(p) {
  const s = getState(p);
  const f = new ActionFormData();
  f.title("§5Binding Vows");
  f.body("Vow points: " + s.vowPoints + " (earn 1 by taming, 1 per Shadow Gate won, 1 per full adaptation).\nTap a vow to unlock it (1 point).");
  for (const v of VOWS) {
    const owned = s.vows.includes(v[0]);
    f.button(v[1] + "\n§7" + (owned ? "UNLOCKED" : v[2]));
  }
  f.button("§7Back to menu");
  f.show(p).then(r => {
    if (r.canceled) return;
    if (r.selection === VOWS.length) { openMainMenu(p); return; }
    const st = getState(p);
    const v = VOWS[r.selection];
    if (st.vows.includes(v[0])) { msg(p, v[1] + " is already yours."); openVows(p); return; }
    if (st.vowPoints < 1) { msg(p, "No vow points. Tame, win a Shadow Gate, or fully adapt to something."); openVows(p); return; }
    st.vowPoints -= 1; st.vows.push(v[0]); saveState(p, st);
    msg(p, "Vow unlocked: " + v[1] + ".");
    openVows(p);
  }).catch(() => {});
}

function openAlly(p) {
  const s = getState(p);
  const f = new ActionFormData();
  f.title("§aThe General — Ally");
  f.body("Call your tamed General to fight beside you. It wears your skin.\nMode: " + s.allyMode + "\nPassive: harms no one, follows you.\nGuard: only what attacks you.\nHostile: every monster nearby.\nBerserk: everything nearby (never you).");
  f.button("§6Call the General\n§rSummon it to fight beside you");
  f.button("§7Send it back\n§rIt sinks into your shadow");
  f.button("§eMode: " + s.allyMode + " — tap to change");
  f.button("§bCall the Divine Dogs + Toad\n§rYour shikigami fight beside you");
  f.button("§7Back to menu");
  f.show(p).then(r => {
    if (r.canceled) return;
    const st = getState(p);
    if (r.selection === 0) summonAlly(p);
    else if (r.selection === 1) dismissAlly(p);
    else if (r.selection === 2) {
      const modes = ["passive", "guard", "hostile", "berserk"];
      st.allyMode = modes[(modes.indexOf(st.allyMode) + 1) % 4];
      saveState(p, st); msg(p, "Ally mode: " + st.allyMode + ".");
      openAlly(p);
    }
    else if (r.selection === 3) summonShikigami(p);
    else if (r.selection === 4) openMainMenu(p);
  }).catch(() => {});
}

function confirmRelease(p) {
  const f = new MessageFormData();
  f.title("§8Black Wheel");
  f.body("Release your bond with the General? You go back to human. Your adaptation and vows stay saved if you tame again.");
  f.button1("§cRelease the bond");
  f.button2("§aKeep it");
  f.show(p).then(r => {
    if (r.canceled) return;
    if (r.selection === 0) {
      const st = getState(p);
      if (st.form) revertForm(p, "");
      st.tamed = false; st.form = false; st.wsUnlocked = false; st.wsGauge = 0;
      saveState(p, st);
      msg(p, "§8The black wheel turns once. The General lets go of you.");
      sound(p.dimension, "njmaho.adapt", p.location, 1.0, 0.7);
    } else openMainMenu(p);
  }).catch(() => {});
}

// ---------------------------------------------------------------- ritual / taming
function startRitual(p) {
  const s = getState(p);
  if (s.tamed) { msg(p, "You already hold the General's power."); return; }
  if (RT.rituals.some(r => r.ownerId === p.id)) { msg(p, "Your ritual is already open."); return; }
  // the wheel is consumed to call him (the caller holds the wheel item)
  const inv = p.getComponent("minecraft:inventory");
  const slot = inv.container.getSlot(p.selectedSlotIndex);
  if (!slot || slot.typeId !== NS + ":eight_handled_wheel") {
    msg(p, "You need the Eight-Handled Wheel in your hand to call him.");
    return;
  }
  if (slot.amount <= 1) inv.container.setItem(p.selectedSlotIndex, undefined);
  else { slot.amount -= 1; inv.container.setItem(p.selectedSlotIndex, slot); }

  const dim = p.dimension;
  const loc = p.location;
  // divine dogs + toad chant slots (16 blocks out)
  const dogs = [];
  for (const off of [[-16, 0], [16, 0]]) {
    const d = dim.spawnEntity(NS + ":divine_dog_black", { x: loc.x + off[0], y: loc.y, z: loc.z + off[1] });
    d.addTag("maho_ritual"); d.addTag("owner_" + p.id); dogs.push(d.id);
  }
  const toad = dim.spawnEntity(NS + ":toad", { x: loc.x, y: loc.y, z: loc.z + 16 });
  toad.addTag("maho_ritual"); toad.addTag("owner_" + p.id);

  const r = { ownerId: p.id, ownerName: p.name, anchor: { x: loc.x, y: loc.y, z: loc.z },
              bossId: null, wheelId: null, wheelTicks: 0, phase: "chant", dogs, toadId: toad.id, endTick: tickNow() + 60, spawnTick: 0 };
  RT.rituals.push(r);
  msg(p, "§6The divine dogs and the toad take their places. The ritual begins — 16 blocks away, the General is coming.");
  sound(dim, "njmaho.mahoraga_summon", loc, 1.0, 1.0);
  // chant over 3 seconds
  const chants = ["§6With this treasure, I summon.", "§6The Eight-Handled Sword...", "§6Divergent Sila...", "§6Divine General...", "§6MAHORAGA!"];
  chants.forEach((c, i) => system.runTimeout(() => { const pl = world.getPlayers().find(x => x.id === p.id); if (pl) title(pl, c); }, 12 * (i + 1)));
  system.runTimeout(() => {
    const pl = world.getPlayers().find(x => x.id === p.id);
    const rt = RT.rituals.find(x => x.ownerId === p.id);
    if (!pl || !rt) return;
    const f = fwd2D(pl);
    const boss = pl.dimension.spawnEntity(NS + ":mahoraga", { x: rt.anchor.x + f.x * 3.6, y: rt.anchor.y, z: rt.anchor.z + f.z * 3.6 });
    boss.addTag("maho_boss"); boss.addTag("owner_" + p.id);
    boss.nameTag = "Divine General Mahoraga";
    rt.bossId = boss.id; rt.phase = "fight"; rt.spawnTick = tickNow();
    msg(pl, "§c§lThe Divine General Mahoraga descends. Nobody may help you — fight it ALONE.");
    title(pl, "§c§lMAHORAGA", "§7Tame it — or die");
    sound(pl.dimension, "njmaho.mahoraga_summon", boss.location, 1.0, 1.0);
    burst(pl.dimension, "minecraft:explosion_particle", boss.location, 16);
  }, 60);
}

function ritualTick() {
  for (let i = RT.rituals.length - 1; i >= 0; i--) {
    const r = RT.rituals[i];
    const owner = world.getPlayers().find(x => x.id === r.ownerId);
    if (!owner) { RT.rituals.splice(i, 1); continue; }
    const dim = owner.dimension;
    const anchor = r.anchor;
    // barrier: nobody else inside 20 blocks of the anchor; the owner may not leave
    for (const pl of dim.getPlayers({ location: anchor, maxDistance: 26 })) {
      const d = Math.hypot(pl.location.x - anchor.x, pl.location.z - anchor.z);
      if (pl.id !== r.ownerId && d < 20) {
        const f = { x: (pl.location.x - anchor.x) / (d || 1), z: (pl.location.z - anchor.z) / (d || 1) };
        pl.teleport({ x: anchor.x + f.x * 21, y: pl.location.y, z: anchor.z + f.z * 21 });
        msg(pl, "§6The ritual is sealed. Only the summoner may face the General.");
      }
    }
    if (r.phase === "fight" || r.phase === "wheel") {
      const od = Math.hypot(owner.location.x - anchor.x, owner.location.z - anchor.z);
      if (od > 20) {
        // owner left the arena: 2 seconds grace, then the wheel is lost
        if (!r.leaveTick) r.leaveTick = tickNow();
        else if (tickNow() - r.leaveTick > 40) {
          msg(owner, "§cYou left the ritual. The wheel is lost.");
          RT.rituals.splice(i, 1);
          continue;
        }
      } else r.leaveTick = 0;
    }
    if (r.phase === "wheel") {
      r.wheelTicks++;
      if (r.wheelTicks >= 100) { // 5 seconds — the body regrows at 40% health
        const wheel = entById(dim, r.wheelId);
        if (wheel) { try { wheel.remove(); } catch (e) {} }
        const boss = dim.spawnEntity(NS + ":mahoraga", { x: anchor.x, y: anchor.y, z: anchor.z });
        boss.addTag("maho_boss"); boss.addTag("owner_" + r.ownerId);
        boss.nameTag = "Divine General Mahoraga";
        const hc = boss.getComponent("minecraft:health");
        try { hc.setCurrentValue(200); } catch (e) {}
        r.bossId = boss.id; r.wheelId = null; r.phase = "fight"; r.wheelTicks = 0;
        msg(owner, "§cThe wheel turns — a new body grows from it. The fight is not over.");
      }
    }
    // end when owner is far away / done (tamed cleanup happens in entityDie)
    if (tickNow() > r.endTick && r.phase === "chant") { /* chant waits for spawn */ }
  }
}

function bossFell(dim, boss, ownerId) {
  // the body fell: the WHEEL is its true self
  const wheel = dim.spawnEntity(NS + ":wheel_body", { x: boss.location.x, y: boss.location.y + 1, z: boss.location.z });
  wheel.addTag("maho_wheel"); wheel.addTag("owner_" + ownerId);
  wheel.nameTag = "§6The Wheel — break it!";
  const owner = world.getPlayers().find(x => x.id === ownerId);
  if (owner) {
    msg(owner, "§6§lIts body fell — but the WHEEL is its true self! Break the wheel NOW, before a new body grows (5 seconds)!");
    sound(dim, "njmaho.adapt", wheel.location, 1.0, 1.2);
  }
  return wheel.id;
}

function tamePlayer(ownerId) {
  const owner = world.getPlayers().find(x => x.id === ownerId);
  const r = RT.rituals.find(x => x.ownerId === ownerId);
  if (r) {
    // clean the chant shikigami
    for (const id of r.dogs) { const e = entById(owner.dimension, id); if (e) { try { e.remove(); } catch (e2) {} } }
    const t = entById(owner.dimension, r.toadId); if (t) { try { t.remove(); } catch (e) {} }
    RT.rituals.splice(RT.rituals.indexOf(r), 1);
  }
  if (!owner) return;
  const s = getState(owner);
  s.tamed = true; s.vowPoints += 1; saveState(owner, s);
  msg(owner, "§6§lTAMED! §rThe Divine General Mahoraga is yours. Use the Eight-Handled Wheel to TRANSFORM.");
  title(owner, "§6§lTAMED", "§7Mahoraga answers to you");
  sound(owner.dimension, "njmaho.mahoraga_summon", owner.location, 1.0, 1.0);
  burst(owner.dimension, "minecraft:totem_particle", owner.location, 24);
  giveItem(owner, NS + ":eight_handled_wheel", 1);
}

// ---------------------------------------------------------------- transform
function transform(p) {
  const s = getState(p);
  if (!s.tamed) { msg(p, "You do not hold the General's power yet."); return; }
  if (s.form) { msg(p, "You are already the General."); return; }
  if (!s.noLimit && s.gauge < 25) { msg(p, "Cursed energy too low (" + Math.floor(s.gauge) + "%) — you need at least 25% to transform."); return; }
  // room check: 3 blocks of air above
  const dim = p.dimension;
  for (let dy = 1; dy <= 3; dy++) {
    const b = dim.getBlock({ x: Math.floor(p.location.x), y: Math.floor(p.location.y) + dy, z: Math.floor(p.location.z) });
    if (b && !b.isAir) { msg(p, "No room to transform — you need 3 blocks of free space above you."); return; }
  }
  const puppet = dim.spawnEntity(NS + ":mahoraga_form", { x: p.location.x, y: p.location.y, z: p.location.z });
  try { puppet.getComponent("minecraft:variant").value = skinVariant(s); } catch (e) {}
  puppet.nameTag = "";
  puppet.addTag("maho_puppet"); puppet.addTag("owner_" + p.id);
  RT.puppets[p.id] = puppet.id;
  s.form = true; s.secondLifeUsed = false;
  saveState(p, s);
  p.addEffect("invisibility", 999999, { amplifier: 0, showParticles: false });
  p.addEffect("health_boost", 999999, { amplifier: hasVow(s, "thick_hide") ? 5 : 4, showParticles: false });
  p.addEffect("speed", 999999, { amplifier: hasVow(s, "fleet") ? 1 : 0, showParticles: false });
  p.addEffect("regeneration", 999999, { amplifier: 0, showParticles: false });
  p.addEffect("jump_boost", 999999, { amplifier: 0, showParticles: false });
  p.addEffect("fire_resistance", 999999, { amplifier: 0, showParticles: false });
  p.addEffect("water_breathing", 999999, { amplifier: 0, showParticles: false });
  p.nameTag = "";
  title(p, "§6§lDIVINE GENERAL", "§7Mahoraga");
  sound(dim, "njmaho.mahoraga_summon", p.location, 1.0, 1.0);
  burst(dim, "minecraft:totem_particle", p.location, 24);
  msg(p, "§6You are Mahoraga now. Open the wheel menu for your skills. Cursed energy drains over 60 seconds.");
}

function revertForm(p, note) {
  const s = getState(p);
  if (!s.form) return;
  const pid = RT.puppets[p.id];
  if (pid) { const e = entById(p.dimension, pid); if (e) { try { e.remove(); } catch (e2) {} } delete RT.puppets[p.id]; }
  s.form = false; saveState(p, s);
  for (const ef of ["invisibility", "health_boost", "speed", "regeneration", "jump_boost", "fire_resistance", "water_breathing"])
    try { p.removeEffect(ef); } catch (e) {}
  p.nameTag = p.name;
  if (note) msg(p, note);
  burst(p.dimension, "minecraft:explosion_particle", p.location, 8);
}

// ---------------------------------------------------------------- ally + shikigami
function summonAlly(p) {
  const s = getState(p);
  if (!s.tamed) { msg(p, "Tame the General first."); return; }
  const dim = p.dimension;
  const f = fwd2D(p);
  const ally = dim.spawnEntity(NS + ":mahoraga_ally", { x: p.location.x + f.x * 3, y: p.location.y, z: p.location.z + f.z * 3 });
  try { ally.getComponent("minecraft:variant").value = skinVariant(s); } catch (e) {}
  ally.addTag("maho_ally"); ally.addTag("owner_" + p.id);
  ally.nameTag = "Mahoraga — " + p.name;
  s.allyId = ally.id; saveState(p, s);
  msg(p, "§6The General rises beside you.");
  sound(dim, "njmaho.mahoraga_summon", ally.location, 1.0, 1.0);
}
function dismissAlly(p) {
  const s = getState(p);
  if (s.allyId) { const e = entById(p.dimension, s.allyId); if (e) { try { e.remove(); } catch (e2) {} } s.allyId = undefined; saveState(p, s); msg(p, "The General sinks back into your shadow."); }
  else msg(p, "Your ally is not out right now.");
}
function summonShikigami(p) {
  const dim = p.dimension;
  const f = fwd2D(p);
  const black = dim.spawnEntity(NS + ":divine_dog_black", { x: p.location.x + f.x * 2, y: p.location.y, z: p.location.z + f.z * 2 });
  const white = dim.spawnEntity(NS + ":divine_dog_white", { x: p.location.x - f.x * 2, y: p.location.y, z: p.location.z - f.z * 2 });
  const toad = dim.spawnEntity(NS + ":toad", { x: p.location.x, y: p.location.y, z: p.location.z + f.z * 3 });
  for (const e of [black, white, toad]) { e.addTag("maho_shikigami"); e.addTag("owner_" + p.id); }
  msg(p, "§aThe Divine Dogs and the Toad answer your call.");
  sound(dim, "njmaho.mahoraga_summon", p.location, 1.0, 1.3);
}

// ---------------------------------------------------------------- skins / roulette / key
function rollRoulette(p) {
  const s = getState(p);
  if (Math.random() < 0.5) {
    msg(p, "§7Salt. Nothing. The roulette gives you nothing this time.");
    return;
  }
  const pool = [];
  for (const sk of SKINS) for (let i = 0; i < sk[3]; i++) pool.push(sk);
  const pick = pool[Math.floor(Math.random() * pool.length)];
  if (s.owned.includes(pick[0])) {
    msg(p, "§7You already own " + pick[1] + ". The roulette gives your capsule back.");
    giveItem(p, NS + ":skin_roulette", 1);
    return;
  }
  s.owned.push(pick[0]); saveState(p, s);
  msg(p, "§d§l" + pick[1] + "! §r[" + RARITY_NAME[pick[2]] + "] — new skin! Wear it from the Skins menu.");
  title(p, "§d" + pick[1], RARITY_NAME[pick[2]] + " skin");
  sound(p.dimension, "njmaho.adapt", p.location, 1.0, 1.4);
}
function toggleAllSkins(p) {
  const s = getState(p);
  if (s.owned.length > 1) {
    s.owned = ["plain"]; s.skin = "plain";
    msg(p, "The key turns the other way: all skins sealed away. (Your skin returns to Plain.)");
  } else {
    s.owned = ["plain"].concat(SKINS.map(x => x[0]));
    msg(p, "§dThe Skin Master Key unlocks EVERY skin. All " + (SKINS.length + 1) + " skins are yours.");
  }
  saveState(p, s);
}

// ---------------------------------------------------------------- skills
function hitInCone(dim, center, dir, maxDist, halfAngleDeg, dmg, opts) {
  // damage entities in a cone in front of center
  const out = [];
  const ents = dim.getEntities({ location: center, maxDistance: maxDist + 2 });
  for (const e of ents) {
    if (e.typeId === "minecraft:player" && !opts.hitPlayers) continue;
    if (e.typeId.startsWith("njmaho:") && !opts.hitOwn) continue;
    const dx = e.location.x - center.x, dz = e.location.z - center.z;
    const dist = Math.hypot(dx, dz);
    if (dist > maxDist) continue;
    const dot = (dx * dir.x + dz * dir.z) / (dist || 1);
    const ang = Math.acos(Math.max(-1, Math.min(1, dot))) * 180 / Math.PI;
    if (ang > halfAngleDeg) continue;
    try { e.applyDamage(dmg, { cause: opts.cause || "entityAttack", damagingEntity: opts.from }); } catch (e2) {}
    if (opts.fire) try { e.setOnFire(5); } catch (e3) {}
    out.push(e);
  }
  return out;
}
function hitInRadius(dim, center, radius, dmg, opts) {
  const out = [];
  const ents = dim.getEntities({ location: center, maxDistance: radius });
  for (const e of ents) {
    if (e.typeId === "minecraft:player" && !opts.hitPlayers) continue;
    if (e.typeId.startsWith("njmaho:") && !opts.hitOwn) continue;
    try { e.applyDamage(dmg, { cause: opts.cause || "entityAttack", damagingEntity: opts.from }); } catch (e2) {}
    if (opts.fire) try { e.setOnFire(5); } catch (e3) {}
    out.push(e);
  }
  return out;
}

function castSkill(p, id) {
  const s = getState(p);
  if (id === "forced_turn") {
    if (s.gauge < 25 && !s.noLimit) { msg(p, "Forced Turn costs 25% cursed energy."); return; }
    if (s.focus === "auto") { msg(p, "Forced Turn needs a focus — pick one in the Adaptation menu first."); return; }
    s.gauge -= 25;
    addAdapt(p, s, s.focus, ADAPT_STAGE_HITS); // +1 stage instantly
    saveState(p, s);
    msg(p, "§6The wheel turns by force: " + (ADAPT_KINDS[s.focus] || s.focus) + ".");
    sound(p.dimension, "njmaho.adapt", p.location, 1.0, 1.2);
    return;
  }
  if (!s.form) { msg(p, "You must be transformed to use skills."); openMainMenu(p); return; }
  if (onCd(p, id)) { msg(p, "On cooldown — " + cdLeft(p, id) + "s left."); return; }
  const dim = p.dimension;
  const loc = p.location;
  const f = fwd2D(p);
  const dmgMul = effMul(s) * (hasVow(s, "relentless") && p.getComponent("minecraft:health").currentValue < 10 ? 1.2 : 1.0);

  if (id === "combo") {
    hitInCone(dim, loc, f, 3.5, 60, 8 * dmgMul, { from: p });
    burst(dim, "minecraft:crit_particle", inFront(p, 2, 1.2), 6);
    sound(dim, "njmaho.slash", inFront(p, 2, 1.2), 0.8, 1.2);
    return;
  }
  if (id === "exterminate") {
    setCd(p, id, SKILL_CD[id]);
    const hits = hitInCone(dim, loc, f, 12, 45, 20 * dmgMul, { from: p, cause: "entityAttack" });
    // 3x + fire vs undead / cursed
    for (const e of hits) {
      if (e.typeId.includes("zombie") || e.typeId.includes("skeleton") || e.typeId.includes("wither") || e.typeId.includes("phantom") || e.typeId.includes("drowned") || e.typeId.includes("husk") || e.typeId.includes("stray")) {
        try { e.applyDamage(40 * dmgMul, { cause: "entityAttack", damagingEntity: p }); e.setOnFire(5); } catch (e2) {}
      }
    }
    burst(dim, "minecraft:crit_particle", inFront(p, 6, 1.2), 18);
    sound(dim, "njmaho.slash", inFront(p, 6, 1.2), 1.0, 0.9);
    msg(p, "§6Sword of Extermination!");
    return;
  }
  if (id === "barrage") {
    setCd(p, id, SKILL_CD[id]);
    RT.barrage[p.id] = { ticks: 100, hits: 0 };
    msg(p, "§6Punch Barrage!");
    sound(dim, "njmaho.slash", loc, 1.0, 1.4);
    return;
  }
  if (id === "roar") {
    setCd(p, id, SKILL_CD[id]);
    const ents = dim.getEntities({ location: loc, maxDistance: 32 });
    let n = 0;
    for (const e of ents) {
      if (e.typeId === "minecraft:player" || e.typeId.startsWith("njmaho:")) continue;
      try { e.addEffect("slowness", 100, { amplifier: 1 }); e.addEffect("weakness", 100, { amplifier: 0 }); n++; } catch (e2) {}
    }
    msg(p, "§c§lROAR! §r" + n + " mobs turn on you.");
    sound(dim, "njmaho.mahoraga_summon", loc, 1.0, 0.6);
    burst(dim, "minecraft:angry_villager_particle", loc, 12);
    return;
  }
  if (id === "dash") {
    setCd(p, id, SKILL_CD[id]);
    const dest = { x: loc.x + f.x * 6, y: loc.y, z: loc.z + f.z * 6 };
    p.teleport(dest);
    p.addEffect("resistance", 4, { amplifier: 4, showParticles: false });
    burst(dim, "minecraft:explosion_particle", loc, 6);
    burst(dim, "minecraft:explosion_particle", dest, 6);
    return;
  }
  if (id === "shadow") {
    setCd(p, id, SKILL_CD[id]);
    burst(dim, "minecraft:portal_particle", loc, 16);
    const dest = { x: loc.x + f.x * 10, y: loc.y, z: loc.z + f.z * 10 };
    p.teleport(dest);
    p.addEffect("invisibility", 60, { amplifier: 0, showParticles: false });
    burst(dim, "minecraft:portal_particle", dest, 16);
    return;
  }
  if (id === "grab") {
    setCd(p, id, SKILL_CD[id]);
    if (RT.grab[p.id]) { // throw what we hold
      const g = RT.grab[p.id];
      const t = entById(dim, g.targetId);
      if (t) {
        const dest = inFront(p, 12, 1.5);
        t.teleport(dest);
        try { t.applyDamage(12 * dmgMul, { cause: "entityAttack", damagingEntity: p }); } catch (e) {}
        try { t.removeEffect("levitation"); } catch (e2) {}
        burst(dim, "minecraft:crit_particle", dest, 10);
      }
      delete RT.grab[p.id];
      msg(p, "Thrown!");
      return;
    }
    const ents = dim.getEntities({ location: inFront(p, 2, 1.5), maxDistance: 4 });
    for (const e of ents) {
      if (e.typeId === "minecraft:player" || e.typeId.startsWith("njmaho:")) continue;
      try { e.addEffect("levitation", 100, { amplifier: 0 }); } catch (e2) {}
      RT.grab[p.id] = { targetId: e.id, ticks: 100 };
      msg(p, "§6Grabbed! Use Grab again to throw it.");
      sound(dim, "njmaho.slash", loc, 0.8, 0.8);
      return;
    }
    msg(p, "Nothing in front of you to grab.");
    return;
  }
  if (id === "world_slash") {
    if (!s.wsUnlocked) { msg(p, "World Slash is locked. Adapt 100% to slashing first."); return; }
    if (s.wsGauge < 100) { msg(p, "World Slash needs 100% gauge — yours is " + Math.floor(s.wsGauge) + "%."); return; }
    setCd(p, id, SKILL_CD[id]);
    const st = getState(p);
    st.wsGauge = 0; st.wsStacks = Math.min(10, st.wsStacks + 1); saveState(p, st);
    const dir = p.getViewDirection();
    const slashStage = (s.adapt["slash.sword"] ? s.adapt["slash.sword"].stage : 0) + (s.adapt["slash.claw"] ? s.adapt["slash.claw"].stage : 0);
    const dmg = (40 + 4 * Math.min(4, slashStage)) * (1 + 0.05 * st.wsStacks) * dmgMul;
    title(p, "§f§lWORLD SLASH", "§7the world itself is cut");
    sound(dim, "njmaho.world_slash", loc, 1.0, 1.0);
    // wind-up 40 ticks, then the cut travels
    system.runTimeout(() => {
      const pl = world.getPlayers().find(x => x.id === p.id);
      if (!pl) return;
      const d = pl.dimension;
      const origin = { x: pl.location.x, y: pl.location.y + 1.5, z: pl.location.z };
      const v = pl.getViewDirection();
      for (let step = 0; step <= 64; step += 2) {
        const pt = { x: origin.x + v.x * step, y: origin.y + v.y * step, z: origin.z + v.z * step };
        try { d.spawnParticle("minecraft:crit_particle", pt); } catch (e) {}
        if (step % 6 === 0) try { d.spawnParticle("minecraft:explosion_particle", pt); } catch (e2) {}
        // sky split: particles above the line
        try { d.spawnParticle("minecraft:basic_smoke_particle", { x: pt.x, y: pt.y + 6, z: pt.z }); } catch (e3) {}
        const ents = d.getEntities({ location: pt, maxDistance: 3 });
        for (const e of ents) {
          if (e.id === pl.id || e.typeId.startsWith("njmaho:")) continue;
          try { e.applyDamage(dmg, { cause: "entityAttack", damagingEntity: pl }); } catch (e4) {}
        }
        if (s.breakBlocks) {
          try {
            const b = d.getBlock({ x: Math.floor(pt.x), y: Math.floor(pt.y), z: Math.floor(pt.z) });
            if (b && !b.isAir && b.typeId !== "minecraft:bedrock") d.setBlockType({ x: Math.floor(pt.x), y: Math.floor(pt.y), z: Math.floor(pt.z) }, "minecraft:air");
          } catch (e5) {}
        }
      }
      msg(pl, "§fThe world is cut. +" + (st.wsStacks * 5) + "% next World Slash.");
    }, 40);
    return;
  }
  msg(p, "Unknown skill.");
}

// ---------------------------------------------------------------- adaptation
function kindForHurt(ev) {
  const src = ev.damageSource;
  const cause = src.cause;
  const damager = src.damagingEntity;
  const dType = damager ? damager.typeId : "";
  switch (cause) {
    case "entityAttack": {
      if (dType === "minecraft:player") {
        try {
          const inv = damager.getComponent("minecraft:inventory");
          const held = inv.container.getSlot(damager.selectedSlotIndex);
          if (held) {
            if (held.typeId.includes("sword")) return "slash.sword";
            if (held.typeId.includes("axe")) return "slash.axe";
          }
        } catch (e) {}
        return "blunt.fist";
      }
      if (dType.includes("zombie") || dType.includes("skeleton") || dType.includes("spider") || dType.includes("wolf") || dType.includes("fox") || dType.includes("cat") || dType.includes("enderman") || dType.includes("silverfish") || dType.includes("cave_spider") || dType.includes("vex") || dType.includes("ravager")) return "slash.claw";
      if (dType.includes("golem") || dType.includes("warden") || dType.includes("hoglin") || dType.includes("piglin")) return "blunt.heavy";
      if (dType.includes("goat") || dType.includes("ravager")) return "blunt.ram";
      return "slash.claw";
    }
    case "projectile": {
      if (dType.includes("arrow")) return "pierce.arrow";
      if (dType.includes("trident")) return "pierce.trident";
      if (dType.includes("fireball") || dType.includes("shulker")) return "pierce.magic";
      return "pierce.arrow";
    }
    case "fire": case "lava": return "fire";
    case "fall": return "fall";
    case "explosion": return "explosion";
    case "lightning": return "lightning";
    case "magic": return "magic.potion";
    case "wither": return "magic.wither";
    case "drowning": return "drown";
    case "freeze": return "freeze";
    case "thorns": case "contact": return "thorns";
    case "sonicBoom": return "sonic";
    case "anvil": case "fallingBlock": return "blunt.heavy";
    case "soulCampfire": return "fire.soul";
    default: return null;
  }
}

function addAdapt(p, s, kind, amount) {
  if (!kind || !ADAPT_KINDS[kind]) return false;
  if (!s.adapt[kind]) {
    const keys = Object.keys(s.adapt);
    if (keys.length >= ADAPT_MAX_SPOKES) {
      // forget the lowest-stage, non-pinned kind (or the one marked to drop)
      let victim = null;
      for (const k of keys) if (s.drop.includes(k)) { victim = k; break; }
      if (!victim) {
        let lowest = 99;
        for (const k of keys) if (!s.pins.includes(k) && s.adapt[k].stage < lowest) { lowest = s.adapt[k].stage; victim = k; }
      }
      if (!victim) return false;
      delete s.adapt[victim];
      msg(p, "§7The wheel forgot " + (ADAPT_KINDS[victim] || victim) + " to make room.");
    }
    s.adapt[kind] = { stage: 0, prog: 0 };
  }
  const a = s.adapt[kind];
  const mult = (s.focus === kind ? 1.5 : 1) * (hasVow(s, "fast_wheel") ? 1.5 : 1) * (hasVow(s, "quick_study") ? 2 : 1);
  a.prog += amount * mult;
  let leveled = false;
  while (a.prog >= ADAPT_STAGE_HITS && a.stage < 4) {
    a.prog -= ADAPT_STAGE_HITS; a.stage += 1; leveled = true;
    if (a.stage === 4) {
      s.vowPoints += 1;
      msg(p, "§6§lADAPTED — " + (ADAPT_KINDS[kind] || kind) + ": 100%. It cannot hurt you anymore. +1 vow point.");
      if (kind === "slash.sword" || kind === "slash.claw" || kind === "slash.axe") {
        if (!s.wsUnlocked) { s.wsUnlocked = true; msg(p, "§f§lWORLD SLASH UNLOCKED!"); }
      }
      sound(p.dimension, "njmaho.adapt", p.location, 1.0, 1.5);
    }
  }
  if (leveled && a.stage < 4) msg(p, "§6The wheel turns — " + (ADAPT_KINDS[kind] || kind) + ": stage " + a.stage + "/4 (" + (a.stage * 25) + "% resist).");
  if (a.stage >= 4) a.prog = 0;
  return leveled;
}

// ---------------------------------------------------------------- shadow gates
function openGate(dim, anchor, rarity, skinId, ownerId) {
  const boss = dim.spawnEntity(NS + ":mahoraga", { x: anchor.x, y: anchor.y, z: anchor.z });
  boss.addTag("maho_gate_boss");
  if (ownerId) boss.addTag("owner_" + ownerId);
  const variant = skinId === "plain" ? 0 : (SKIN_ID[skinId] || 0);
  try { boss.getComponent("minecraft:variant").value = variant; } catch (e) {}
  const gate = dim.spawnEntity(NS + ":shadow_gate", { x: anchor.x, y: anchor.y + 2, z: anchor.z });
  gate.addTag("maho_gate"); gate.nameTag = "§5Shadow Gate";
  RT.gates.push({ anchor, bossId: boss.id, wheelId: null, wheelTicks: 0, rarity, skinId, openTick: tickNow(), gateId: gate.id });
  for (const pl of world.getPlayers()) msg(pl, "§5§lA Shadow Gate has opened " + (rarity === 2 ? "— LEGENDARY!" : rarity === 1 ? "— Rare." : "") + " Somewhere in the dark, the General waits.");
  sound(dim, "njmaho.mahoraga_summon", anchor, 1.0, 0.8);
}

function gateWin(dim, gate, ownerId) {
  // rewards by rarity
  const owner = ownerId ? world.getPlayers().find(x => x.id === ownerId) : null;
  if (!owner) return;
  const s = getState(owner);
  s.vowPoints += 1;
  if (gate.skinId && !s.owned.includes(gate.skinId)) { s.owned.push(gate.skinId); msg(owner, "§d§lYou won the " + skinName(gate.skinId) + " skin! [" + RARITY_NAME[gate.rarity] + "]"); }
  const roll = Math.random();
  const rouletteChance = [0.3, 0.6, 0.9][gate.rarity];
  if (roll < rouletteChance) { giveItem(owner, NS + ":skin_roulette", 1); msg(owner, "§dThe Gate drops a Skin Roulette."); }
  if (!s.tamed) {
    const wheelChance = [0.03, 0.06, 0.10][gate.rarity];
    if (Math.random() < wheelChance) { giveItem(owner, NS + ":eight_handled_wheel", 1); msg(owner, "§6§lThe Gate drops the EIGHT-HANDLED WHEEL!"); }
  }
  const resetChance = [0.02, 0.05, 0.07][gate.rarity];
  if (Math.random() < resetChance) { giveItem(owner, NS + ":vow_reset", 1); msg(owner, "§5The Gate drops an Unbinding Talisman."); }
  saveState(owner, s);
  msg(owner, "§5§lShadow Gate cleared! +1 vow point.");
  title(owner, "§5§lGATE CLEARED", "§7" + skinName(gate.skinId));
}

// ---------------------------------------------------------------- item use (touch: hold item, tap "Use")
world.afterEvents.itemUse.subscribe(ev => {
  const p = ev.source;
  if (p.typeId !== "minecraft:player") return;
  const id = ev.itemStack.typeId;
  switch (id) {
    case NS + ":eight_handled_wheel": openMainMenu(p); break;
    case NS + ":black_wheel": confirmRelease(p); break;
    case NS + ":skin_roulette": {
      const inv = p.getComponent("minecraft:inventory");
      const slot = inv.container.getSlot(p.selectedSlotIndex);
      if (slot && slot.amount > 1) { slot.amount -= 1; inv.container.setItem(p.selectedSlotIndex, slot); }
      else inv.container.setItem(p.selectedSlotIndex, undefined);
      rollRoulette(p);
      break;
    }
    case NS + ":skin_key": toggleAllSkins(p); break;
    case NS + ":vow_reset": {
      const s = getState(p);
      if (s.vows.length === 0) { msg(p, "No vows to reset."); break; }
      s.vowPoints += s.vows.length; s.vows = []; saveState(p, s);
      const inv = p.getComponent("minecraft:inventory");
      inv.container.setItem(p.selectedSlotIndex, undefined);
      msg(p, "§5All vows are unbound. Your points are back.");
      break;
    }
    case NS + ":gate_seal_common": case NS + ":gate_seal_rare": case NS + ":gate_seal_legendary": {
      const rarity = id.endsWith("common") ? 0 : id.endsWith("rare") ? 1 : 2;
      const f = fwd2D(p);
      const anchor = { x: p.location.x + f.x * 8, y: p.location.y, z: p.location.z + f.z * 8 };
      const pool = SKINS.filter(x => x[2] === rarity && !getState(p).owned.includes(x[0]));
      const skinId = pool.length ? pool[Math.floor(Math.random() * pool.length)][0] : SKINS.filter(x => x[2] === rarity)[Math.floor(Math.random() * SKINS.filter(x => x[2] === rarity).length)][0];
      openGate(p.dimension, anchor, rarity, skinId, p.id);
      const inv = p.getComponent("minecraft:inventory");
      inv.container.setItem(p.selectedSlotIndex, undefined);
      msg(p, "§5The seal shatters — a Shadow Gate tears open in front of you!");
      break;
    }
    case NS + ":op_wheel": {
      const s = getState(p);
      s.tamed = true; s.noLimit = true; s.gauge = 100;
      s.owned = ["plain"].concat(SKINS.map(x => x[0]));
      for (const k of Object.keys(ADAPT_KINDS)) s.adapt[k] = { stage: 4, prog: 0 };
      s.wsUnlocked = true; s.vowPoints = 8;
      saveState(p, s);
      msg(p, "§6§lOP WHEEL: §reverything unlocked. Max adaptation, all skins, World Slash. Use the wheel to transform.");
      break;
    }
    case NS + ":op_plain_wheel": {
      const s = getState(p);
      s.noLimit = !s.noLimit; saveState(p, s);
      msg(p, "No-limit mode: " + (s.noLimit ? "ON — transform without cursed-energy cost." : "OFF"));
      break;
    }
    case NS + ":black_flash_test": {
      const s = getState(p);
      s.bf100 = !s.bf100; saveState(p, s);
      msg(p, "Black Flash 100%: " + (s.bf100 ? "ON — every hit is a Black Flash." : "OFF"));
      break;
    }
    case NS + ":sword_of_extermination": {
      castSkill(p, "exterminate");
      break;
    }
    default: break;
  }
});

// ---------------------------------------------------------------- damage: adaptation, black flash, guard, boss wheel
world.beforeEvents.entityHurt.subscribe(ev => {
  const victim = ev.hurtEntity;
  const cause = ev.damageSource.cause;
  // --- the player is hurt: adaptation + guard ---
  if (victim.typeId === "minecraft:player") {
    const s = getState(victim);
    if (!s.tamed) return;
    const kind = kindForHurt(ev);
    if (kind) {
      // boss adaptation does not apply here; this is the player
      if (s.form && s.guardOn) {
        ev.damage *= 0.15;
        s.guardMeter -= ev.damage * 0.5;
        if (s.guardMeter <= 0) {
          s.guardOn = false; s.guardMeter = 0;
          msg(victim, "§c§lGUARD BREAK! §rYou are exposed.");
          try { victim.addEffect("slowness", 34, { amplifier: 1 }); } catch (e) {}
        }
        saveState(victim, s);
      }
      const a = s.adapt[kind];
      if (a && a.stage > 0) {
        ev.damage *= (1 - 0.25 * a.stage);
        if (a.stage >= 4) {
          ev.cancel = true;
          try { victim.dimension.playSound("njmaho.adapt", victim.location, { volume: 0.8, pitch: 2.0 }); } catch (e) {}
          bar(victim, "§6" + (ADAPT_KINDS[kind] || kind) + " — fully adapted. It does nothing.");
          return;
        }
      }
      if (hasVow(s, "foresight") && s.form) ev.damage *= 0.75;
      // progress the wheel (after the hit lands; tracked in afterEvents)
      addAdapt(victim, s, kind, 1);
      saveState(victim, s);
    }
    return;
  }
  // --- the boss is hurt: ITS adaptation (the boss adapts to YOU) ---
  if (victim.typeId === NS + ":mahoraga" && victim.hasTag("maho_boss")) {
    const kind = kindForHurt(ev);
    if (!kind) return;
    const m = RT.bossAdapt[victim.id] || {};
    const stage = m[kind] || 0;
    if (stage > 0) {
      ev.damage *= (1 - 0.25 * stage);
      if (stage >= 4) { ev.cancel = true; return; }
    }
    m[kind] = stage;
    RT.bossAdapt[victim.id] = m;
    // count hits: 3 hits of the same kind -> +1 stage
    const key = victim.id + ":" + kind;
    RT.bossAdapt[key] = (RT.bossAdapt[key] || 0) + 1;
    if (RT.bossAdapt[key] >= 3) {
      RT.bossAdapt[key] = 0;
      if (stage < 4) {
        m[kind] = stage + 1;
        const owner = world.getPlayers().find(x => victim.hasTag("owner_" + x.id));
        if (owner) msg(owner, "§cThe General adapts to " + (ADAPT_KINDS[kind] || kind) + " — stage " + (stage + 1) + "/4.");
        sound(victim.dimension, "njmaho.adapt", victim.location, 1.0, 1.0);
      }
    }
    return;
  }
  // --- a transformed player's punch: Black Flash ---
  if (ev.damageSource.damagingEntity && ev.damageSource.damagingEntity.typeId === "minecraft:player") {
    const atk = ev.damageSource.damagingEntity;
    const s = getState(atk);
    if (s.form && (s.bf100 || Math.random() < 0.10)) {
      ev.damage *= 2.5;
      system.runTimeout(() => {
        try { atk.dimension.spawnParticle("minecraft:critical_hit_emitter", ev.hurtEntity.location); } catch (e) {}
        sound(atk.dimension, "njmaho.black_flash", ev.hurtEntity.location, 1.0, 1.0);
        title(atk, "§c§lBLACK FLASH", "§72.5x damage");
      }, 1);
    }
  }
});

// ---------------------------------------------------------------- death events: boss -> wheel -> tamed; gate boss -> wheel -> win
world.afterEvents.entityDie.subscribe(ev => {
  const e = ev.deadEntity;
  const dim = e.dimension;
  if (e.typeId === NS + ":mahoraga" && e.hasTag("maho_boss")) {
    const ownerId = [...e.getTags()].find(t => t.startsWith("owner_"))?.slice(6);
    const r = RT.rituals.find(x => x.ownerId === ownerId);
    if (r) {
      r.phase = "wheel"; r.wheelTicks = 0;
      r.wheelId = bossFell(dim, e, ownerId);
    }
    delete RT.bossAdapt[e.id];
    return;
  }
  if (e.typeId === NS + ":wheel_body" && e.hasTag("maho_wheel")) {
    const ownerId = [...e.getTags()].find(t => t.startsWith("owner_"))?.slice(6);
    tamePlayer(ownerId);
    return;
  }
  if (e.typeId === NS + ":mahoraga" && e.hasTag("maho_gate_boss")) {
    const g = RT.gates.find(x => x.bossId === e.id);
    if (g) {
      const wheel = dim.spawnEntity(NS + ":wheel_body", { x: e.location.x, y: e.location.y + 1, z: e.location.z });
      wheel.addTag("maho_gate_wheel"); wheel.addTag("owner_" + (e.getTags().find(t => t.startsWith("owner_")) || "none").slice(6));
      wheel.nameTag = "§5Gate Wheel — break it!";
      g.wheelId = wheel.id; g.wheelTicks = 0;
    }
    return;
  }
  if (e.typeId === NS + ":wheel_body" && e.hasTag("maho_gate_wheel")) {
    const g = RT.gates.find(x => x.wheelId === e.id);
    if (g) {
      const ownerId = [...e.getTags()].find(t => t.startsWith("owner_"))?.slice(6);
      gateWin(dim, g, ownerId);
      const gateEnt = entById(dim, g.gateId); if (gateEnt) { try { gateEnt.remove(); } catch (e2) {} }
      RT.gates.splice(RT.gates.indexOf(g), 1);
    }
    return;
  }
  // player died while transformed -> revert (power stays)
  if (e.typeId === "minecraft:player") {
    const s = getState(e);
    if (s.form) {
      const pid = RT.puppets[e.id];
      if (pid) { const pup = entById(e.dimension, pid); if (pup) { try { pup.remove(); } catch (e2) {} } delete RT.puppets[e.id]; }
      s.form = false; saveState(e, s);
      for (const ef of ["invisibility", "health_boost", "speed", "regeneration", "jump_boost", "fire_resistance", "water_breathing"])
        try { e.removeEffect(ef); } catch (e3) {}
    }
  }
});

// ---------------------------------------------------------------- tick loop
system.runInterval(() => {
  const now = tickNow();
  ritualTick();

  // gate spawner: every 60s, night, >1500 blocks from spawn, max 2 open
  RT.gateTimer++;
  if (RT.gateTimer >= 1200) {
    RT.gateTimer = 0;
    for (const pl of world.getPlayers()) {
      const t = pl.dimension.getTimeOfDay ? 0 : 0;
      const tod = world.getTimeOfDay ? world.getTimeOfDay() : 0;
      const dist = Math.hypot(pl.location.x, pl.location.z);
      if (tod >= 13000 && tod <= 23000 && dist >= 1500 && RT.gates.length < 2 && Math.random() < 0.12) {
        const f = fwd2D(pl);
        const anchor = { x: pl.location.x + f.x * 20, y: pl.location.y, z: pl.location.z + f.z * 20 };
        const rarity = Math.random() < 0.7 ? 0 : Math.random() < 0.75 ? 1 : 2;
        const pool = SKINS.filter(x => x[2] === rarity);
        const skinId = pool[Math.floor(Math.random() * pool.length)][0];
        openGate(pl.dimension, anchor, rarity, skinId, pl.id);
      }
    }
    // dawn: close gates
    const tod = world.getTimeOfDay ? world.getTimeOfDay() : 0;
    if (tod >= 0 && tod < 200 && RT.gates.length) {
      for (const g of RT.gates) {
        const boss = entById(world.getDimension("overworld"), g.bossId);
        if (boss) { try { boss.remove(); } catch (e) {} }
        const gateEnt = entById(world.getDimension("overworld"), g.gateId);
        if (gateEnt) { try { gateEnt.remove(); } catch (e2) {} }
      }
      RT.gates.length = 0;
      for (const pl of world.getPlayers()) msg(pl, "§7Dawn breaks. The Shadow Gates close.");
    }
  }

  // gate wheel regrow (90 HP wheel, 5s)
  for (let i = RT.gates.length - 1; i >= 0; i--) {
    const g = RT.gates[i];
    if (g.wheelId) {
      g.wheelTicks++;
      if (g.wheelTicks >= 100) {
        const wheel = entById(world.getDimension("overworld"), g.wheelId);
        if (wheel) { try { wheel.remove(); } catch (e) {} }
        const boss = world.getDimension("overworld").spawnEntity(NS + ":mahoraga", { x: g.anchor.x, y: g.anchor.y, z: g.anchor.z });
        boss.addTag("maho_gate_boss");
        g.bossId = boss.id; g.wheelId = null; g.wheelTicks = 0;
        for (const pl of world.getPlayers()) msg(pl, "§cThe Gate's wheel turns — the General returns, stronger.");
      }
    }
  }

  // players: gauge, puppet sync, barrage, grab, ally, HUD
  for (const p of world.getPlayers()) {
    const s = getState(p);
    let dirty = false;
    if (s.form) {
      if (!s.noLimit) { s.gauge -= 100 / 1200; dirty = true; }
      // sync puppet to the player
      const pid = RT.puppets[p.id];
      if (pid) {
        const pup = entById(p.dimension, pid);
        if (pup) {
          try {
            pup.teleport({ x: p.location.x, y: p.location.y, z: p.location.z }, { rotation: { x: p.getRotation().x, y: p.getRotation().y } });
            try { pup.getComponent("minecraft:variant").value = skinVariant(s); } catch (e) {}
          } catch (e2) {}
        }
      }
      if (s.gauge <= 0) {
        s.gauge = 0;
        revertForm(p, "§7Your cursed energy ran out. You turn back to human.");
        saveState(p, s);
        continue;
      }
      // barrage tick
      const b = RT.barrage[p.id];
      if (b) {
        b.ticks -= 1;
        if (b.ticks % 10 === 0) {
          const hits = hitInRadius(p.dimension, p.location, 5, 2 * effMul(s), { from: p });
          b.hits += hits.length;
          burst(p.dimension, "minecraft:crit_particle", inFront(p, 3, 1.2), 4);
        }
        if (b.ticks <= 0) {
          const fin = hitInRadius(p.dimension, p.location, 5, (18 + 0.2 * b.hits) * effMul(s), { from: p });
          sound(p.dimension, "njmaho.slash", p.location, 1.0, 0.7);
          msg(p, "§6Barrage finished — " + b.hits + " hits, final blow " + Math.floor(18 + 0.2 * b.hits) + " damage.");
          delete RT.barrage[p.id];
        }
      }
      // grab hold: target floats 1.5 blocks in front
      const g = RT.grab[p.id];
      if (g) {
        g.ticks -= 1;
        const t = entById(p.dimension, g.targetId);
        if (t) {
          const dest = inFront(p, 1.5, 1.6);
          try { t.teleport(dest); } catch (e) {}
        }
        if (g.ticks <= 0) { delete RT.grab[p.id]; msg(p, "You let go."); }
      }
      // HUD
      if (now % 20 === 0) bar(p, "§c❤ " + Math.floor(p.getComponent("minecraft:health").currentValue) + "  §6Cursed energy: " + Math.floor(s.gauge) + "%  §fWorld Slash: " + Math.floor(s.wsGauge) + "%" + (s.wsUnlocked ? "" : " (locked)"));
    } else {
      if (s.tamed && s.gauge < 100 && !s.noLimit) { s.gauge = Math.min(100, s.gauge + 100 / 1200); dirty = true; }
      if (s.wsGauge < 100) {
        // world slash gauge: 1% per 5 damage dealt while transformed handled in afterEvents; here: slow trickle? no — only from hits
      }
      if (now % 100 === 0 && s.tamed) bar(p, "§6Cursed energy: " + Math.floor(s.gauge) + "%  §fWorld Slash gauge: " + Math.floor(s.wsGauge) + "%");
    }
    // ally follow + modes
    if (s.allyId) {
      const ally = entById(p.dimension, s.allyId);
      if (ally) {
        const d = Math.hypot(ally.location.x - p.location.x, ally.location.z - p.location.z);
        if (d > 30) { try { ally.teleport({ x: p.location.x + 2, y: p.location.y, z: p.location.z + 2 }); } catch (e) {} }
        else if (d > 9 && s.allyMode === "passive") {
          try { ally.applyImpulse({ x: (p.location.x - ally.location.x) * 0.05, y: 0, z: (p.location.z - ally.location.z) * 0.05 }); } catch (e2) {}
        }
        if (s.allyMode === "passive") { try { ally.addEffect("weakness", 25, { amplifier: 255, showParticles: false }); } catch (e3) {} }
        else if (s.allyMode === "berserk") { try { ally.addEffect("strength", 25, { amplifier: 1, showParticles: false }); } catch (e4) {} }
      } else { s.allyId = undefined; dirty = true; }
    }
    if (dirty) saveState(p, s);
  }
}, 1);

// world slash gauge: 1% per 5 damage dealt while transformed
world.afterEvents.entityHurt.subscribe(ev => {
  const src = ev.damageSource.damagingEntity;
  if (!src || src.typeId !== "minecraft:player") return;
  const s = getState(src);
  if (!s.form) return;
  const before = s.wsGauge;
  s.wsGauge = Math.min(100, s.wsGauge + ev.damage / 5);
  if (Math.floor(s.wsGauge) !== Math.floor(before)) saveState(src, s);
  if (s.wsGauge >= 100 && before < 100) msg(src, "§f§lWorld Slash gauge full! Open the wheel menu and cut the world.");
});

// ---------------------------------------------------------------- loot: chests, trader, wither
world.afterEvents.playerSpawn.subscribe(ev => {
  const p = ev.player;
  if (!ev.initialSpawn) return;
  const s = getState(p);
  if (!s.seenIntro) {
    s.seenIntro = true; saveState(p, s);
    system.runTimeout(() => {
      msg(p, "§6§lMahoraga NJ " + VERSION + "§r — Find the Eight-Handled Wheel to summon the Divine General. Use the wheel to open the menu. (All touch — no keyboard.)");
    }, 40);
  }
});

// loot injection: on first load of a chunk, a Wandering Trader nearby sells our items (approx. via trader spawn event)
world.afterEvents.entitySpawn.subscribe(ev => {
  const e = ev.entity;
  if (e.typeId === "minecraft:wandering_trader") {
    // the trader sometimes carries our goods: drop a roulette + wheel chance near him
    if (Math.random() < 0.5) {
      try { e.dimension.spawnItem(new ItemStack(NS + ":skin_roulette", 1), { x: e.location.x + 1, y: e.location.y + 1, z: e.location.z }); } catch (err) {}
    }
  }
  if (e.typeId === "minecraft:wither") {
    try { e.dimension.spawnItem(new ItemStack(NS + ":eight_handled_wheel", 1), { x: e.location.x, y: e.location.y + 1, z: e.location.z }); } catch (err) {}
  }
});

world.sendMessage("§6Mahoraga NJ " + VERSION + " loaded — the Divine General waits.");
