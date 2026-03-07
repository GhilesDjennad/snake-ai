"""
Environnement Reinforcement Learning (RL) pour Snake.

Idée :
------
On conserve ton jeu "classique" (Environment) et on ajoute une interface RL :
- reset() -> state
- step(action) -> (next_state, reward, done)

Le codage de l'état est volontairement compact (128 états) mais a été
amélioré pour mieux guider l'agent dans des labyrinthes. Les bits de
"direction de la nourriture" ne sont plus basés sur le simple vecteur
absolu (qui peut pointer à travers les murs) mais sur le **premier pas
A2** du chemin optimal calculé par A*. Cela conserve la taille de l'espace
mais fournit une information globale essentielle lorsque la nourriture n'est
pas visible localement.

Un mode de debug optionnel permet d'afficher l'état calculé, l'action
choisie et divers compteurs afin de faciliter l'analyse pendant l'entraînement
ou l'évaluation.

Action space :
--------------
3 actions relatives à la direction actuelle du serpent :
    0 = tourner à gauche
    1 = aller tout droit
    2 = tourner à droite

Pourquoi relatif ?
-----------------
C'est plus simple à apprendre qu'un contrôle absolu (haut/bas/gauche/droite),
car l'action dépend de la direction du snake.

State space :
-------------
Un état encodé sur 7 bits => 0..127 (128 états possibles)

Bits :
- danger_front : 1
- danger_left  : 2
- danger_right : 4
- food_left    : 8
- food_right   : 16
- food_front   : 32
- food_back    : 64

Donc :
state = danger_front*1 + danger_left*2 + danger_right*4
      + food_left*8 + food_right*16 + food_front*32 + food_back*64

Reward shaping :
----------------
- Mort                     : -10
- Manger nourriture         : +10
- Petit malus temps         : -0.03 / step
- Se rapprocher nourriture  : +0.2
- S'éloigner nourriture     : -0.1
- Pénalités anti-boucle :
    - position+direction trop répétée
    - état RL trop répétée

Anti-stagnation :
-----------------
Si le serpent n'a pas mangé depuis trop longtemps (`stagnation_limit`),
on force la fin de l'épisode et on applique une pénalité forte.

But :
----
Accélérer l'apprentissage et réduire les boucles infinies (snake qui tourne).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from game.environment import Environment
from game.settings import GridType


@dataclass
class StepOutput:
    """
    Objet de retour de step(action).

    Attributes
    ----------
    next_state : int
        État RL après l'action (0..127)

    reward : float
        Récompense obtenue après l'action

    done : bool
        True si l'épisode est terminé, False sinon
    """
    next_state: int
    reward: float
    done: bool


class RLEnvironment:
    
    def __init__(
        self,
        grid_type: GridType = GridType.SIMPLE,
        max_steps: int = 1000,
        stagnation_limit: int = 250,
        debug: bool = False,
    ):
        """
        Parameters
        ----------
        grid_type : GridType
            Type de grille (SIMPLE ou OBSTACLES)

        max_steps : int
            Nombre maximum de steps autorisés par épisode.
            Utile pour couper un épisode qui dure trop longtemps.

        stagnation_limit : int
            Nombre maximal de steps sans manger de nourriture.
            Permet de stopper les épisodes où le snake "tourne en rond".

        debug : bool
            Si True, active des impressions détaillées utiles pour le
            débogage (état RL calculé, actions choisies, récompenses).
        """
        # Environnement Snake "normal"
        self.env = Environment(grid_type=grid_type)

        self.max_steps = max_steps
        self.stagnation_limit = stagnation_limit
        self.debug = debug

        # Compteurs / historiques
        self.steps = 0
        self._prev_score = 0
        self._prev_dist = 0

        # Anti-loop (comptage de répétitions)
        self.visited = {}          # clé = (position, direction)
        self.visited_states = {}   # clé = state int (0..127)

        # Compteur de stagnation (steps sans nourriture)
        self.steps_since_food = 0

    # ==================================================
    # API RL
    # ==================================================

    def reset(self) -> int:
        """
        Réinitialise l'environnement pour démarrer un nouvel épisode.

        Actions :
        ---------
        - reset du jeu
        - reset des compteurs RL
        - calcule et retourne l'état initial

        Returns
        -------
        int
            état RL initial (0..127)
        """
        self.env.reset()
        self.env.started = True

        self.steps = 0
        self._prev_score = self.env.score
        self._prev_dist = self._distance_to_food()

        self.visited = {}
        self.visited_states = {}

        self.steps_since_food = 0

        return self.get_state()

    def step(self, action_idx: int) -> StepOutput:
        """
        Applique une action relative et retourne (next_state, reward, done).

        Parameters
        ----------
        action_idx : int
            Action RL :
            0 = gauche, 1 = tout droit, 2 = droite

        Returns
        -------
        StepOutput
            (next_state, reward, done)
        """
        self.steps += 1
        old_dist = self._distance_to_food()

        # Convertir action relative -> direction absolue (dx, dy)
        dx, dy = self.env.snake.get_direction()
        ndx, ndy = self._action_to_direction(action_idx, dx, dy)

        # Appliquer dans le vrai jeu
        self.env.started = True
        prev_score = self.env.score
        self.env.step((ndx, ndy))

        # Mise à jour du compteur "steps sans manger"
        if self.env.score > prev_score:
            self.steps_since_food = 0
        else:
            self.steps_since_food += 1

        # Récompense
        reward = self._compute_reward(old_dist=old_dist)

        # --- Condition spéciale : stagnation ---
        # Si l'épisode dure trop longtemps sans nourriture, on force la fin.
        stagnation_done = (not self.env.done) and (self.steps_since_food >= self.stagnation_limit)
        if stagnation_done:
            reward -= 5.0  # pénalité forte pour casser les boucles
            done = True
        else:
            # Fin normale : collision / max_steps
            done = self.env.done or (self.steps >= self.max_steps)

        # Si on coupe par max_steps sans mourir : petite pénalité
        if (self.steps >= self.max_steps) and (not self.env.done) and (not stagnation_done):
            reward -= 1.0

        return StepOutput(next_state=self.get_state(), reward=reward, done=done)

    # ==================================================
    # State (0..127)
    # ==================================================

    def get_state(self) -> int:
        """
        Encode l'état courant en un entier 0..127.

        Définition des features :
        -------------------------
        Danger :
        - danger_front : la case devant est un mur ou le corps
        - danger_left
        - danger_right

        Food direction (relative) :
        - food_front : nourriture devant la direction
        - food_back  : nourriture derrière
        - food_left  : nourriture à gauche
        - food_right : nourriture à droite

        Returns
        -------
        int
            état encodé sur 7 bits
        """
        head_x, head_y = self.env.snake.position()
        dx, dy = self.env.snake.get_direction()

        # Positions adjacentes (relatives à la direction actuelle)
        p_front = (head_x + dx, head_y + dy)
        p_left = (head_x + dy, head_y - dx)
        p_right = (head_x - dy, head_y + dx)

        walls = self.env.walls.positions
        body = self.env.snake.body

        # Dangers : 1 si mur ou collision corps, sinon 0
        danger_front = 1 if (p_front in walls or p_front in body) else 0
        danger_left = 1 if (p_left in walls or p_left in body) else 0
        danger_right = 1 if (p_right in walls or p_right in body) else 0

        # Vecteur vers la nourriture (coarse)
        # ---------------------------
        # Pour que l'agent sache dans quelle direction globale aller, on ne
        # se contente pas du simple vecteur brut (qui peut pointer à travers
        # des murs). Au lieu de cela, si un chemin A* existe on regarde la
        # première case de ce chemin pour obtenir la direction "utile" la
        # plus locale. Cela conserve une représentation sur 4 bits et ne
        # grossit pas l'espace d'état, tout en apportant une information
        # globale essentielle lorsqu'on est dans un labyrinthe.
        path = self.env.compute_path()
        if path and len(path) > 1:
            next_cell = path[1]
            vx, vy = (next_cell[0] - head_x, next_cell[1] - head_y)
        else:
            fx, fy = self.env.food.position()
            vx, vy = (fx - head_x, fy - head_y)

        # Produit scalaire pour savoir si la nourriture est devant/derrière (par rapport à dx,dy)
        front_dot = vx * dx + vy * dy

        # Produit scalaire avec le vecteur "left" (dx,dy) -> (dy,-dx)
        # Ici : left_dot > 0 => nourriture à gauche
        left_dot = vx * dy + vy * (-dx)

        food_front = 1 if front_dot > 0 else 0
        food_back = 1 if front_dot < 0 else 0
        food_left = 1 if left_dot > 0 else 0
        food_right = 1 if left_dot < 0 else 0

        # Encodage binaire -> entier
        state = (
            danger_front * 1 +
            danger_left * 2 +
            danger_right * 4 +
            food_left * 8 +
            food_right * 16 +
            food_front * 32 +
            food_back * 64
        )
        if self.debug:
            # imprimer les features pour aider au débogage
            print(
                f"RL state features: danger_front={danger_front}, danger_left={danger_left}, "
                f"danger_right={danger_right}, food_front={food_front}, food_back={food_back}, "
                f"food_left={food_left}, food_right={food_right} -> state={state}"
            )
        return state

    # ==================================================
    # Helpers
    # ==================================================

    def _distance_to_food(self) -> int:
        """
        Retourne une métrique de distance entre la tête et la nourriture.

        Pour que le shaping reward guide l'agent dans les labyrinthes, on
        utilise la longueur du chemin A* si celui-ci existe, car la distance
        de Manhattan est trompeuse lorsque des obstacles bloquent l'accès.
        Si aucun chemin n'est trouvé (situation rare car la nourriture est
        toujours placée atteignable), on retombe sur la distance de Manhattan
        comme fallback.

        Returns
        -------
        int
            Longueur minimale du chemin (nombre de pas) ou |dx|+|dy|.
        """
        # distance basée sur chemin A* (si possible)
        path = self.env.compute_path()
        if path and len(path) > 1:
            # le chemin contient la tête en position 0
            return len(path) - 1

        # fallback Manhattan
        hx, hy = self.env.snake.position()
        fx, fy = self.env.food.position()
        return abs(hx - fx) + abs(hy - fy)

    def _action_to_direction(self, action_idx: int, dx: int, dy: int) -> Tuple[int, int]:
        """
        Convertit une action relative (0/1/2) en une direction absolue (dx, dy).

        Convention :
        -----------
        0 = gauche  -> rotation 90° à gauche
        1 = tout droit -> conserver dx,dy
        2 = droite -> rotation 90° à droite

        Parameters
        ----------
        action_idx : int
            0, 1, ou 2
        dx, dy : int
            direction actuelle

        Returns
        -------
        (int, int)
            nouvelle direction absolue
        """
        if action_idx == 0:
            # gauche : (dx,dy) -> (dy,-dx)
            return (dy, -dx)
        elif action_idx == 1:
            # tout droit
            return (dx, dy)
        elif action_idx == 2:
            # droite : (dx,dy) -> (-dy,dx)
            return (-dy, dx)

        raise ValueError("action_idx must be 0, 1, or 2")

    def _compute_reward(self, old_dist: int) -> float:
        """
        Calcule la récompense après un step.

        Règles :
        --------
        1) Mort : -10
        2) Nourriture : +10 + reset anti-loop
        3) Sinon :
           - malus temps -0.03
           - distance shaping :
                rapproche : +0.2
                éloigne   : -0.1
           - pénalités anti-loop :
                pos+dir répétée : -0.2
                state répétée   : -0.3

        Parameters
        ----------
        old_dist : int
            distance tête-nourriture avant l'action

        Returns
        -------
        float
            reward final
        """
        # 1) Mort (collision)
        if self.env.done:
            return -10.0

        # 2) Nourriture (score augmente)
        if self.env.score > self._prev_score:
            self._prev_score = self.env.score
            self._prev_dist = self._distance_to_food()

            # Reset anti-loop après nourriture (nouvelle situation)
            self.visited = {}
            self.visited_states = {}

            return 10.0

        reward = 0.0

        # 3) Malus temps (encourage efficacité)
        reward -= 0.03

        # 4) Distance shaping
        new_dist = self._distance_to_food()
        if new_dist < old_dist:
            reward += 0.2
        elif new_dist > old_dist:
            reward -= 0.1
        else:
            # aucune progression sur la distance -> encourager l'agent à faire
            # un mouvement utile plutôt qu'un virage inutile
            reward -= 0.05

        # 4.5) Orientation reward : encourager la tête à pointer vers la nourriture
        # (utile notamment sur la grille simple où la distance ne change pas en tournant)
        hx, hy = self.env.snake.position()
        dx, dy = self.env.snake.get_direction()
        fx, fy = self.env.food.position()
        vx, vy = fx - hx, fy - hy
        front_dot = vx * dx + vy * dy
        if front_dot > 0:
            reward += 0.05
        else:
            reward -= 0.02

        # 5) Anti-loop basé sur (position, direction)
        key = (self.env.snake.position(), self.env.snake.get_direction())
        self.visited[key] = self.visited.get(key, 0) + 1
        if self.visited[key] > 3:
            reward -= 0.2

        # 6) Anti-loop basé sur l'état RL (0..127)
        s = self.get_state()
        self.visited_states[s] = self.visited_states.get(s, 0) + 1
        if self.visited_states[s] > 8:
            reward -= 0.3

        self._prev_dist = new_dist
        return reward
