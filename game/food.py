import random

class Food:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.x = 0
        self.y = 0

    def respawn(self, snake_body, wall_positions):
        while True:
            x = random.randint(0, self.grid_size - 1)
            y = random.randint(0, self.grid_size - 1)

            if (x, y) not in snake_body and (x, y) not in wall_positions:
                self.x, self.y = x, y
                break

    def position(self):
        return (self.x, self.y)
