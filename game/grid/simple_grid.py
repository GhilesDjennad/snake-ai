from game.walls import Walls
from game.settings import GRID_SIZE

class SimpleGrid:
    def __init__(self):
        self.walls = Walls(GRID_SIZE)
        self.walls.create_border()
