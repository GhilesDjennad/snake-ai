"""
Fichier de configuration globale du jeu Snake.

Rôle :
------
Ce module centralise tous les paramètres :
- dimensions de la fenêtre et de la grille
- vitesse du jeu (FPS)
- palette de couleurs
- types de grille (SIMPLE / OBSTACLES)

Utilisation :
-------------
from game.settings import GRID_SIZE, FPS, GridType
"""

from enum import Enum

# ==================================================
# Layout (dimensions du jeu)
# ==================================================

# Taille de la grille (nombre de cases)
GRID_SIZE = 25

# Taille de la zone de jeu (en pixels)
GAME_SIZE = 650          # carré à gauche

# Largeur de la sidebar (infos, score, mode...)
SIDEBAR_WIDTH = 260

# Taille totale de la fenêtre
WINDOW_WIDTH = GAME_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT = GAME_SIZE

# Taille d'une cellule (case)
CELL_SIZE = GAME_SIZE // GRID_SIZE

# Vitesse du jeu (frames per second)
FPS = 15

# ==================================================
# Couleurs (palette sombre moderne)
# ==================================================

# Fond global
BG = (12, 14, 18)

# Sidebar (panneau à droite)
PANEL_BG = (18, 22, 30)
PANEL_BORDER = (35, 40, 55)

# Texte
TEXT = (230, 232, 240)
TEXT_MUTED = (160, 165, 180)

# Couleur d'accent (UI)
ACCENT = (80, 170, 255)

# Murs
WALL_COLOR = (70, 75, 90)

# Snake
SNAKE_HEAD_COLOR = (60, 220, 140)
SNAKE_BODY_COLOR = (35, 160, 105)

# Nourriture
FOOD_COLOR = (255, 90, 110)

# Chemin A* (affichage discret)
PATH_COLOR = (40, 45, 60)

# ==================================================
# Types de grille
# ==================================================

class GridType(Enum):
    """
    Enum représentant les types de grille disponibles.

    Valeurs :
    ---------
    SIMPLE :
        - Grille vide (seulement bordures)
        - Idéal pour apprentissage RL de base

    OBSTACLES :
        - Grille avec murs internes (maze)
        - Plus complexe (nécessite meilleure stratégie)
    """
    SIMPLE = 1
    OBSTACLES = 2


# ==================================================
# UI constants
# --------------------------------------------------
# Colors for the user interface (palette used by ui/components)
# these replace the previous C_* definitions inside ui modules.
UI_BG        = (20,  20,  20)
UI_PANEL     = (30,  30,  30)
UI_CARD      = (40,  40,  40)
UI_BORDER    = (80,  80,  80)
UI_TEXT      = (220, 220, 220)
UI_MUTED     = (130, 130, 130)
UI_ACTIVE    = (200, 200, 200)
UI_WHITE     = (255, 255, 255)

UI_GRID_BG   = (15,  15,  15)
UI_GRID_LINE = (35,  35,  35)
UI_WALL      = (70,  70,  70)
UI_HEAD      = (200, 200, 200)
UI_BODY      = (130, 130, 130)
UI_FOOD      = (200, 200, 200)
UI_PATH      = (60,  60,  60)

# Display manager dimensions
UI_LOGICAL_W = 960
UI_LOGICAL_H = 720
UI_DEFAULT_W = 1100
UI_DEFAULT_H = 760

# Splash screen layout
SPLASH_CARD_WIDTH  = 190
SPLASH_CARD_HEIGHT = 110
SPLASH_CARD_GAP    = 20
SPLASH_HINT_OFFSET = 30

# Menu screen layout
MENU_CARD_WIDTH   = 440
MENU_CARD_HEIGHT  = 62
MENU_CARD_GAP     = 8
MENU_SIDE_MARGIN  = 80

# width of sidebar used by UI screens (separate from game.SIDEBAR_WIDTH)
UI_SIDEBAR_WIDTH = 280

# Stats screen table constants (used by ui/stats_screen)
# columns for recent episodes table. each tuple is (label, width, align)
STATS_TABLE_COLS = [
    ("ID",     40,  "center"),
    ("Algo",   80,  "center"),
    ("Score",  60,  "right"),
    ("Steps",  60,  "right"),
    ("Grid",   80,  "center"),
    ("Time",  120,  "center"),
]
STATS_ROW_H    = 26
STATS_MAX_ROWS = 10

