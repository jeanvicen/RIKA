# RIKAR 0neajx v2.1.1 — despede a Rika (ela afunda na sombra e some)
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.6
playsound mob.ghast.moan @a ~ ~ ~ 1 0.9
particle rika:cursed_flame ~ ~1 ~
particle minecraft:obsidian_glow_dust_particle ~ ~1 ~
particle minecraft:portal_directional ~ ~1 ~
kill @e[type=rika:rika,r=64,c=1]
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou para a sombra..."}]}
