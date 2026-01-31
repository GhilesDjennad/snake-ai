from enum import Enum

WINDOW_SIZE = 650
GRID_SIZE = 25
CELL_SIZE = WINDOW_SIZE // GRID_SIZE
FPS = 15

# couleurs
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (200, 200, 200)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# couleur des murs
WALL_COLOR = (100, 100, 100)

# couleurs du serpent
SNAKE_HEAD_COLOR = (0, 100, 0)   # vert plus foncé
SNAKE_BODY_COLOR = (0, 180, 0)   # vert plus clair

# couleur du chemin retrouvé
PATH_COLOR = (200, 200, 200)  # gris clair

# type de la grille
class GridType(Enum):
    SIMPLE = 1
    OBSTACLES = 2
    
MAX_TIMER = 60



