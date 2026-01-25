# game/grid/grid.py
from game.settings import GridType
from .simple_grid import SimpleGrid

class Grid:
    def __init__(self, grid_type):
        self.grid_type = grid_type

        if grid_type == GridType.SIMPLE:
            self.inner = SimpleGrid()
        else:
            self.inner = SimpleGrid()

        self.walls = self.inner.walls
