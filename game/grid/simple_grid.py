"""
Implémentation d'une grille simple (sans obstacles internes).

Rôle :
------
Cette grille représente le cas le plus basique du jeu :
- uniquement les bordures (murs extérieurs)
- aucun obstacle interne

Utilisation :
-------------
grid = SimpleGrid()
walls = grid.walls.positions
"""

from game.walls import Walls
from game.settings import GRID_SIZE

class SimpleGrid:
    """
    Grille simple sans obstacles internes.

    Attributes
    ----------
    walls : Walls
        Contient uniquement les bordures de la grille
    """

    def __init__(self):
        # Création des murs (inclut déjà les bordures)
        self.walls = Walls(GRID_SIZE)
