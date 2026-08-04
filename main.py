#!/usr/bin/env python3
"""
================================================================================
  SONIC THE HEDGEHOG 2 - CLASSIC EDITION
  Clone fiel em Python/Pygame com física de momentum, Spin Dash, loops, 
  rings, inimigos, springs, monitors, HUD completo e sons sintetizados.
================================================================================
  Controles:
    ← / →     : Mover
    ↓         : Agachar / Carregar Spin Dash
    SPACE / Z : Pular / Confirmar Spin Dash
    ENTER     : Iniciar / Retry
    ESC       : Sair
    F3        : Modo Debug (info de física)
================================================================================
"""
import os
import sys

# Garante que o diretório src está no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Game

if __name__ == "__main__":
    print("=" * 70)
    print("  SONIC THE HEDGEHOG 2 - CLASSIC EDITION")
    print("  Python/Pygame Clone with Classic Physics Engine")
    print("=" * 70)
    print("  Controles:")
    print("    Setas    : Movimento")
    print("    ↓        : Agachar / Spin Dash")
    print("    SPACE/Z  : Pular")
    print("    ENTER    : Iniciar / Retry")
    print("    ESC      : Sair")
    print("    F3       : Debug Mode")
    print("=" * 70)
    
    game = Game()
    game.run()
