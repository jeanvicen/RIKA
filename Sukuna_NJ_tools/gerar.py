"""Gera o Sukuna NJ inteiro: python3 gerar.py (precisa de numpy, Pillow e ffmpeg). Os scripts do jogo ficam em Sukuna_NJ_BP/scripts."""
import sys, icones, modelos, particulas, pacote, sons
ic = icones.icones(); icones.telas(ic); modelos.energia(ic); modelos.lamina(); modelos.flecha(); modelos.trono(); modelos.ceu(); modelos.marca()
particulas.texturas(); particulas.particulas(); pacote.animacoes(); import forma, uniforme
pacote.itens(); pacote.roupas(); pacote.entidades(); pacote.tela(); pacote.resto()
if '--sem-som' not in sys.argv: sons.gera()
