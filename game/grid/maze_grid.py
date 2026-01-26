import random
from game.walls import Walls
from game.settings import GRID_SIZE

class MazeGrid:
    def __init__(self):
        self.walls = Walls(GRID_SIZE)
        self.walls.create_border()
        self.generate_random_obstacles()

    def generate_random_obstacles(self):
        # Génère des obstacles aléatoires (20% des cases)
        for _ in range(int(GRID_SIZE * GRID_SIZE * 0.20)):
            x = random.randint(1, GRID_SIZE-2)
            y = random.randint(1, GRID_SIZE-2)
            self.walls.positions.add((x, y))  