"""
Contrôleur qui connecte :
- l'environnement RL (rl_env)
- l'agent Q-Learning (Q-table)
- le jeu Snake (direction absolue dx, dy)

Rôle :
------
Ce module est le "pont" entre le monde RL (état -> action) et le monde jeu
(direction réelle du snake dans la grille).

Il :
1) crée un agent QLearningAgent en mode évaluation (epsilon=0 par défaut)
2) charge automatiquement la Q-table appropriée selon le type de grille
3) à chaque frame / step : récupère l'état, choisit une action, puis convertit
   cette action relative (gauche / tout droit / droite) en mouvement absolu (dx, dy)

Modèles attendus :
-----------------
- Grille SIMPLE     -> models/q_table_simple.pkl
- Grille MAZE       -> models/q_table_maze.pkl

Exemple :
---------
    ctrl = RLController(grid_type=GridType.SIMPLE)
    move = ctrl.next_move(rl_env)      # (dx, dy)
    env.step(move)

Notes importantes :
------------------
- Ici on utilise epsilon_eval=0.0 par défaut pour éviter l'exploration en jeu.
  On veut que l'agent applique ce qu'il a appris (exploitation pure).
- La logique "action relative -> direction absolue" est déléguée à rl_env via
  `_action_to_direction(...)`, car rl_env connaît la représentation exacte des actions.
"""

from __future__ import annotations

from typing import Tuple

from game.settings import GridType
from ai.q_learning import QLearningAgent

class RLController:
    """
    Contrôleur RL pour piloter le Snake via un agent Q-learning.

    Parameters
    ----------
    grid_type : GridType
        Type de grille utilisée (SIMPLE | OBSTACLES).
        Permet de charger automatiquement le bon modèle.

    model_simple : str
        Nom du fichier de Q-table pour la grille simple.

    model_maze : str
        Nom du fichier de Q-table pour la grille avec obstacles.

    epsilon_eval : float
        Taux d'exploration pendant l'utilisation (jeu/évaluation).
        - 0.0 : exploitation pure (recommandé en jeu)
        - >0  : l'agent explorera parfois (utile pour tests)

    Attributes
    ----------
    agent : QLearningAgent
        L'agent Q-learning utilisé pour sélectionner les actions.

    Raises
    ------
    FileNotFoundError
        Si la Q-table attendue n'existe pas dans le dossier models/.
    """

    def __init__(
        self,
        grid_type: GridType,
        model_simple: str = "q_table_simple.pkl",
        model_maze: str = "q_table_maze.pkl",
        epsilon_eval: float = 0.0,
        debug: bool = False,
    ):
        """
        Parameters
        ----------
        debug : bool
            Si True, affiche à chaque appel de `next_move` l'état RL calculé
            et l'action sélectionnée. Utile pour inspecter ce que "pense"
            l'agent.
        """
        self.debug = debug
        self.grid_type = grid_type
        self.model_simple = model_simple
        self.model_maze = model_maze

        # Agent en mode évaluation (pas d'apprentissage ici)
        # alpha/gamma sont sans impact direct si on ne fait pas update(),
        # mais on les garde cohérents avec l'entraînement.
        self.agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=epsilon_eval)

        # Choix du modèle selon la grille
        model_to_load = self._select_model_filename(grid_type)

        # Chargement du modèle
        ok = self.agent.load(model_to_load)
        if not ok:
            # Message explicite pour guider l'utilisateur vers l'entraînement
            grid_arg = "simple" if grid_type == GridType.SIMPLE else "maze"
            raise FileNotFoundError(
                f"Modèle RL introuvable: models/{model_to_load}. "
                f"Entraîne-le avec: python train_rl.py --grid {grid_arg}"
            )

    def _select_model_filename(self, grid_type: GridType) -> str:
        """
        Retourne le nom du fichier modèle à charger selon le type de grille.

        Parameters
        ----------
        grid_type : GridType
            Type de grille (SIMPLE ou OBSTACLES)

        Returns
        -------
        str
            Nom du fichier .pkl de la Q-table.
        """
        if grid_type == GridType.SIMPLE:
            return self.model_simple
        return self.model_maze

    def next_move(self, rl_env) -> Tuple[int, int]:
        """
        Calcule le prochain mouvement absolu (dx, dy) pour le Snake.

        Étapes :
        --------
        1) récupérer l'état courant depuis rl_env (state: int)
        2) choisir une action relative via l'agent (0=gauche,1=avant,2=droite)
        3) récupérer la direction actuelle du snake (dx, dy)
        4) convertir l'action relative en direction absolue via rl_env

        Parameters
        ----------
        rl_env : RL_Environment-like
            Environnement RL (fichier game/rl_environment.py).
            Il doit fournir au minimum :
            - get_state() -> int
            - _action_to_direction(action_idx, dx, dy) -> (dx, dy)
            - env.snake.get_direction() -> (dx, dy)

        Returns
        -------
        (int, int)
            Direction absolue (dx, dy) à donner à l'environnement de jeu.
            Exemple : (1, 0) droite, (-1, 0) gauche, (0, 1) bas, (0, -1) haut.
        """
        # État RL courant (encodé en int dans ton projet)
        state = rl_env.get_state()

        # Action relative choisie par la Q-table
        action_idx = self.agent.choose_action(state)

        if self.debug or getattr(rl_env, "debug", False):
            print(f"RLController: state={state}, action={action_idx}")

        # Direction actuelle du snake (absolue)
        dx, dy = rl_env.env.snake.get_direction()

        # Conversion action relative -> nouvelle direction absolue
        return rl_env._action_to_direction(action_idx, dx, dy)
