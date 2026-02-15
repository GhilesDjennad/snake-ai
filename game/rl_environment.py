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
        danger (front/left/right) + position relative de la nourriture (left/right/front/back)
    """

    def __init__(
        self,
        grid_type: GridType = GridType.SIMPLE,
        max_steps: int = 1000,
        stagnation_limit: int = 250,   # ✅ NEW: max steps sans manger
    ):
        self.env = Environment(grid_type=grid_type)
        self.max_steps = max_steps
        self.stagnation_limit = stagnation_limit

        self.steps = 0
        self._prev_score = 0
        self._prev_dist = 0

        # Anti-loop
        self.visited = {}          # pos+dir
        self.visited_states = {}   # state 128

        # ✅ NEW: compteur de steps sans nourriture
        self.steps_since_food = 0

    # ---------- API RL ----------
    def reset(self) -> int:
        self.env.reset()
        self.env.started = True

        self.steps = 0
        self._prev_score = self.env.score
        self._prev_dist = self._distance_to_food()

        self.visited = {}
        self.visited_states = {}

        # ✅ NEW
        self.steps_since_food = 0

        return self.get_state()

    def _distance_to_food(self) -> int:
        hx, hy = self.env.snake.position()
        fx, fy = self.env.food.position()
        return abs(hx - fx) + abs(hy - fy)

    def step(self, action_idx: int) -> StepOutput:
        self.steps += 1
        old_dist = self._distance_to_food()

        dx, dy = self.env.snake.get_direction()
        ndx, ndy = self._action_to_direction(action_idx, dx, dy)

        self.env.started = True
        prev_score = self.env.score
        self.env.step((ndx, ndy))

        # ✅ update steps_since_food
        if self.env.score > prev_score:
            self.steps_since_food = 0
        else:
            self.steps_since_food += 1

        reward = self._compute_reward(old_dist=old_dist)

        # ✅ NEW: si stagnation trop longue => fin d'épisode (anti boucle définitif)
        stagnation_done = (not self.env.done) and (self.steps_since_food >= self.stagnation_limit)
        if stagnation_done:
            reward -= 5.0  # pénalité forte
            done = True
        else:
            done = self.env.done or (self.steps >= self.max_steps)

        # si on coupe par max_steps sans être mort : petite pénalité
        if (self.steps >= self.max_steps) and (not self.env.done) and (not stagnation_done):
            reward -= 1.0

        return StepOutput(next_state=self.get_state(), reward=reward, done=done)

    # ---------- State (128) ----------
    def get_state(self) -> int:
        head_x, head_y = self.env.snake.position()
        dx, dy = self.env.snake.get_direction()

        p_front = (head_x + dx, head_y + dy)
        p_left  = (head_x + dy, head_y - dx)
        p_right = (head_x - dy, head_y + dx)

        walls = self.env.walls.positions
        body = self.env.snake.body

        danger_front = 1 if (p_front in walls or p_front in body) else 0
        danger_left  = 1 if (p_left  in walls or p_left  in body) else 0
        danger_right = 1 if (p_right in walls or p_right in body) else 0

        fx, fy = self.env.food.position()
        vx, vy = (fx - head_x, fy - head_y)

        front_dot = vx * dx + vy * dy
        left_dot  = vx * dy + vy * (-dx)

        food_front = 1 if front_dot > 0 else 0
        food_back  = 1 if front_dot < 0 else 0
        food_left  = 1 if left_dot > 0 else 0
        food_right = 1 if left_dot < 0 else 0

        return (
            danger_front * 1 +
            danger_left  * 2 +
            danger_right * 4 +
            food_left    * 8 +
            food_right   * 16 +
            food_front   * 32 +
            food_back    * 64
        )

    # ---------- Helpers ----------
    def _action_to_direction(self, action_idx: int, dx: int, dy: int) -> Tuple[int, int]:
        if action_idx == 0:
            return (dy, -dx)
        elif action_idx == 1:
            return (dx, dy)
        elif action_idx == 2:
            return (-dy, dx)
        raise ValueError("action_idx must be 0, 1, or 2")

    def _compute_reward(self, old_dist: int) -> float:
        # mort
        if self.env.done:
            return -10.0

        # nourriture
        if self.env.score > self._prev_score:
            self._prev_score = self.env.score
            self._prev_dist = self._distance_to_food()
            self.visited = {}
            self.visited_states = {}
            return 10.0

        reward = 0.0

        # malus temps
        reward -= 0.03

        # distance shaping
        new_dist = self._distance_to_food()
        if new_dist < old_dist:
            reward += 0.2
        elif new_dist > old_dist:
            reward -= 0.1

        # anti-loop pos+dir
        key = (self.env.snake.position(), self.env.snake.get_direction())
        self.visited[key] = self.visited.get(key, 0) + 1
        if self.visited[key] > 3:
            reward -= 0.2

        # anti-loop state
        s = self.get_state()
        self.visited_states[s] = self.visited_states.get(s, 0) + 1
        if self.visited_states[s] > 8:
            reward -= 0.3

        self._prev_dist = new_dist
        return reward
