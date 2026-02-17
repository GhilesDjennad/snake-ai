"""
Environnement principal du jeu Snake (logique gameplay).

Rôle :
------
Cette classe encapsule l'état d'une partie :
- Grille et murs (via game.grid.Grid)
- Snake (position, direction, déplacement)
- Food (réapparition, atteignable via A*)
- Score, fin de partie, état started
- Mode automatique A* (auto_mode)

Deux modes de contrôle :
-----------------------
1) MANUEL : on appelle env.step((dx, dy)) depuis main.py
2) AUTO (A*) : env.step() calcule tout seul le prochain mouvement grâce à A*

Fonctions clés :
---------------
- reset()            : démarre une nouvelle partie (snake + food + murs)
- step(action=None)  : fait avancer la partie d'un tick
- compute_path()     : calcule un chemin A* de la tête vers la nourriture
- get_blocked_positions() : renvoie les cases interdites pour A*
"""

from __future__ import annotations

import random
from typing import Optional, Set, Tuple, List

from ai.astar import astar
from game.food import Food
from game.grid.grid import Grid
from game.settings import GRID_SIZE, GridType
from game.snake import Snake

Position = Tuple[int, int]
Direction = Tuple[int, int]

class Environment:
    """
    Environnement de jeu Snake.

    Parameters
    ----------
    grid_type : GridType
        Type de grille :
        - GridType.SIMPLE
        - GridType.OBSTACLES

    Attributes
    ----------
    grid : Grid
        Objet grille (contient notamment walls)
    walls : Walls
        Murs/obstacles de la grille
    snake : Snake
        Le serpent
    food : Food
        La nourriture
    score : int
        Score courant
    done : bool
        True si partie terminée
    started : bool
        True si la partie a commencé (évite de bouger tant que rien n'est lancé)
    auto_mode : bool
        True si le mode A* est actif
    path : list[(int, int)] | None
        Chemin A* courant (optionnel)
    last_action : (int, int)
        Dernière direction appliquée (utile quand on repasse de A*/RL à MANUAL)
    """

    def __init__(self, grid_type: GridType = GridType.OBSTACLES):
        self.grid_type = grid_type

        # Mode automatique A* (off par défaut)
        self.auto_mode = False

        # Initialiser l'état de jeu
        self.reset()

    def toggle_mode(self):
        """Active/désactive le mode automatique A*."""
        self.auto_mode = not self.auto_mode

    # ==================================================
    # Reset / initialisation
    # ==================================================

    def reset(self):
        """
        Réinitialise entièrement la partie.

        Étapes :
        --------
        1) Construire la grille (murs selon le type)
        2) Placer un snake initial valide (taille 3, direction droite)
        3) Générer une nourriture atteignable
        4) Réinitialiser score / done / started
        5) Pré-calculer un chemin A* (utile si on active auto_mode)
        """
        # Grille + murs
        self.grid = Grid(self.grid_type)
        self.walls = self.grid.walls

        # Choisir un emplacement initial valide pour un snake de longueur 3
        # direction initiale vers la droite (dx=1, dy=0)
        while True:
            sx = random.randint(0, GRID_SIZE - 1)
            sy = random.randint(0, GRID_SIZE - 1)

            if self.can_place_snake(sx, sy, dx=1, dy=0, length=3):
                break

        # Créer le snake
        self.snake = Snake(sx, sy)

        # Dernière action (par défaut : droite)
        self.last_action = (1, 0)
        self.snake.set_direction(1, 0)

        # Créer la nourriture + respawn sûr (évite murs/snake + atteignable)
        self.food = Food(GRID_SIZE)
        self.food.respawn(self.snake.body, self.walls.positions)

        # Stats et flags
        self.score = 0
        self.done = False
        self.started = False

        # Pré-calcul du chemin A* (utile si auto_mode)
        self.path = self.compute_path()

    def can_place_snake(self, x: int, y: int, dx: int = 1, dy: int = 0, length: int = 3) -> bool:
        """
        Vérifie si on peut placer un snake de longueur `length` en (x,y)
        en suivant une direction initiale (dx,dy).

        La logique du corps initial :
        -----------------------------
        Si la direction est (1,0) (droite), alors le corps occupe :
            (x, y), (x-1, y), (x-2, y)

        Conditions :
        ------------
        - Toutes les cases doivent être dans la grille
        - Aucune ne doit être un mur

        Parameters
        ----------
        x, y : int
            Position de la tête
        dx, dy : int
            Direction initiale
        length : int
            Taille initiale du snake

        Returns
        -------
        bool
            True si placement possible, False sinon
        """
        for i in range(length):
            px = x - i * dx
            py = y - i * dy

            # Hors grille
            if px < 0 or px >= GRID_SIZE or py < 0 or py >= GRID_SIZE:
                return False

            # Dans un mur
            if (px, py) in self.walls.positions:
                return False

        return True

    # ==================================================
    # A* : calcul du chemin
    # ==================================================

    def compute_path(self) -> Optional[List[Position]]:
        """
        Calcule un chemin A* de la tête du snake vers la nourriture.

        Returns
        -------
        list[(int,int)] | None
            Chemin start -> goal si trouvé, sinon None
        """
        start = self.get_start()
        goal = self.get_target()
        blocked = self.get_blocked_positions()

        return astar(start, goal, GRID_SIZE, blocked)

    def get_blocked_positions(self) -> Set[Position]:
        """
        Construit l'ensemble des positions interdites pour le pathfinding A*.

        Inclus :
        - les murs
        - le corps du snake (sauf la queue, car elle bouge)

        Ajout spécial :
        - la case "derrière la tête" (back_pos) est bloquée
          pour limiter un demi-tour immédiat et améliorer la stabilité du chemin.

        Returns
        -------
        set[(int,int)]
            Positions interdites
        """
        blocked: Set[Position] = set(self.walls.positions)

        # Bloquer le corps (sauf la queue)
        for pos in self.snake.body[:-1]:
            blocked.add(pos)

        # Bloquer la case derrière la tête (anti demi-tour)
        head_x, head_y = self.snake.body[0]
        back_pos = (head_x - self.snake.dx, head_y - self.snake.dy)
        blocked.add(back_pos)

        return blocked

    def get_start(self) -> Position:
        """Retourne la position de départ pour A* (tête du snake)."""
        return self.snake.position()

    def get_target(self) -> Position:
        """Retourne la cible pour A* (position de la nourriture)."""
        return self.food.position()

    # ==================================================
    # Step (tick)
    # ==================================================

    def step(self, action: Optional[Direction] = None):
        """
        Avance la partie d'un tick.

        Deux comportements :
        --------------------
        1) auto_mode = True
           - calcule un chemin A*
           - déduit l'action vers la prochaine case
           - applique l'action

        2) auto_mode = False
           - applique directement l'action fournie (dx,dy)

        Parameters
        ----------
        action : (int, int) | None
            Direction absolue (dx, dy) en mode manuel.
            Si None et auto_mode=False : ne fait rien.
        """
        # Tant que le jeu n'a pas réellement commencé (ex: pas de touche), on ne bouge pas
        if not self.started:
            return

        # -------------------------
        # MODE AUTO (A*)
        # -------------------------
        if self.auto_mode:
            self.path = self.compute_path()

            # Pas de chemin -> bloqué -> game over
            if not self.path or len(self.path) < 2:
                self.done = True
                return

            # 1er point = tête, 2ème = prochaine case
            next_cell = self.path[1]
            start = self.get_start()

            # Convertir en direction (dx,dy)
            action = (next_cell[0] - start[0], next_cell[1] - start[1])

            # On avance dans le chemin (optionnel, car on recalcule souvent)
            self.path.pop(0)

        # -------------------------
        # MODE MANUEL (ou action injectée par RL)
        # -------------------------
        if action is None:
            return

        dx, dy = action
        self.last_action = (dx, dy)
        self.snake.set_direction(dx, dy)

        # Anticiper si on va manger (avant de move)
        head_x, head_y = self.snake.body[0]
        next_head = (head_x + dx, head_y + dy)
        will_eat = (next_head == self.food.position())

        # Déplacer le snake (grow si nourriture)
        self.snake.move(grow=will_eat)

        head = self.snake.position()

        # Collision mur
        if self.walls.is_wall(head):
            self.done = True
            return

        # Collision corps
        if head in self.snake.body[1:]:
            self.done = True
            return

        # Nourriture réellement mangée
        if head == self.food.position():
            self.score += 1
            self.food.respawn(self.snake.body, self.walls.positions)

            # Recalcul chemin si A* actif
            if self.auto_mode:
                self.path = self.compute_path()
