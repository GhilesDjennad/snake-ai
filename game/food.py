import random
from ai.astar import astar

class Food:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.x = 0
        self.y = 0

    def respawn(self, snake_body, wall_positions):
        blocked = set(wall_positions) | set(snake_body)
        max_attempts = 100
        
        for _ in range(max_attempts):
            x = random.randint(1, self.grid_size - 2)
            y = random.randint(1, self.grid_size - 2)

            if (x, y) in blocked:
                continue

            # Vérifier si le point est atteignable
            path = astar(snake_body[0], (x, y), self.grid_size, blocked)
            if path:
                self.x, self.y = x, y
                return
        
        # Si aucune position atteignable trouvée après max_attempts
        available = [(x, y) for x in range(1, self.grid_size - 2) 
                     for y in range(1, self.grid_size - 2) 
                     if (x, y) not in blocked]
        
        if available:
            self.x, self.y = random.choice(available)
        else:
            # Aucune case disponible
            self.x, self.y = snake_body[-1]

    def position(self):
        return (self.x, self.y)