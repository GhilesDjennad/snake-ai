
from game.snake import Snake
from game.food import Food
from game.settings import GRID_SIZE, MAX_TIMER, GridType
from ai.astar import astar
from game.grid.grid import Grid
import random
import time


class Environment:
    def __init__(self, grid_type=GridType.SIMPLE):
        self.grid_type = grid_type
        self.auto_mode = False
        self.reset()

    def toggle_mode(self):
        self.auto_mode = not self.auto_mode

    def reset(self):
        self.grid = Grid(self.grid_type)
        self.walls = self.grid.walls
        
        # Timer
        self.max_time = MAX_TIMER
        self.start_time = time.time()

        # Génération du serpent
        while True:
            sx = random.randint(1, GRID_SIZE - 2)
            sy = random.randint(1, GRID_SIZE - 2)
            if (sx, sy) not in self.walls.positions:
                break

        self.snake = Snake(sx, sy)

        # Génération du food
        self.food = Food(GRID_SIZE)
        self.food.respawn(self.snake.body, self.walls.positions)

        self.score = 0
        self.done = False
        self.started = False

        self.path = self.compute_path()
        
    def time_left(self):
        elapsed = time.time() - self.start_time
        return max(0, self.max_time - elapsed)

    def compute_path(self):
        start = self.get_start()
        goal = self.get_target()
        blocked = self.get_blocked_positions()

        return astar(start, goal, GRID_SIZE, blocked)

    def get_blocked_positions(self):
        blocked = set(self.walls.positions)
        for pos in self.snake.body[:-1]:
            blocked.add(pos)

        return blocked

    def get_start(self):
        return self.snake.position()

    def get_target(self):
        return self.food.position()
    
    def can_find_path_from_current_position(self):
        """Vérifie si un chemin existe depuis la position actuelle."""
        path = self.compute_path()
        return path is not None and len(path) >= 2
    
    def can_find_path_if_reversed(self):
        """Vérifie si un chemin existe si on inverse le serpent."""
        # Sauvegarder l'état actuel
        old_body = self.snake.body.copy()
        old_dx = self.snake.dx
        old_dy = self.snake.dy
        
        # Inverser temporairement
        self.snake.reverse()
        
        # Vérifier si un chemin existe
        path = self.compute_path()
        has_path = path is not None and len(path) >= 2
        
        # Restaurer l'état
        self.snake.body = old_body
        self.snake.dx = old_dx
        self.snake.dy = old_dy
        
        return has_path

    def step(self, action=None):
        if self.time_left() <= 0:
            self.done = True
            return
        
        # -------------------------
        # MODE AUTO
        # -------------------------
        if self.auto_mode:
            # ÉTAPE 1 : Vérifier si on peut trouver un chemin
            if not self.can_find_path_from_current_position():
                # Pas de chemin dans la direction actuelle
                # Vérifier si on peut trouver un chemin en inversant
                if self.can_find_path_if_reversed():
                    # Inverser le serpent
                    self.snake.reverse()
                    self.path = self.compute_path()
                else:
                    # Vraiment bloqué, game over
                    self.done = True
                    return
            else:
                # Recalculer le chemin
                self.path = self.compute_path()

            # ÉTAPE 2 : Vérifier qu'on a bien un chemin
            if not self.path or len(self.path) < 2:
                self.done = True
                return

            # ÉTAPE 3 : Prendre la prochaine case du chemin
            next_cell = self.path[1]
            
            start = self.get_start()
            dx = next_cell[0] - start[0]
            dy = next_cell[1] - start[1]
            action = (dx, dy)

            # enlever la première case du chemin
            self.path.pop(0)

        # -------------------------
        # MODE MANUEL
        # -------------------------
        if action is None:
            return

        dx, dy = action
        self.snake.set_direction(dx, dy)
        
        # Calculer la prochaine position
        next_pos = self.snake.next_position()
        
        # Vérifier si le mouvement va causer une collision
        will_hit_wall = self.walls.is_wall(next_pos)
        will_hit_self = next_pos in self.snake.body[1:-1]
        
        if will_hit_wall or will_hit_self:
            # Collision détectée, vérifier si c'est une impasse
            if self.snake.is_in_dead_end(self.walls.positions):
                # C'est une impasse, inverser le serpent
                self.snake.reverse()
                # Recalculer la prochaine position après inversion
                # En mode auto, on recalcule le chemin
                if self.auto_mode:
                    self.path = self.compute_path()
                    if not self.path or len(self.path) < 2:
                        self.done = True
                        return
                    # Ne pas bouger ce tour-ci, laisser le prochain step gérer
                    return
                else:
                    # En mode manuel, on ne bouge pas ce tour-ci
                    # Le joueur devra appuyer à nouveau sur une touche
                    return
            else:
                # Ce n'est pas une impasse, c'est un vrai game over
                self.done = True
                return
        
        # Mouvement valide, exécuter
        self.snake.move()

        # collision nourriture
        if self.snake.position() == self.food.position():
            self.score += 1
            self.food.respawn(self.snake.body, self.walls.positions)

            # recalculer le chemin en mode auto
            if self.auto_mode:
                self.path = self.compute_path()