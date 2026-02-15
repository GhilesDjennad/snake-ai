# ai/rl_controller.py
from __future__ import annotations

from typing import Optional

from game.settings import GridType
from ai.q_learning import QLearningAgent


class RLController:
    """
    Contrôleur RL pour le jeu.

    - Charge automatiquement le bon modèle selon la grille:
        SIMPLE    -> q_table_simple.pkl
        OBSTACLES -> q_table_maze.pkl

    - Utilisation:
        ctrl = RLController(grid_type=selected_grid_type)
        move = ctrl.next_move(rl_env)
    """

    def __init__(
        self,
        grid_type: GridType,
        model_simple: str = "q_table_simple.pkl",
        model_maze: str = "q_table_maze.pkl",
        epsilon_eval: float = 0.0,
    ):
        self.grid_type = grid_type
        self.model_simple = model_simple
        self.model_maze = model_maze

        # epsilon_eval = 0 => exploitation pure en jeu
        self.agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=epsilon_eval)

        model_to_load = self._select_model_filename(grid_type)

        ok = self.agent.load(model_to_load)
        if not ok:
            raise FileNotFoundError(
                f"Modèle RL introuvable: models/{model_to_load}. "
                f"Entraîne-le avec: python train_rl.py --grid {'simple' if grid_type == GridType.SIMPLE else 'maze'}"
            )

    def _select_model_filename(self, grid_type: GridType) -> str:
        if grid_type == GridType.SIMPLE:
            return self.model_simple
        return self.model_maze

    def next_move(self, rl_env) -> tuple[int, int]:
        """
        Retourne un move absolu (dx, dy) à donner à env.step(move).
        """
        state = rl_env.get_state()
        action_idx = self.agent.choose_action(state)

        dx, dy = rl_env.env.snake.get_direction()
        return rl_env._action_to_direction(action_idx, dx, dy)
