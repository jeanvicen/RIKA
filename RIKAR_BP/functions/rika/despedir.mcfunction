# RIKAR 0neajx — despede a Rika (ela afunda na sombra e some)
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.6
particle minecraft:portal_directional ~ ~1 ~
particle minecraft:obsidian_glow_dust ~ ~1 ~
kill @e[type=rika:rika,c=1]
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou para a sombra..."}]}
