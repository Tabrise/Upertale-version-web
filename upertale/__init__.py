"""
Package Upertale — cœur du jeu (config, player, enemies, director, etc.)
Ne mets pas d'import lourds ici pour éviter les boucles d'import.
"""

from pathlib import Path as _Path

# Racine du projet (utile pour résoudre des chemins d'assets si un jour tu en as)
PROJECT_ROOT = _Path(__file__).resolve().parent.parent

def path(*parts) -> _Path:
    """Chemin absolu depuis la racine du projet."""
    return PROJECT_ROOT.joinpath(*parts)

__version__ = "0.1.0"
__all__ = ["PROJECT_ROOT", "path", "__version__"]

# Optionnel: exposer Game pour un import raccourci
# (décommente si tu veux faire: `from upertale import Game`)
# from .game import Game
# __all__.append("Game")
