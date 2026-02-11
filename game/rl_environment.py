# game/rl_environment.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from game.environment import Environment
from game.settings import GridType


@dataclass
class StepOutput:
    next_state: int
    reward: float
    done: bool


class RLEnvironment:
    """
    Wrapper RL autour de ton Environment existant.

    - Action space: 3 actions relatives
        0 = gauche
        1 = tout droit
        2 = droite

    - State space: 128 états (0..127)
        danger (front/left/right) + position relative de la nourriture (left/right/up/down)
    """

    def __init__(self, grid_type: GridType = GridType.SIMPLE, max_steps: int = 1000):
        self.env = Environment(grid_type=grid_type)
        self.max_steps = max_steps
        self.steps = 0
        self._prev_score = 0
        self._prev_dist = 0

    # ---------- API RL ----------
    def reset(self) -> int:
        self.env.reset()
        self.env.started = True
        self.steps = 0
        self._prev_score = self.env.score
        self._prev_dist = self._distance_to_food()
        return self.get_state()
    
    def _distance_to_food(self) -> int:
        hx, hy = self.env.snake.position()
        fx, fy = self.env.food.position()
        return abs(hx - fx) + abs(hy - fy)

    def step(self, action_idx: int) -> StepOutput:
        """
        Applique une action RL (0/1/2), avance d'un tick,
        puis retourne (next_state, reward, done).
        """
        self.steps += 1

        dx, dy = self.env.snake.get_direction()
        ndx, ndy = self._action_to_direction(action_idx, dx, dy)

        # Important : on passe par env.step pour réutiliser toute ta logique (manger, collisions, etc.)
        self.env.started = True
        self.env.step((ndx, ndy))

        reward = self._compute_reward()
        done = self.env.done or (self.steps >= self.max_steps)

        # Si on coupe par max_steps, petite pénalité
        if (self.steps >= self.max_steps) and (not self.env.done):
            reward -= 1.0

        return StepOutput(next_state=self.get_state(), reward=reward, done=done)

    # ---------- State (128) ----------
    def get_state(self) -> int:
        head_x, head_y = self.env.snake.position()
        dx, dy = self.env.snake.get_direction()

        # Cases relatives à la direction actuelle
        p_front = (head_x + dx, head_y + dy)
        p_left  = (head_x + dy, head_y - dx)
        p_right = (head_x - dy, head_y + dx)

        walls = self.env.walls.positions
        body = self.env.snake.body

        danger_front = 1 if (p_front in walls or p_front in body) else 0
        danger_left  = 1 if (p_left  in walls or p_left  in body) else 0
        danger_right = 1 if (p_right in walls or p_right in body) else 0

        fx, fy = self.env.food.position()
        vx, vy = (fx - head_x, fy - head_y)  # vecteur tête -> nourriture

        # Axes relatifs à la direction actuelle
        # front = (dx, dy)
        # left  = (dy, -dx)
        # right = (-dy, dx)

        front_dot = vx * dx + vy * dy
        left_dot  = vx * dy + vy * (-dx)
        right_dot = vx * (-dy) + vy * dx

        food_front = 1 if front_dot > 0 else 0
        food_back  = 1 if front_dot < 0 else 0
        food_left  = 1 if left_dot > 0 else 0
        food_right = 1 if right_dot > 0 else 0

        # Encodage binaire -> 0..127
        state = (
            danger_front * 1 +
            danger_left  * 2 +
            danger_right * 4 +
            food_left    * 8 +
            food_right   * 16 +
            food_front   * 32 +
            food_back    * 64
        )

        return state

    # ---------- Helpers ----------
    def _action_to_direction(self, action_idx: int, dx: int, dy: int) -> Tuple[int, int]:
        # 0: gauche, 1: tout droit, 2: droite
        if action_idx == 0:
            return (dy, -dx)
        elif action_idx == 1:
            return (dx, dy)
        elif action_idx == 2:
            return (-dy, dx)
        else:
            raise ValueError("action_idx must be 0, 1, or 2")

    def _compute_reward(self) -> float:
        if self.env.done:
            return -10.0

        if self.env.score > self._prev_score:
            self._prev_score = self.env.score
            # après avoir mangé, la food respawn → reset dist
            self._prev_dist = self._distance_to_food()
            return 10.0

        # shaping: progrès vers food (SIMPLE uniquement)
        new_dist = self._distance_to_food()
        reward = -0.01  # petite pénalité temps

        if new_dist < self._prev_dist:
            reward += 0.2
        elif new_dist > self._prev_dist:
            reward -= 0.2

        self._prev_dist = new_dist
        return reward
    