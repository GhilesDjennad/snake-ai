class Snake:
    def __init__(self, x, y):
        # longueur fixe 3
        self.body = [(x, y), (x-1, y), (x-2, y)]
        self.dx = 1
        self.dy = 0

    def set_direction(self, dx, dy):
        self.dx = dx
        self.dy = dy

    def move(self):
        head_x, head_y = self.body[0]
        new_head = (head_x + self.dx, head_y + self.dy)

        # on ajoute la nouvelle tête
        self.body.insert(0, new_head)

        # on supprime la dernière cellule pour garder une longueur de 3
        while len(self.body) > 3:
            self.body.pop()

    def position(self):
        return self.body[0]
