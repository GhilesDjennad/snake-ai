"""
Gestion des murs (obstacles) dans la grille du jeu Snake.

Rôle :
------
Ce module définit les murs fixes du jeu, en particulier :
- les bordures de la grille (limites du terrain)
- éventuellement d'autres obstacles

Dans l'état actuel :
-------------------
- Les murs correspondent uniquement aux bordures (cadre du jeu).
- Les positions des murs sont stockées dans un `set` pour un accès rapide O(1).

Utilisation typique :
--------------------
walls = Walls(grid_size=20)

if walls.is_wall((x, y)):
    print("Collision avec un mur")
"""

from typing import Set, Tuple

Position = Tuple[int, int]

class Walls:
    """
    Parameters
    ----------
    grid_size : int
        Taille de la grille (N x N)

    Attributes
    ----------
    positions : set[(int, int)]
        Ensemble des positions occupées par les murs.
        Permet un test rapide : pos in walls.positions
    """

    def __init__(self, grid_size: int):
        self.grid_size = grid_size
        self.positions: Set[Position] = set()

        # Création automatique des bordures
        self.create_border()

    def create_border(self):
        """
        Crée les murs correspondant aux bordures de la grille.

        Ajoute :
        - Ligne du haut (y = 0)
        - Ligne du bas (y = grid_size - 1)
        - Colonne de gauche (x = 0)
        - Colonne de droite (x = grid_size - 1)
        """
        # Bordures haut et bas
        for x in range(self.grid_size):
            self.positions.add((x, 0))
            self.positions.add((x, self.grid_size - 1))

        # Bordures gauche et droite
        for y in range(self.grid_size):
            self.positions.add((0, y))
            self.positions.add((self.grid_size - 1, y))

    def is_wall(self, pos: Position) -> bool:
        """
        Vérifie si une position correspond à un mur.

        Parameters
        ----------
        pos : (int, int)
            Position à tester

        Returns
        -------
        bool
            True si la position est un mur, False sinon
        """
        return pos in self.positions
