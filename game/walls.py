class Walls:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.positions = set()
        self.create_border()

    def create_border(self):
        # bordures haut et bas
        for x in range(self.grid_size):
            self.positions.add((x, 0))
            self.positions.add((x, self.grid_size - 1))

        # bordures gauche et droite
        for y in range(self.grid_size):
            self.positions.add((0, y))
            self.positions.add((self.grid_size - 1, y))

    def is_wall(self, pos):
        return pos in self.positions
