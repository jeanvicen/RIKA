# RIKAR 0neajx v2.1.1 — Rika grita (o grito verdadeiro dela)
event entity @e[type=rika:rika,r=64,c=1] rika:scream
playsound mob.ghast.scream @a ~ ~ ~ 1 0.6
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.7
playsound mob.warden.roar @a ~ ~ ~ 1 0.9
execute at @e[type=rika:rika,r=64,c=1] run particle rika:cursed_burst ~ ~3 ~
execute at @e[type=rika:rika,r=64,c=1] run particle minecraft:sonic_explosion ~ ~3 ~
titleraw @a title {"rawtext":[{"text":"§5§lRIKA GRITOU!"}]}
tellraw @a {"rawtext":[{"text":"§5§lRIKA: §r§fNINGUÉM MEX E COM ELE!"}]}
