"""
Implémentation du Snake (serpent) dans le jeu.

Rôle :
------
Ce module gère :
- la position du serpent (liste de segments)
- la direction actuelle (dx, dy)
- le déplacement (avec ou sans croissance)
- les règles de direction (interdiction de demi-tour)

Représentation :
----------------
Le serpent est représenté par une liste de positions :
    body = [(head), (segment1), (segment2), ...]
- La tête est toujours à l'indice 0.
- Chaque élément est un tuple (x, y).

Direction :
-----------
- (1, 0)  → droite
- (-1, 0) → gauche
- (0, 1)  → bas
- (0, -1) → haut

Utilisation typique :
--------------------
snake = Snake(5, 5)

snake.set_direction(0, 1)
snake.move()

pos = snake.position()
"""

from typing import List, Tuple

Position = Tuple[int, int]

class Snake:
    """
    Parameters
    ----------
    x : int
        Position initiale en x (tête)
    y : int
        Position initiale en y (tête)

    Attributes
    ----------
    body : list[(int, int)]
        Liste des segments du serpent (tête en premier)

    dx, dy : int
        Direction actuelle du serpent
    """

    def __init__(self, x: int, y: int):
        """
        Initialise le serpent avec une taille initiale de 3.

        Exemple initial :
            tête = (x, y)
            corps = (x-1, y), (x-2, y)
        """
        self.body: List[Position] = [
            (x, y),
            (x - 1, y),
            (x - 2, y)
        ]

        # Direction initiale : droite
        self.dx = 1
        self.dy = 0

    def set_direction(self, dx: int, dy: int):
        """
        Définit une nouvelle direction pour le serpent.

        Règle importante :
        -----------------
        Le serpent ne peut pas faire demi-tour directement.

        Parameters
        ----------
        dx : int
        dy : int
            Nouvelle direction
        """
        # Empêche le demi-tour (collision immédiate)
        if (dx, dy) == (-self.dx, -self.dy):
            return

        self.dx = dx
        self.dy = dy

    def move(self, grow: bool = False):
        """
        Déplace le serpent d'une case dans la direction actuelle.

        Fonctionnement :
        ----------------
        1) On calcule la nouvelle tête
        2) On l'ajoute au début de la liste
        3) Si pas de croissance → on supprime la queue

        Parameters
        ----------
        grow : bool
            - True  → le serpent grandit (mange nourriture)
            - False → taille constante
        """
        head_x, head_y = self.body[0]

        # Nouvelle position de la tête
        new_head = (head_x + self.dx, head_y + self.dy)

        # Ajouter la tête
        self.body.insert(0, new_head)

        # Supprimer la queue si pas de croissance
        if not grow:
            self.body.pop()

    def position(self) -> Position:
        """
        Retourne la position de la tête du serpent.

        Returns
        -------
        (int, int)
            Coordonnées de la tête
        """
        return self.body[0]

    def get_direction(self) -> Tuple[int, int]:
        """
        Retourne la direction actuelle du serpent.

        Returns
        -------
        (int, int)
            (dx, dy)
        """
        return (self.dx, self.dy)
