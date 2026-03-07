"""
Module de rendu graphique (Pygame) pour le jeu Snake AI.

Rôle :
------
Ce module contient les fonctions d'affichage :
- `draw_game(...)` : affiche la partie en cours + HUD (sidebar)
- `draw_menu(...)` : affiche le menu principal

Ce module est volontairement séparé de la logique du jeu :
- `Environment` gère le gameplay (mouvements, collisions, score, IA...)
- `render.py` se contente de dessiner l'état actuel sur l'écran
"""

import pygame
from game.settings import (
    GRID_SIZE, GAME_SIZE, SIDEBAR_WIDTH, WINDOW_HEIGHT, WINDOW_WIDTH, CELL_SIZE,
    BG, PANEL_BG, PANEL_BORDER, TEXT, TEXT_MUTED, ACCENT,
    WALL_COLOR, SNAKE_HEAD_COLOR, SNAKE_BODY_COLOR, FOOD_COLOR, PATH_COLOR,
    GridType
)

def draw_game(screen, env, grid_type: GridType = GridType.SIMPLE, mode: str = "MANUAL"):
    """
    Dessine l'écran de jeu complet (grille + objets + HUD).

    Parameters
    ----------
    screen : pygame.Surface
        Surface principale (fenêtre)

    env : Environment-like
        Environnement de jeu.
        Doit fournir au minimum :
        - env.walls.positions (itérable de (x,y))
        - env.snake.body (liste de (x,y))
        - env.food.position() -> (x,y)
        - env.score (int)
        - env.auto_mode (bool)
        - (optionnel) env.path (liste de (x,y)) si A*

    grid_type : GridType
        Type de grille (SIMPLE / OBSTACLES) pour afficher l'info dans le HUD.

    mode : str
        Mode courant (MANUAL / A* / RL), affiché dans le HUD.
    """
    # ==================================================
    # Background global
    # ==================================================
    screen.fill(BG)

    # Zone jeu (à gauche)
    pygame.draw.rect(screen, BG, (0, 0, GAME_SIZE, GAME_SIZE))

    # Sidebar (à droite)
    sidebar_x = GAME_SIZE
    pygame.draw.rect(screen, PANEL_BG, (sidebar_x, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT))
    pygame.draw.line(screen, PANEL_BORDER, (sidebar_x, 0), (sidebar_x, WINDOW_HEIGHT), 2)

    # ==================================================
    # Grille (lignes discrètes)
    # ==================================================
    grid_line = (20, 24, 32)
    for i in range(GRID_SIZE + 1):
        x = i * CELL_SIZE
        y = i * CELL_SIZE
        pygame.draw.line(screen, grid_line, (x, 0), (x, GAME_SIZE))
        pygame.draw.line(screen, grid_line, (0, y), (GAME_SIZE, y))

    # ==================================================
    # 1) Murs
    # ==================================================
    for (x, y) in env.walls.positions:
        pygame.draw.rect(
            screen,
            WALL_COLOR,
            (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        )

    # ==================================================
    # 2) Chemin A* (optionnel)
    # ==================================================
    # On l'affiche seulement si auto_mode est actif et si `env.path` existe
    if getattr(env, "auto_mode", False) and hasattr(env, "path") and env.path:
        for (x, y) in env.path:
            pygame.draw.rect(
                screen,
                PATH_COLOR,
                (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            )

    # ==================================================
    # 3) Serpent
    # ==================================================
    for i, (x, y) in enumerate(env.snake.body):
        color = SNAKE_HEAD_COLOR if i == 0 else SNAKE_BODY_COLOR
        pygame.draw.rect(
            screen,
            color,
            (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        )

    # ==================================================
    # 4) Nourriture
    # ==================================================
    fx, fy = env.food.position()
    pygame.draw.rect(
        screen,
        FOOD_COLOR,
        (fx * CELL_SIZE, fy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    )

    # ==================================================
    # HUD Sidebar
    # ==================================================
    font_title = pygame.font.SysFont(None, 34)
    font = pygame.font.SysFont(None, 24)
    font_small = pygame.font.SysFont(None, 20)

    pad = 18
    y = 18

    # Title
    title = font_title.render("SNAKE AI", True, TEXT)
    screen.blit(title, (sidebar_x + pad, y))
    y += 44

    # Divider
    pygame.draw.line(
        screen, PANEL_BORDER,
        (sidebar_x + pad, y), (sidebar_x + SIDEBAR_WIDTH - pad, y), 1
    )
    y += 16

    # Score
    score_text = font.render(f"Score: {env.score}", True, ACCENT)
    screen.blit(score_text, (sidebar_x + pad, y))
    y += 34

    # Grid type
    grid_name = "SIMPLE" if grid_type == GridType.SIMPLE else "OBSTACLES"
    grid_text = font.render(f"Grid: {grid_name}", True, TEXT)
    screen.blit(grid_text, (sidebar_x + pad, y))
    y += 28

    # Algo / Mode
    mode_text = font.render(f"Mode: {mode}", True, TEXT)
    screen.blit(mode_text, (sidebar_x + pad, y))
    y += 28

    # Divider
    y += 8
    pygame.draw.line(
        screen, PANEL_BORDER,
        (sidebar_x + pad, y), (sidebar_x + SIDEBAR_WIDTH - pad, y), 1
    )
    y += 16

    # Instructions heading
    screen.blit(font.render("Controls", True, TEXT), (sidebar_x + pad, y))
    y += 26

    # Provide a textual menu of keys depending on mode
    base_lines = [
        "Arrows: Manual",
        "A: Toggle A*",
        "R: Toggle RL",
        "ESC: Menu"
    ]
    for line in base_lines:
        t = font_small.render(line, True, TEXT_MUTED)
        screen.blit(t, (sidebar_x + pad, y))
        y += 20







def draw_menu(screen, selected: str = "play", grid_type: GridType = GridType.SIMPLE):
    """
    Dessine le menu principal du jeu.

    Parameters
    ----------
    screen : pygame.Surface
        Fenêtre principale

    selected : str
        Élément sélectionné dans le menu :
        - "play"
        - "grid"
        - "exit"

    grid_type : GridType
        Type de grille actuellement sélectionné (affiché dans le menu)
    """
    screen.fill(BG)

    font_title = pygame.font.SysFont(None, 56)
    font_item = pygame.font.SysFont(None, 38)
    font_small = pygame.font.SysFont(None, 22)

    # Titre
    title = font_title.render("SNAKE AI", True, TEXT)
    screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 90))

    # Couleur selon sélection
    play_color = ACCENT if selected == "play" else TEXT_MUTED
    # no compare option
    compare_color = TEXT_MUTED
    grid_color = ACCENT if selected == "grid" else TEXT_MUTED
    exit_color = ACCENT if selected == "exit" else TEXT_MUTED

    # Textes menu
    play_text = font_item.render("PLAY", True, play_color)
    grid_mode_name = "SIMPLE" if grid_type == GridType.SIMPLE else "OBSTACLES"
    grid_text = font_item.render(f"Grid: {grid_mode_name}", True, grid_color)

    exit_text = font_item.render("EXIT", True, exit_color)

    # Placement
    screen.blit(play_text, (WINDOW_WIDTH // 2 - play_text.get_width() // 2, 240))
    screen.blit(grid_text, (WINDOW_WIDTH // 2 - grid_text.get_width() // 2, 300))
    screen.blit(exit_text, (WINDOW_WIDTH // 2 - exit_text.get_width() // 2, 360))

    # Instruction navigation
    instruction = font_small.render("UP/DOWN to select, ENTER to confirm/toggle", True, TEXT_MUTED)
    screen.blit(instruction, (WINDOW_WIDTH // 2 - instruction.get_width() // 2, 420))

    # Gameplay controls summary (help user before starting)
    controls = [
        "Arrows: Manual movement",
        "A: Toggle A* mode",
        "R: Toggle RL mode",
        "ESC: Return to menu (in-game)"
    ]
    y = 500
    for line in controls:
        txt = font_small.render(line, True, TEXT_MUTED)
        screen.blit(txt, (WINDOW_WIDTH // 2 - txt.get_width() // 2, y))
        y += 24
