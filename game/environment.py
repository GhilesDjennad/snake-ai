from game.snake import Snake
from game.food import Food
from game.walls import Walls
from game.settings import GRID_SIZE

class Environment:
    def __init__(self):
        self.reset()

    def reset(self):
        self.snake = Snake(GRID_SIZE // 2, GRID_SIZE // 2)
        self.walls = Walls(GRID_SIZE)
        self.food = Food(GRID_SIZE)

        # on passe snake.body + murs
        self.food.respawn(self.snake.body, self.walls.positions)

        self.score = 0
        self.done = False

    def step(self, action):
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
