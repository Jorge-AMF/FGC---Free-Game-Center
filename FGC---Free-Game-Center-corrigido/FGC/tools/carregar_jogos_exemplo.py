# Carrega os jogos de jogos_exemplo/ manualmente (o FGC já faz isso ao iniciar). Rode: python tools/carregar_jogos_exemplo.py
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import criar_app
from exemplos import carregar_exemplos

print(carregar_exemplos(criar_app()), "jogo(s) novo(s).")
