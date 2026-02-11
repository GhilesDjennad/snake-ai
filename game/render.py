import pygame
from game.settings import *

def draw_game(screen, env, grid_type=GridType.SIMPLE, mode="MANUAL"):
    # ----- Background global
    screen.fill(BG)

    # ----- Zone jeu (à gauche)
    # fond zone jeu
    pygame.draw.rect(screen, BG, (0, 0, GAME_SIZE, GAME_SIZE))

    # ----- Sidebar (à droite)
    sidebar_x = GAME_SIZE
    pygame.draw.rect(screen, PANEL_BG, (sidebar_x, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT))
    pygame.draw.line(screen, PANEL_BORDER, (sidebar_x, 0), (sidebar_x, WINDOW_HEIGHT), 2)

    # -------------------------
    # Dessin de la grille (zone jeu)
    # -------------------------

    # (Optionnel) lignes de grille discrètes
    grid_line = (20, 24, 32)
    for i in range(GRID_SIZE + 1):
        x = i * CELL_SIZE
        y = i * CELL_SIZE
        pygame.draw.line(screen, grid_line, (x, 0), (x, GAME_SIZE))
        pygame.draw.line(screen, grid_line, (0, y), (GAME_SIZE, y))

    # 1) murs
    for (x, y) in env.walls.positions:
        pygame.draw.rect(
            screen,
            WALL_COLOR,
            (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        )

    # 2) chemin A* (si auto)
    if env.auto_mode and hasattr(env, "path") and env.path:
        for (x, y) in env.path:
            pygame.draw.rect(
                screen,
                PATH_COLOR,
                (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            )

    # 3) serpent
    for i, (x, y) in enumerate(env.snake.body):
        color = SNAKE_HEAD_COLOR if i == 0 else SNAKE_BODY_COLOR
        pygame.draw.rect(
            screen,
            color,
            (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        )

    # 4) nourriture
    fx, fy = env.food.position()
    pygame.draw.rect(
        screen,
        FOOD_COLOR,
        (fx * CELL_SIZE, fy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    )

    # -------------------------
    # HUD Sidebar
    # -------------------------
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
    pygame.draw.line(screen, PANEL_BORDER, (sidebar_x + pad, y), (sidebar_x + SIDEBAR_WIDTH - pad, y), 1)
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
    pygame.draw.line(screen, PANEL_BORDER, (sidebar_x + pad, y), (sidebar_x + SIDEBAR_WIDTH - pad, y), 1)
    y += 16

    # Instructions
    screen.blit(font.render("Controls", True, TEXT), (sidebar_x + pad, y))
    y += 26

    lines = [
        "Arrows: Manual",
        "A: Toggle A*",
        "R: Toggle RL",
        "ESC: Menu",
    ]
    for line in lines:
        t = font_small.render(line, True, TEXT_MUTED)
        screen.blit(t, (sidebar_x + pad, y))
        y += 20


def draw_menu(screen, selected="play", grid_type=GridType.SIMPLE):
    screen.fill(BG)
    font_title = pygame.font.SysFont(None, 56)
    font_item = pygame.font.SysFont(None, 38)
    font_small = pygame.font.SysFont(None, 22)

    title = font_title.render("SNAKE AI", True, TEXT)
    screen.blit(title, (WINDOW_WIDTH//2 - title.get_width()//2, 90))

    play_color = ACCENT if selected == "play" else TEXT_MUTED
    grid_color = ACCENT if selected == "grid" else TEXT_MUTED
    exit_color = ACCENT if selected == "exit" else TEXT_MUTED

    play_text = font_item.render("PLAY", True, play_color)

    grid_mode_name = "SIMPLE" if grid_type == GridType.SIMPLE else "OBSTACLES"
    grid_text = font_item.render(f"Grid: {grid_mode_name}", True, grid_color)

    exit_text = font_item.render("EXIT", True, exit_color)

    screen.blit(play_text, (WINDOW_WIDTH//2 - play_text.get_width()//2, 240))
    screen.blit(grid_text, (WINDOW_WIDTH//2 - grid_text.get_width()//2, 300))
    screen.blit(exit_text, (WINDOW_WIDTH//2 - exit_text.get_width()//2, 360))

    instruction = font_small.render("UP/DOWN to select, ENTER to confirm/toggle", True, TEXT_MUTED)
    screen.blit(instruction, (WINDOW_WIDTH//2 - instruction.get_width()//2, 460))
