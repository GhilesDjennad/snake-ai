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
# Colors for the user interface (palette used by ui/components).
# ── MODIFIÉ : valeurs extraites des screenshots de référence ──
# ==================================================

# Fond global — deep navy presque noir
UI_BG        = ( 10,  12,  26)

# Sidebar et panneaux — navy légèrement plus clair
UI_PANEL     = ( 16,  18,  36)

# Fond boutons inactifs / cartes
UI_CARD      = ( 22,  25,  48)

# Contours — bleu-gris discret
UI_BORDER    = ( 45,  48,  80)

# Texte principal — blanc légèrement bleuté
UI_TEXT      = (230, 232, 245)

# Texte secondaire / labels — bleu-gris moyen
UI_MUTED     = (100, 108, 145)

# Élément actif / sélectionné — violet (bouton Manual, Play)
UI_ACTIVE    = (108,  82, 246)

UI_WHITE     = (255, 255, 255)

# Fond intérieur grille — blanc cassé (screenshot jeu)
UI_GRID_BG   = (245, 245, 252)

# Lignes de grille — gris-bleu clair
UI_GRID_LINE = (200, 202, 218)

# Murs labyrinthe — navy sombre (screenshot maze)
UI_WALL      = ( 20,  22,  40)

# Tête serpent — vert vif
UI_HEAD      = ( 40, 180,  60)

# Corps serpent — vert
UI_BODY      = ( 55, 195,  75)

# Nourriture — rouge vif
UI_FOOD      = (210,  45,  45)

# Chemin A* — jaune pâle
UI_PATH      = (230, 215, 130)

# ==================================================
# Display manager dimensions
# ==================================================

UI_LOGICAL_W = 960
UI_LOGICAL_H = 720
UI_DEFAULT_W = 1100
UI_DEFAULT_H = 760

# ==================================================
# Splash screen layout
# ==================================================

SPLASH_CARD_WIDTH  = 190
SPLASH_CARD_HEIGHT = 110
SPLASH_CARD_GAP    = 20
SPLASH_HINT_OFFSET = 30

# ==================================================
# Menu screen layout
# ==================================================

MENU_CARD_WIDTH   = 440
MENU_CARD_HEIGHT  = 62
MENU_CARD_GAP     = 8
MENU_SIDE_MARGIN  = 80

# Width of sidebar used by UI screens (separate from game.SIDEBAR_WIDTH)
UI_SIDEBAR_WIDTH = 280

# ==================================================
# Stats screen table constants
# ==================================================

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