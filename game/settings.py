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
