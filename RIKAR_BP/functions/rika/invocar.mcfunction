# RIKAR 0neajx v2.1.1 — invoca a Rika (ela surge do chão em energia amaldiçoada roxa)
summon rika:rika ~ ~1 ~
playsound mob.wither.spawn @a ~ ~ ~ 1 0.7
playsound mob.ghast.scream @a ~ ~ ~ 1 0.7
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
particle rika:cursed_burst ~ ~1 ~
particle rika:cursed_flame ~ ~1 ~
particle minecraft:obsidian_glow_dust_particle ~ ~1 ~
particle minecraft:enchanting_table_particle ~ ~1.5 ~
titleraw @a title {"rawtext":[{"text":"§5§lRIKA DESPERTOU"}]}
tellraw @a {"rawtext":[{"text":"§5§lRIKA §r§fdespertou! Usa a Katana da Rika nela para domá-la e ela te proteger."}]}
tellraw @a {"rawtext":[{"text":"§7Controle dela: usa a Cabeça da Rika para abrir o painel."}]}
