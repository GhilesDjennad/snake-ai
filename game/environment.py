
from game.snake import Snake
from game.food import Food
from game.settings import GRID_SIZE, GridType
from ai.astar import astar
from game.grid.grid import Grid
import random

class Environment:
    def __init__(self, grid_type=GridType.OBSTACLES):
        self.grid_type = grid_type
        self.auto_mode = False
        self.reset()

    def toggle_mode(self):
        self.auto_mode = not self.auto_mode

    def reset(self):
        self.grid = Grid(self.grid_type)
        self.walls = self.grid.walls

        while True:
            sx = random.randint(0, GRID_SIZE - 1)
            sy = random.randint(0, GRID_SIZE - 1)

            # direction initiale vers la droite
            if self.can_place_snake(sx, sy, dx=1, dy=0, length=3):
                break

        self.snake = Snake(sx, sy)
        
        self.last_action = (1, 0)

        # Génération du food
        self.food = Food(GRID_SIZE)
        self.food.respawn(self.snake.body, self.walls.positions)

        self.score = 0
        self.done = False
        self.started = False

        self.path = self.compute_path()
        
    def can_place_snake(self, x, y, dx=1, dy=0, length=3):
        positions = []

        for i in range(length):
            px = x - i * dx
            py = y - i * dy

            # hors grille
            if px < 0 or px >= GRID_SIZE or py < 0 or py >= GRID_SIZE:
                return False

            # dans un mur
            if (px, py) in self.walls.positions:
                return False

            positions.append((px, py))

        return True

    def compute_path(self):
        start = self.get_start()
        goal = self.get_target()
        blocked = self.get_blocked_positions()

        return astar(start, goal, GRID_SIZE, blocked)

    def get_blocked_positions(self):
        blocked = set(self.walls.positions)

        # bloquer le corps
        for pos in self.snake.body[:-1]:
            blocked.add(pos)

        # bloquer la case arrière
        head_x, head_y = self.snake.body[0]
        back_pos = (head_x - self.snake.dx, head_y - self.snake.dy)
        blocked.add(back_pos)

        return blocked

    def get_start(self):
        return self.snake.position()

    def get_target(self):
        return self.food.position()
    
    def step(self, action=None):
        if not self.started:
            return
        
        # MODE AUTO
        if self.auto_mode:
            self.path = self.compute_path()
            if not self.path or len(self.path) < 2:
                self.done = True
                return

            next_cell = self.path[1]
            start = self.get_start()
            action = (next_cell[0] - start[0], next_cell[1] - start[1])
            self.path.pop(0)

        # MODE MANUEL
        if action is None:
            return

        dx, dy = action
        self.last_action = (dx, dy)
        self.snake.set_direction(dx, dy)
        
        # Vérifier si on va manger avant de bouger
        head_x, head_y = self.snake.body[0]
        next_head = (head_x + dx, head_y + dy)
        will_eat = (next_head == self.food.position())
        
        # Déplacer le snake
        self.snake.move(grow=will_eat)

        head = self.snake.position()

        # collision mur
        if self.walls.is_wall(head):
            self.done = True
            return

        # collision corps
        if head in self.snake.body[1:]:
            self.done = True
            return

        # nourriture
        if head == self.food.position():
            self.score += 1
            self.food.respawn(self.snake.body, self.walls.positions)

            if self.auto_mode:
                self.path = self.compute_path()
    
    def get_distance_to_food(self):
        head = self.snake.position()
        food = self.food.position()
        return abs(head[0] - food[0]) + abs(head[1] - food[1])
    
    def step_rl(self, action_idx):
        # Etat initiale avant le mouvement
        old_dist = self.get_distance_to_food()
        
        # Convertir l'index RL en direction (dx, dy)
        current_dx, current_dy = self.snake.get_direction()
        if action_idx == 0: # GAUCHE
            new_dir = (current_dy, -current_dx)
        elif action_idx == 1: # TOUT DROIT
            new_dir = (current_dx, current_dy)
        else: # DROITE
            new_dir = (-current_dy, current_dx)
            
        # Appliquer le mouvement
        self.snake.set_direction(*new_dir)
        
        # On regarde si la prochaine case contient la nourriture
        head_x, head_y = self.snake.position()
        next_head = (head_x + new_dir[0], head_y + new_dir[1])
        will_eat = (next_head == self.food.position())
        
        self.snake.move(grow=will_eat)
        
        head = self.snake.position()
        
        # Calcul de la récompense (Reward)
        reward = 0
        
        # Collision (La mort)
        if self.walls.is_wall(head) or head in self.snake.body[1:]:
            self.done = True
            reward = -10
        
        # Nourriture (Le succès)
        elif head == self.food.position():
            self.score += 1
            self.food.respawn(self.snake.body, self.walls.positions)
            reward = 10
            
        # Mouvement simple (L'effort)
        else:
            new_dist = self.get_distance_to_food()
            if new_dist < old_dist:
                reward = 1 # Se rapproche du food
            else:
                reward = -1 # S'éloigne du food
                
            # Petit malus de temps pour éviter les boucles infinies
            reward -= 0.1
        
        return reward
        