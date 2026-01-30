class Snake:
    def __init__(self, x, y):
        self.body = [(x, y), (x - 1, y), (x - 2, y)]
        self.dx = 1
        self.dy = 0

    def set_direction(self, dx, dy):
        if (dx, dy) == (-self.dx, -self.dy):
            return
        self.dx = dx
        self.dy = dy

    def move(self):
        head_x, head_y = self.body[0]
        new_head = (head_x + self.dx, head_y + self.dy)
        self.body.insert(0, new_head)
        self.body.pop()  # Taille fixe de 3

    def position(self):
        return self.body[0]