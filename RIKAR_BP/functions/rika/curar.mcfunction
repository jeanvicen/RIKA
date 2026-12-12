# RIKAR 0neajx v2.0.0 — Rika cura o dono: +20 corações de absorção por 10 minutos
effect @s absorption 600 4 true
effect @s regeneration 30 2 true
playsound random.totem @s ~ ~ ~ 1 1
playsound mob.ghast.moan @s ~ ~ ~ 1 1
particle minecraft:heart_particle ~ ~1.5 ~
particle minecraft:totem_particle ~ ~1 ~
particle rika:cursed_flame ~ ~1 ~
tellraw @s {"rawtext":[{"text":"§c§lRIKA §r§fte abraçou e te deu §c20 corações extras §fpor 10 minutos!"}]}
