
from game.snake import Snake
from game.food import Food
from game.settings import GRID_SIZE, MAX_TIMER, GridType
from ai.astar import astar
from game.grid.grid import Grid
import random
import time


class Environment:
    def __init__(self, grid_type=GridType.SIMPLE):
        self.grid_type = grid_type
        self.auto_mode = False
        self.reset()

    def toggle_mode(self):
        self.auto_mode = not self.auto_mode

    def reset(self):
        self.grid = Grid(self.grid_type)
        self.walls = self.grid.walls
        
        # Timer
        self.max_time = MAX_TIMER
        self.start_time = time.time()

        while True:
            sx = random.randint(0, GRID_SIZE - 1)
            sy = random.randint(0, GRID_SIZE - 1)

            # direction initiale vers la droite
            if self.can_place_snake(sx, sy, dx=1, dy=0, length=3):
                break

        self.snake = Snake(sx, sy)

        # Génération du food
        self.food = Food(GRID_SIZE)
        self.food.respawn(self.snake.body, self.walls.positions)

        self.score = 0
        self.done = False
        self.started = False

        self.path = self.compute_path()
        
    def can_place_snake(self, x, y, dx=1, dy=0, length=3):
        positions = []

        for i in range(length):
            px = x - i * dx
            py = y - i * dy

            # hors grille
            if px < 0 or px >= GRID_SIZE or py < 0 or py >= GRID_SIZE:
                return False

            # dans un mur
            if (px, py) in self.walls.positions:
                return False

            positions.append((px, py))

        return True    
        
    def time_left(self):
        elapsed = time.time() - self.start_time
        return max(0, self.max_time - elapsed)

    def compute_path(self):
        start = self.get_start()
        goal = self.get_target()
        blocked = self.get_blocked_positions()

        return astar(start, goal, GRID_SIZE, blocked)

    def get_blocked_positions(self):
        blocked = set(self.walls.positions)

        # bloquer le corps
        for pos in self.snake.body[:-1]:
            blocked.add(pos)

        # bloquer la case arrière
        head_x, head_y = self.snake.body[0]
        back_pos = (head_x - self.snake.dx, head_y - self.snake.dy)
        blocked.add(back_pos)

        return blocked

    def get_start(self):
        return self.snake.position()

    def get_target(self):
        return self.food.position()
    
    def can_find_path_from_current_position(self):
        """Vérifie si un chemin existe depuis la position actuelle."""
        path = self.compute_path()
        return path is not None and len(path) >= 2
    
    def step(self, action=None):
        if self.time_left() <= 0:
            self.done = True
            return

        # MODE AUTO
        if self.auto_mode:
            self.path = self.compute_path()
            if not self.path or len(self.path) < 2:
                self.done = True
                return

            next_cell = self.path[1]
            start = self.get_start()
            action = (next_cell[0] - start[0], next_cell[1] - start[1])
            self.path.pop(0)

        # MODE MANUEL
        if action is None:
            return

        dx, dy = action
        self.snake.set_direction(dx, dy)
        self.snake.move()

        head = self.snake.position()

        # collision mur
        if self.walls.is_wall(head):
            self.done = True
            return

        # collision corps
        if head in self.snake.body[1:]:
            self.done = True
            return

        # nourriture
        if head == self.food.position():
            self.score += 1
            self.food.respawn(self.snake.body, self.walls.positions)

            if self.auto_mode:
                self.path = self.compute_path()
