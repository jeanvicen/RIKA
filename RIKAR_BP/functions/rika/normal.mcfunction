# RIKAR 0neajx v2.1.1 — volta a Rika ao tamanho e humor normais
event entity @e[type=rika:rika,r=64,c=1] rika:normal
playsound mob.ghast.moan @s ~ ~ ~ 1 1
execute at @e[type=rika:rika,r=64,c=1] run particle minecraft:enchanting_table_particle ~ ~2 ~
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou ao normal."}]}
