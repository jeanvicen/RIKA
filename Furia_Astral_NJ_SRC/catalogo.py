"""Fonte unica do Furia Astral NJ: racas, formas, golpes e cores.
Universo original. Tudo daqui vira itens, texturas, icones e scripts/dados.js."""

# id, nome, frase, cabelo(raiz, meio, ponta), aura(clara, escura), estilo, aura_tipo, passiva,
# golpes = [(id, nome, arquetipo, parametros)]
# Ordem = do mais fraco ao mais forte.
def F(id, nome, frase, cab, aura, estilo, tipo, passiva, golpes, grito=1.0):
    return dict(id=id, nome=nome, frase=frase, cab=cab, aura=aura, estilo=estilo,
                tipo=tipo, passiva=passiva, golpes=golpes, grito=grito)

BASE = F('base', 'Forma Natural', 'O fogo dorme, mas não apaga.', ('#08080c', '#15151d', '#2e2e3c'), ('#ffb37a', '#c43a1e'),
         'natural', 0, 'nenhuma', [
    ('punho', 'Punho Kharun', 'combo', dict(n=4, d=5)),
    ('sopro', 'Sopro de Brasa', 'raio', dict(d=9, c=18, l=0.6)),
    ('salto', 'Salto-Cratera', 'cratera', dict(d=8, r=5))])

