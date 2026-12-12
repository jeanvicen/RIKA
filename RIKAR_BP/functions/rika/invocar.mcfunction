# RIKAR 0neajx — invoca a Rika (ela surge do chão)
summon rika:rika ~ ~1 ~
playsound mob.ghast.scream @a ~ ~ ~ 1 0.7
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
particle minecraft:explosion_particle ~ ~1 ~
particle minecraft:portal_directional ~ ~1 ~
tellraw @a {"rawtext":[{"text":"§5§lRIKA §r§fdespertou! Usa a Katana da Rika nela para domá-la e ela te proteger."}]}
tellraw @a {"rawtext":[{"text":"§7Controle dela: /function rika/painel"}]}
