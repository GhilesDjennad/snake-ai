from game.settings import GridType
from .simple_grid import SimpleGrid
from .maze_grid import MazeGrid


class Grid:
    def __init__(self, grid_type=GridType.SIMPLE):
        self.grid_type = grid_type

        if grid_type == GridType.SIMPLE:
            self.inner = SimpleGrid()
        elif grid_type == GridType.OBSTACLES:
            self.inner = MazeGrid()
        else:
            self.inner = SimpleGrid()

        self.walls = self.inner.walls
