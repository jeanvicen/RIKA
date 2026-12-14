# RIKAR 0neajx v2.1.1 — MODO FÚRIA: Rika fica gigante de raiva, dano 200, rugido que joga tudo longe
event entity @e[type=rika:rika,r=64,c=1] rika:rage
playsound mob.warden.roar @a ~ ~ ~ 1 0.8
playsound mob.ghast.scream @a ~ ~ ~ 1 0.5
playsound mob.wither.spawn @a ~ ~ ~ 1 0.7
execute at @e[type=rika:rika,r=64,c=1] run particle rika:cursed_burst ~ ~2 ~
execute at @e[type=rika:rika,r=64,c=1] run particle minecraft:knockback_roar_particle ~ ~2 ~
particle minecraft:sonic_explosion ~ ~2 ~
titleraw @a title {"rawtext":[{"text":"§4§lMODO FÚRIA!"}]}
tellraw @a {"rawtext":[{"text":"§4§lMODO FÚRIA! §r§fA Rika está furiosa — dano 200, rugido com empurrão. Ela NUNCA te machuca."}]}
