# RIKAR 0neajx v2.1.1 — MODO GIGANTE: Rika fica 2.5x maior, 4000 de vida, dano 150. Monta nela para voar/carregar.
event entity @e[type=rika:rika,r=64,c=1] rika:giant
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
playsound mob.wither.hurt @a ~ ~ ~ 1 0.9
execute at @e[type=rika:rika,r=64,c=1] run particle rika:cursed_burst ~ ~2 ~
execute at @e[type=rika:rika,r=64,c=1] run particle minecraft:dragon_breath_trail ~ ~3 ~
titleraw @a title {"rawtext":[{"text":"§5§lRIKA GIGANTE!"}]}
tellraw @a {"rawtext":[{"text":"§5§lRIKA GIGANTE! §r§fEla cresceu 2.5x. Interage com ela para montar e voar."}]}
