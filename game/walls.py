class Walls:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.positions = []

    def create_border(self):
        # murs horizontaux
        for x in range(self.grid_size):
            self.positions.append((x, 0))
            self.positions.append((x, self.grid_size - 1))

        # murs verticaux
        for y in range(self.grid_size):
            self.positions.append((0, y))
            self.positions.append((self.grid_size - 1, y))

    def is_wall(self, pos):
        return pos in self.positions
