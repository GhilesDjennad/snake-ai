from enum import Enum

# -------------------------
# Layout
# -------------------------
GRID_SIZE = 25

GAME_SIZE = 650          # zone carrée à gauche (grille)
SIDEBAR_WIDTH = 260      # barre à droite
WINDOW_WIDTH = GAME_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT = GAME_SIZE

CELL_SIZE = GAME_SIZE // GRID_SIZE
FPS = 15

# -------------------------
# Colors (palette sombre propre)
# -------------------------
BG = (12, 14, 18)            # fond global
PANEL_BG = (18, 22, 30)      # sidebar
PANEL_BORDER = (35, 40, 55)

TEXT = (230, 232, 240)
TEXT_MUTED = (160, 165, 180)
ACCENT = (80, 170, 255)

WALL_COLOR = (70, 75, 90)

SNAKE_HEAD_COLOR = (60, 220, 140)
SNAKE_BODY_COLOR = (35, 160, 105)

FOOD_COLOR = (255, 90, 110)

PATH_COLOR = (40, 45, 60)    # chemin A* discret

# type de la grille
class GridType(Enum):
    SIMPLE = 1
    OBSTACLES = 2
