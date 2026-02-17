"""
Gestion de la nourriture dans le jeu Snake.

Rôle :
------
Ce module gère :
- la position de la nourriture
- son repositionnement (respawn)
- la garantie qu'elle est atteignable par le snake

Point important :
-----------------
Contrairement à une implémentation simple, ici on vérifie que la nourriture
est atteignable via l'algorithme A*.

Cela évite des situations bloquées où la nourriture est inaccessible
   (important pour RL et A*).

Dépendances :
-------------
- random : génération de positions aléatoires
- ai.astar : vérification d'accessibilité

Utilisation :
-------------
food = Food(grid_size)
food.respawn(snake_body, walls)
pos = food.position()
"""

import random
from typing import List, Tuple, Set

from ai.astar import astar

Position = Tuple[int, int]

class Food:
    """
    Représente la nourriture dans le jeu.

    Parameters
    ----------
    grid_size : int
        Taille de la grille (N x N)

    Attributes
    ----------
    x, y : int
        Position actuelle de la nourriture
    """

    def __init__(self, grid_size: int):
        self.grid_size = grid_size
        self.x = 0
        self.y = 0

    def respawn(self, snake_body: List[Position], wall_positions: Set[Position]):
        """
        Place la nourriture à une nouvelle position valide.

        Contraintes :
        -------------
        - Ne doit pas être sur :
            - le serpent
            - un mur
        - Doit être atteignable (via A*)

        Stratégie :
        -----------
        1) Essayer jusqu'à `max_attempts` positions aléatoires
        2) Vérifier si elles sont libres et atteignables
        3) Sinon, choisir une case libre au hasard

        Parameters
        ----------
        snake_body : list[(int, int)]
            Liste des positions du serpent

        wall_positions : set[(int, int)]
            Positions des murs
        """
        blocked = set(wall_positions) | set(snake_body)
        max_attempts = 100

        # ==================================================
        # 1) Tentatives aléatoires avec vérification A*
        # ==================================================
        for _ in range(max_attempts):
            x = random.randint(1, self.grid_size - 2)
            y = random.randint(1, self.grid_size - 2)

            # Case occupée
            if (x, y) in blocked:
                continue

            # Vérifier si atteignable via A*
            path = astar(snake_body[0], (x, y), self.grid_size, blocked)

            if path:
                self.x, self.y = x, y
                return

        # ==================================================
        # 2) Fallback : choisir une case libre
        # ==================================================
        available = [
            (x, y)
            for x in range(1, self.grid_size - 1)
            for y in range(1, self.grid_size - 1)
            if (x, y) not in blocked
        ]

        if available:
            self.x, self.y = random.choice(available)
        else:
            # Cas extrême : plus aucune case libre
            # (le snake remplit presque toute la grille)
            self.x, self.y = snake_body[-1]

    def position(self) -> Position:
        """
        Retourne la position actuelle de la nourriture.

        Returns
        -------
        (int, int)
            Coordonnées (x, y)
        """
        return (self.x, self.y)
