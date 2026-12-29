"""Tabelas compartilhadas entre o gerador do RP e o do BP."""
CLAS = {'astral': 'Véu Astral', 'tear': 'Tear Carmesim', 'mascara': 'Domador de Máscaras', 'carrilhao': 'Guardião do Carrilhão', 'tinta': 'Escriba de Tinta',
        'forja': 'Ferreiro Solar', 'errante': 'Lâmina Errante', 'lanterna': 'Lanterneiro', 'livre': 'Sem Clã', 'demo': 'Demo'}
# id: (nome, dano, ângulo do ícone)
ARMAS = {'katana_florada': ('Katana Florada', 9), 'katana_eclipse': ('Katana do Eclipse', 10), 'katana_mare': ('Katana da Maré', 9), 'katana_brasa': ('Katana Brasa-Viva', 10),
         'katana_geada': ('Katana da Geada', 9), 'katana_trovoada': ('Katana Trovoada', 9), 'odachi_ossada': ('Ōdachi da Ossada', 13), 'foice_lua': ('Foice da Lua Nova', 12),
         'lanca_sino': ('Lança do Sino', 11), 'adaga_furaveu': ('Adaga Fura-Véu', 7)}
ROUPAS = {'lua': 'da Lua', 'sakura': 'da Sakura', 'andarilho': 'do Andarilho', 'rubro': 'Rubro'}
PECAS = {'peito': ('Haori', 'chest', 6), 'calca': ('Hakama', 'legs', 5), 'bota': ('Sandálias', 'feet', 3)}
# id: (nome, fome, saturação)
COMIDAS = {'mochi_sakura': ('Mochi de Sakura', 5, .6), 'onigiri_energia': ('Onigiri de Energia', 6, .7), 'lamen_vermelho': ('Lámen Vermelho', 10, .9),
           'cha_petala': ('Chá de Pétala', 3, .5), 'espetinho': ('Espetinho Amaldiçoado', 8, .8)}
MISC = {'pergaminho': 'Pergaminho dos Clãs', 'faixa': 'Faixa', 'frasco_sangue': 'Frasco de Sangue do Rei', 'brasa_ancestral': 'Brasa Ancestral', 'ovo_larva': 'Ovo de Larva',
        'coracao_vivo': 'Coração Vivo', 'cadeira_rodas': 'Cadeira de Rodas', 'nucleo': 'Núcleo de Maldição', 'petala_eterna': 'Pétala Eterna'}
MALDICOES = {'pinguelo': ('Pinguelo', 'C', '#5b4a7d', '#c9f27a'), 'larva': ('Larva', 'C', '#d8b58c', '#7a2235'), 'fiapo': ('Fiapo', 'B', '#2b2436', '#ff6b8a'), 'carpideira': ('Carpideira', 'A', '#e9e2ef', '#4c3a5e'),
             'garganta': ('Garganta', 'A', '#8e3348', '#ffe3c2'), 'carrilhao': ('Carrilhão Maldito', 'S', '#3f6b63', '#ffd27a'), 'afogado': ('Afogado Coroado', 'S', '#1f4d63', '#8ff0e0'), 'rainha': ('Rainha Oca', 'Z', '#1a1022', '#ff3f86')}
CENARIO = {'arvore': 'Sakura Eterna', 'santuario': 'Santuário Invertido', 'coracao': 'Coração Vivo', 'trono': 'Trono do Rei Nyu', 'cadeira': 'Cadeira de Rodas', 'membro': 'Membro', 'armila': 'Armila', 'tear': 'Tear', 'mascarao': 'Mascarão',
           'sinao': 'Sinão', 'livro': 'Livro', 'forja': 'Forja', 'bambu': 'Bambuzal', 'lanternas': 'Lanternas', 'lotus': 'Lótus', 'clone': 'Clone de Pétalas', 'ceu': 'Céu', 'fx_corte': 'Corte', 'fx_esfera': 'Esfera', 'fx_onda': 'Onda', 'fx_pilar': 'Pilar'}
ALIADOS = {'raposa': 'Raposa das Cem Caudas', 'colosso': 'Colosso do Carrilhão', 'lobo': 'Lobo de Luz'}
CEUS = ['espelho', 'sakura', 'invertido', 'carmesim', 'reino', 'astral', 'tear', 'mascara', 'carrilhao', 'tinta', 'forja', 'errante', 'lanterna']
NEVOA = {'espelho': 'eef4ff', 'sakura': 'ffd3e4', 'invertido': '2a1838', 'carmesim': '5a0b18', 'reino': 'f2b6d6', 'astral': '141a44', 'tear': '4a0d1c', 'mascara': '3a2416', 'carrilhao': '35504a', 'tinta': '1a2c38', 'forja': 'c2561c', 'errante': '20304a', 'lanterna': '2c1c3c'}
