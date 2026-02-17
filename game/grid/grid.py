"""
Ce module sert de point d'entrée unique pour créer une grille,
sans que le reste du code ait besoin de connaître les implémentations concrètes.

Il gère la sélection de la classe de grille appropriée
- GridType.SIMPLE    -> SimpleGrid
- GridType.OBSTACLES -> MazeGrid

Utilisation :
-------------
grid = Grid(GridType.SIMPLE)
walls = grid.walls
"""

from game.settings import GridType
from .simple_grid import SimpleGrid
from .maze_grid import MazeGrid


class Grid:
    """
    Classe d'abstraction pour les différentes implémentations de grille.
    ----------
    grid_type : GridType
        Type de grille souhaité :
        - SIMPLE
        - OBSTACLES

    Attributes
    ----------
    inner : SimpleGrid | MazeGrid
        Implémentation concrète de la grille

    walls : Walls
        Objet contenant les murs (accessible directement pour simplifier)
    """

    def __init__(self, grid_type: GridType = GridType.SIMPLE):
        self.grid_type = grid_type

        # ==================================================
        # Sélection de l'implémentation
        # ==================================================
        if grid_type == GridType.SIMPLE:
            self.inner = SimpleGrid()

        elif grid_type == GridType.OBSTACLES:
            self.inner = MazeGrid()

        else:
            # Fallback sécurité
            self.inner = SimpleGrid()

        # ==================================================
        # Exposition directe des murs
        # ==================================================
        # Permet de faire :
        #   env.walls au lieu de env.grid.inner.walls
        self.walls = self.inner.walls
