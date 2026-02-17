"""
Implémentation d'une grille avec obstacles aléatoires.

Rôle :
------
Ce module définit une grille plus complexe que la grille simple :
- bordures (murs extérieurs)
- obstacles internes générés aléatoirement

Utilisation :
-------------
grid = MazeGrid()
walls = grid.walls.positions

Caractéristiques :
-----------------
- Les bordures sont toujours présentes (via Walls)
- Les obstacles internes occupent ~20% de la grille
- Les obstacles sont placés uniquement à l'intérieur (pas sur les bordures)

Dans ton projet :
-----------------
- Le Food utilise A* pour garantir une nourriture atteignable
- Le RL apprend à gérer ces obstacles
"""

import random
from game.walls import Walls
from game.settings import GRID_SIZE


class MazeGrid:
    """
    Grille avec obstacles aléatoires.

    Attributes
    ----------
    walls : Walls
        Objet contenant :
        - bordures
        - obstacles internes
    """

    def __init__(self):
        # Création des murs (inclut déjà les bordures)
        self.walls = Walls(GRID_SIZE)

        # Ajout des obstacles internes
        self.walls.create_border()

        # Génération des obstacles internes
        self.generate_random_obstacles()

    def generate_random_obstacles(self):
        """
        Génère des obstacles aléatoires dans la grille.

        Stratégie :
        -----------
        - On ajoute environ 20% de la grille en obstacles
        - On évite les bordures (1 .. GRID_SIZE-2)

        Exemple :
        ----------
        Si GRID_SIZE = 25 :
        → 25 * 25 * 0.20 ≈ 125 obstacles

        """
        num_obstacles = int(GRID_SIZE * GRID_SIZE * 0.20)

        for _ in range(num_obstacles):
            x = random.randint(1, GRID_SIZE - 2)
            y = random.randint(1, GRID_SIZE - 2)

            self.walls.positions.add((x, y))
