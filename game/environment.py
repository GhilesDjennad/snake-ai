from game.snake import Snake
from game.food import Food
from game.walls import Walls
from game.settings import GRID_SIZE
from ai.astar import astar
from game.grid.grid import Grid
from game.settings import GridType


class Environment:
    def __init__(self, grid_type=GridType.SIMPLE):
        self.grid_type = grid_type
        self.auto_mode = False
        self.reset()

    def toggle_mode(self):
        self.auto_mode = not self.auto_mode

    def reset(self):
        self.snake = Snake(GRID_SIZE // 2, GRID_SIZE // 2)
        self.grid = Grid(self.grid_type)
        self.walls = self.grid.walls
        self.food = Food(GRID_SIZE)

        self.food.respawn(self.snake.body, self.walls.positions)

        self.score = 0
        self.done = False

        # CHEMIN A*
        self.path = self.compute_path()

    def compute_path(self):
        start = self.get_start()
        goal = self.get_target()
        blocked = self.get_blocked_positions()

        return astar(start, goal, GRID_SIZE, blocked)

    def get_blocked_positions(self):
        blocked = set()
        for pos in self.walls.positions:
            blocked.add(pos)
        for pos in self.snake.body[1:]:
            blocked.add(pos)
        return blocked

    def get_start(self):
        return self.snake.position()

    def get_target(self):
        return self.food.position()

    def step(self, action=None):
        # MODE AUTO
        if self.auto_mode:
            # si pas de chemin -> game over
            if not self.path or len(self.path) < 2:
                self.done = True
                return
            
            # si la prochaine case devient bloquée => recalculer
            next_cell = self.path[1]
            if next_cell in self.get_blocked_positions():
                self.path = self.compute_path()
                if not self.path or len(self.path) < 2:
                    self.done = True
                    return
                next_cell = self.path[1]
            
            start = self.get_start()

            dx = next_cell[0] - start[0]
            dy = next_cell[1] - start[1]

            action = (dx, dy)

            # enlever la première case du chemin (car on la vient de traverser)
            self.path.pop(0)

        # MODE MANUEL
        if action is None:
            return

        dx, dy = action
        self.snake.set_direction(dx, dy)
        self.snake.move()

        x, y = self.snake.position()

        # collision mur
        if self.walls.is_wall((x, y)):
            self.done = True
            return

        # collision nourriture
        if self.snake.position() == self.food.position():
            self.score += 1
            self.food.respawn(self.snake.body, self.walls.positions)

            # recalculer le chemin vers la nouvelle food
            self.path = self.compute_path()