FORMAS = [
F('centelha', 'Centelha', 'A primeira faísca.', ('#3a1408', '#a8481c', '#ffb070'), ('#ffc08a', '#d2571f'), 'centelha', 0, 'nenhuma', [
    ('fagulhas', 'Fagulhas', 'rajada', dict(n=8, d=5)), ('estopim', 'Estopim', 'raio', dict(d=13, c=22, l=.7)), ('impulso', 'Impulso', 'investida', dict(d=10, c=12))]),
F('ferrugem', 'Ferrugem', 'Metal velho, vontade nova.', ('#2a130c', '#7c3b22', '#c98a5a'), ('#e0a070', '#6b3420'), 'engrenagem', 1, 'casco', [
    ('serra', 'Serra Rubra', 'corte', dict(n=3, d=9)), ('sucata', 'Chuva de Sucata', 'chuva', dict(n=10, d=8, r=8, s=5)), ('bigorna', 'Bigorna', 'mao', dict(d=18, r=4))]),
F('vendaval', 'Vendaval', 'Quem segura o vento?', ('#4c6a60', '#a9d8c2', '#f4fff2'), ('#e8fff4', '#7fc4a8'), 'vento', 2, 'rapidez', [
    ('navalhas', 'Navalhas de Ar', 'corte', dict(n=5, d=8)), ('ciclone', 'Ciclone', 'vortice', dict(d=4, r=8, t=60)), ('rastro', 'Rastro', 'investida', dict(d=14, c=20))]),
F('musgo', 'Musgo Ancestral', 'A floresta respira por mim.', ('#1c2a12', '#4e6b2a', '#a9c26a'), ('#c9e08a', '#4b6e2c'), 'trancas', 1, 'regenera', [
    ('raizes', 'Raízes', 'espinhos', dict(n=9, d=11)), ('seiva', 'Seiva', 'dreno', dict(d=9, r=10)), ('clareira', 'Clareira', 'domo', dict(r=6, t=120))]),
F('ambar', 'Âmbar Vivo', 'O tempo parou na minha pele.', ('#5a2a06', '#c9741a', '#ffd98a'), ('#ffd9a0', '#b8651a'), 'enxame', 3, 'casco', [
    ('enxame', 'Enxame', 'orbita', dict(n=8, d=7, t=120)), ('resina', 'Prisão de Resina', 'prisao', dict(d=8, r=7, t=80)), ('ferrao', 'Ferrão', 'lanca', dict(d=22))]),
F('mare', 'Maré Lunar', 'A lua puxa, eu empurro.', ('#06262e', '#138091', '#8ff0e6'), ('#9ff5ec', '#0f6f82'), 'onda', 2, 'aquatica', [
    ('vagalhao', 'Vagalhão', 'onda', dict(d=15, c=18)), ('jato', 'Jato Abissal', 'raio', dict(d=18, c=30, l=.9)), ('ressaca', 'Ressaca', 'nova', dict(d=14, r=9))]),
F('glacial', 'Coroa Glacial', 'Fica quieto. Congela melhor.', ('#4a6f92', '#a8d6ef', '#ffffff'), ('#e6faff', '#6aa8d0'), 'cristal', 3, 'gelo', [
    ('estalactites', 'Estalactites', 'chuva', dict(n=14, d=11, r=8, s=4)), ('sepulcro', 'Sepulcro Branco', 'prisao', dict(d=14, r=9, t=100)), ('agulha', 'Agulha Zero', 'lanca', dict(d=28))]),
F('tempestade', 'Tempestade', 'Conte até o trovão.', ('#170c33', '#4a34a8', '#c3b4ff'), ('#d2c8ff', '#4b36c0'), 'raio', 0, 'eletrica', [
    ('trovoada', 'Trovoada', 'tempestade', dict(n=7, d=16, r=11)), ('arco', 'Arco Voltaico', 'corrente', dict(n=7, d=15)), ('descarga', 'Descarga', 'nova', dict(d=18, r=8))], 1.12),
F('fantasma', 'Fantasma', 'Você acertou o eco.', ('#4b5c52', '#a6c8b4', '#eafff0'), ('#d8ffe6', '#5f8f78'), 'espectro', 2, 'esquiva35', [
    ('ecos', 'Ecos', 'clones', dict(n=3, t=300)), ('atravessar', 'Atravessar', 'combo', dict(n=6, d=9)), ('lamento', 'Lamento', 'pulso', dict(d=10, r=12, n=3))], 1.25),
F('basalto', 'Casca de Titã', 'Bate. Eu espero.', ('#17181b', '#44474d', '#ff7a3c'), ('#ff9a5c', '#3b3d42'), 'placas', 3, 'tita', [
    ('palma', 'Palma da Montanha', 'mao', dict(d=30, r=7)), ('muralha', 'Muralha', 'espinhos', dict(n=14, d=16)), ('abalo', 'Abalo', 'cratera', dict(d=24, r=9))], .72),
F('abissal', 'Abissal', 'Lá embaixo ninguém grita.', ('#03101c', '#0c3a56', '#3cf0c0'), ('#58ffd0', '#0a3048'), 'tentaculos', 1, 'aquatica', [
    ('isca', 'Isca Luminosa', 'vortice', dict(d=6, r=11, t=70)), ('tentaculos', 'Tentáculos', 'espinhos', dict(n=16, d=17)), ('pressao', 'Pressão', 'pulso', dict(d=13, r=11, n=4))], .8),
F('cometa', 'Sangue de Cometa', 'Passei. Você nem viu.', ('#2e0612', '#b0183a', '#ff9db0'), ('#ff8aa0', '#8e102e'), 'cauda', 2, 'rapidez', [
    ('queda', 'Queda do Cometa', 'meteoro', dict(n=1, d=38, r=5, s=2.2)), ('perielio', 'Periélio', 'investida', dict(d=26, c=30)), ('poeira', 'Poeira Rubra', 'rajada', dict(n=18, d=10))]),
F('fera', 'Fera Ancestral', 'Antes do nome, veio o uivo.', ('#2a0d18', '#6e2740', '#d8a07c'), ('#e88a78', '#5a1c30'), 'juba', 0, 'furia', [
    ('garras', 'Garras', 'corte', dict(n=6, d=15)), ('uivo', 'Uivo', 'pulso', dict(d=16, r=13, n=3)), ('cacada', 'Caçada', 'combo', dict(n=9, d=12))], .85),
F('obsidiana', 'Obsidiana', 'Cada caco é uma promessa.', ('#07060d', '#251a3c', '#8d5fd0'), ('#a878f0', '#1c1230'), 'cacos', 3, 'espelho', [
    ('estilhacar', 'Estilhaçar', 'rajada', dict(n=22, d=12)), ('laminas', 'Mil Lâminas', 'chuva', dict(n=20, d=15, r=9, s=10)), ('reflexo', 'Espelho Negro', 'domo', dict(r=6, t=160))]),
F('miragem', 'Miragem', 'Qual de mim te preocupa?', ('#1d3a5c', '#c05ab0', '#ffe28a'), ('#ffc0f0', '#5a7ad8'), 'leque', 2, 'esquiva50', [
    ('legiao', 'Legião', 'clones', dict(n=5, t=400)), ('prisma', 'Prisma', 'raio', dict(d=30, c=40, l=1.1)), ('caleidoscopio', 'Caleidoscópio', 'orbita', dict(n=12, d=14, t=140))]),
F('eclipse', 'Eclipse', 'Olhe direto. Eu deixo.', ('#020204', '#0c0a12', '#f4e8d0'), ('#fff0d2', '#120e1a'), 'coroa', 1, 'sombra', [
    ('penumbra', 'Penumbra', 'dreno', dict(d=20, r=14)), ('anel', 'Anel Solar', 'nova', dict(d=30, r=13)), ('totalidade', 'Totalidade', 'raio', dict(d=36, c=45, l=1.4))]),
F('gemeos', 'Destino Gêmeo', 'Dois passados, um soco.', ('#0b2438', '#1f86a8', '#ff8a4c'), ('#78dcff', '#ff7a3a'), 'duplo', 0, 'furia', [
    ('uniao', 'União', 'combo', dict(n=12, d=15)), ('helice', 'Dupla Hélice', 'raio', dict(d=40, c=45, l=1.2)), ('polos', 'Polos', 'corrente', dict(n=12, d=26))]),
F('pulsar', 'Coração de Pulsar', 'Tum. Tum. Fim.', ('#26062a', '#d02a98', '#6af0ff'), ('#ff70d0', '#30b8e0'), 'pulsar', 1, 'pulso', [
    ('batida', 'Batida', 'pulso', dict(d=22, r=15, n=5)), ('farol', 'Farol', 'raio', dict(d=44, c=60, l=1.0)), ('ritmo', 'Ritmo Mortal', 'rajada', dict(n=30, d=17))]),
F('veu', 'Véu Estelar', 'Nada me alcanca.', ('#050a24', '#13235e', '#a8c4ff'), ('#b8ccff', '#142668'), 'veu', 2, 'esquiva100', [
    ('constelacao', 'Constelação', 'corrente', dict(n=16, d=30)), ('contragolpe', 'Contragolpe', 'combo', dict(n=14, d=19)), ('noite', 'Noite Eterna', 'chuva', dict(n=26, d=24, r=13, s=10))], 1.0),
F('supernova', 'Supernova', 'Morrer brilhando e só o começo.', ('#a02a08', '#ff8a3a', '#ffffff'), ('#fff2dc', '#ff6a1c'), 'explosao', 0, 'chama', [
    ('colapso', 'Colapso', 'nova', dict(d=52, r=17, crat=9)), ('ejecao', 'Ejeção', 'raio', dict(d=55, c=60, l=1.8)), ('chuvaestelar', 'Chuva Estelar', 'meteoro', dict(n=9, d=34, r=4, s=1.4))], 1.1),
F('buraconegro', 'Horizonte', 'Daqui nem a luz volta.', ('#000000', '#08060a', '#ff9a40'), ('#ffb060', '#050308'), 'acrecao', 1, 'gravidade', [
    ('singular', 'Buraco Negro', 'vortice', dict(d=16, r=18, t=110, fim=48)), ('mare2', 'Força de Maré', 'mao', dict(d=60, r=10)), ('jatopolar', 'Jato Polar', 'raio', dict(d=64, c=70, l=1.6))], .65),
F('aurora', 'Aurora Soberana', 'O céu ajoelhou.', ('#0a3a34', '#2ad09a', '#c88aff'), ('#7affc8', '#8a4ae0'), 'fitas', 2, 'regenera', [
    ('cortina', 'Cortina Boreal', 'onda', dict(d=58, c=32)), ('coroa2', 'Coroa Boreal', 'orbita', dict(n=16, d=32, t=180)), ('amanhecer', 'Amanhecer', 'nova', dict(d=66, r=20))]),
F('quasar', 'Quasar', 'Um bilhão de sóis me devem luz.', ('#34106a', '#f04a7a', '#e8ffff'), ('#ffffff', '#c83aa8'), 'quasar', 0, 'chama', [
    ('feixequasar', 'Feixe Quasar', 'raio', dict(d=90, c=90, l=2.6)), ('bombardeio', 'Bombardeio', 'meteoro', dict(n=14, d=48, r=6, s=1.8)), ('relampago', 'Passo Quasar', 'combo', dict(n=18, d=28))], 1.15),
F('singularidade', 'Singularidade Primordial', 'Antes de tudo, eu.', ('#101018', '#e8e0f4', '#ff90c8'), ('#fff6ff', '#7ac8ff'), 'primordial', 3, 'absoluta', [
    ('genese', 'Gênese', 'nova', dict(d=130, r=26, crat=14)), ('ultimaluz', 'Última Luz', 'raio', dict(d=140, c=120, l=3.4)), ('queda2', 'Queda do Firmamento', 'meteoro', dict(n=20, d=80, r=7, s=2.4))], .9),
]

