class Snake:
    def __init__(self, x, y):
        self.body = [(x, y), (x - 1, y), (x - 2, y)]
        self.dx = 1
        self.dy = 0

    def set_direction(self, dx, dy):
        self.dx = dx
        self.dy = dy

    def move(self):
        head_x, head_y = self.body[0]
        new_head = (head_x + self.dx, head_y + self.dy)
        self.body.insert(0, new_head)
        self.body.pop()  # Taille fixe de 3

    def reverse(self):
        """Inverse le serpent : la queue devient la tête."""
        self.body.reverse()
        self.dx = -self.dx
        self.dy = -self.dy

    def position(self):
        return self.body[0]

    def next_position(self):
        """Renvoie la position que la tête atteindra au prochain move."""
        head_x, head_y = self.body[0]
        return (head_x + self.dx, head_y + self.dy)
    
    def is_in_dead_end(self, walls_positions):
        """Vérifie si le serpent est dans une impasse (aucune direction disponible)."""
        head_x, head_y = self.body[0]
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        body_to_avoid = set(self.body[1:-1])  # Sans la queue qui va bouger
        
        available_moves = 0
        for dx, dy in directions:
            check_pos = (head_x + dx, head_y + dy)
            if check_pos not in walls_positions and check_pos not in body_to_avoid:
                available_moves += 1
        
        return available_moves == 0