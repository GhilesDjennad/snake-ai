class Walls:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.positions = self._create_border_walls()

    def _create_border_walls(self):
        walls = []

        # murs horizontaux
        for x in range(self.grid_size):
            walls.append((x, 0))
            walls.append((x, self.grid_size - 1))

        # murs verticaux
        for y in range(self.grid_size):
            walls.append((0, y))
            walls.append((self.grid_size - 1, y))

        return walls

    def is_wall(self, pos):
        return pos in self.positions