UNIVERSAIS = [
    ('disparo', 'Disparo Astral', 'rajada', dict(n=3, d=6)),
    ('escudo', 'Casulo', 'domo', dict(r=4, t=100)),
    ('passo', 'Passo Astral', 'passo', dict(c=28)),
    ('concentrar', 'Concentrar', 'concentrar', dict()),
    ('sentir', 'Sentir Presença', 'sentir', dict(r=64)),
]

VAZIO = F('vazio', 'Soberano do Vazio', 'Se eu piscar, você acaba.', ('#04100f', '#0d2a2c', '#dffcf4'), ('#d8fff4', '#0a4a48'), 'monolito', 3, 'soberana', [])
PODERES_VAZIO = [
    ('v_apagar', 'Apagar Ser', 'v_apagar', {}), ('v_esfera', 'Apagar Lugar', 'v_esfera', dict(r=7)),
    ('v_linha', 'Apagar Horizonte', 'v_linha', dict(c=64)), ('v_todos', 'Apagar Hostis', 'v_todos', dict(r=48)),
    ('v_desfazer', 'Devolver', 'restaurar', {}), ('v_silencio', 'Silêncio', 'parar', dict(t=160, r=32)),
    ('v_banir', 'Banir', 'v_banir', {}), ('v_esmagar', 'Peso do Nada', 'mao', dict(d=60, r=8)),
    ('v_leveza', 'Sem Chão', 'v_leveza', dict(r=20)), ('v_buraco', 'Boca do Vazio', 'vortice', dict(d=18, r=16, t=100, fim=70)),
    ('v_decreto', 'Decreto do Céu', 'v_decreto', {}), ('v_selo', 'Selo de Existência', 'v_selo', {}),
    ('v_sentinelas', 'Sentinelas', 'clones', dict(n=2, t=1200, tipo='sentinela')), ('v_passo', 'Passo Nulo', 'passo', dict(c=60)),
    ('v_estalo', 'Metade', 'v_metade', dict(r=64)), ('v_fim', 'Fim de Tudo', 'v_fim', dict(r=22)),
]
CELESTES = [
F('celeste1', 'Zelador', 'Guardo o que você esquece.', ('#4a1f18', '#a8543c', '#f0b89a'), ('#ffe6d2', '#c87a5a'), 'zelador1', 2, 'esquiva35', []),
F('celeste2', 'Arqui-Zelador', 'Quatro asas, zero pressa.', ('#4a1f18', '#b8604a', '#ffd0b8'), ('#fff0e2', '#d88a70'), 'zelador2', 2, 'esquiva50', []),
F('celeste3', 'Grão-Zelador', 'Até o Vazio me pede licença.', ('#5a2a24', '#d08872', '#fff2ea'), ('#ffffff', '#f0a890'), 'zelador3', 2, 'esquiva100', []),
]
# (id, nome, arquetipo, parametros, patente minima)
PODERES_CELESTE = [
    ('c_rebobinar', 'Rebobinar', 'c_rebobinar', {}, 1), ('c_curar', 'Sopro de Vida', 'c_curar', dict(r=16), 1),
    ('c_lanca', 'Lança de Luz', 'lanca', dict(d=34), 1), ('c_penas', 'Chuva de Penas', 'chuva', dict(n=22, d=16, r=10, s=12), 1),
    ('c_passo', 'Dobra de Luz', 'passo', dict(c=90), 1), ('c_santuario', 'Santuário', 'domo', dict(r=9, t=240, cura=1), 1),
    ('c_sono', 'Toque do Sono', 'prisao', dict(d=2, r=10, t=200), 1), ('c_purificar', 'Purificar', 'c_purificar', dict(r=16), 1),
    ('c_terreno', 'Refazer Mundo', 'restaurar', {}, 2), ('c_viagem', 'Viagem Astral', 'c_viagem', {}, 2),
    ('c_visao', 'Astrolábio', 'sentir', dict(r=96), 2), ('c_treino', 'Treino Celeste', 'c_treino', dict(r=12), 2),
    ('c_esferas', 'Órbita Santa', 'orbita', dict(n=14, d=22, t=200), 2), ('c_segunda', 'Segunda Chance', 'c_segunda', {}, 2),
    ('c_colheita', 'Bênção da Terra', 'c_colheita', dict(r=8), 2), ('c_conter', 'Conter', 'prisao', dict(d=30, r=14, t=200), 2),
    ('c_parar', 'Hora Parada', 'parar', dict(t=240, r=40), 3), ('c_feixe', 'Aurora Final', 'raio', dict(d=95, c=90, l=2.4), 3),
    ('c_juizo', 'Juízo', 'tempestade', dict(n=16, d=55, r=20), 3), ('c_escolta', 'Escolta', 'clones', dict(n=3, t=1200, tipo='escolta'), 3),
    ('c_anular', 'Anular Golpe', 'v_selo', {}, 3), ('c_supremo', 'Decreto Celeste', 'nova', dict(d=110, r=24), 3),
]
CORES_TRAJE = [('carmim', 'Carmim', '#a3121c'), ('noite', 'Azul-Noite', '#1c3478'), ('mata', 'Verde-Mata', '#1f6b3a'), ('ametista', 'Ametista', '#5f2a96'),
               ('ocre', 'Ocre', '#b5741c'), ('carvao', 'Carvão', '#26272d'), ('marfim', 'Marfim', '#d8d0c0'), ('turquesa', 'Turquesa', '#148a8c')]
TONS = [('claro', '#efc3a0'), ('medio', '#b87a50'), ('escuro', '#6b4028')]
RACAS = ['kharun', 'vazio', 'celeste']
TODAS = [BASE] + FORMAS + [VAZIO] + CELESTES      # indice = cor de efeito (nja:cor)
