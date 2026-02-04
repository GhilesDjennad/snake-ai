from game.settings import *
import pygame

def draw_game(screen, env):
    screen.fill(BLACK)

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
        RED,
        (fx * CELL_SIZE, fy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    )

    # 5) Score
    font = pygame.font.SysFont(None, 24)
    score_text = font.render(f"Score: {env.score}", True, WHITE)

    screen.blit(score_text, (5, 5))

def draw_menu(screen, selected="play", grid_type=GridType.SIMPLE):
    screen.fill(BLACK)
    font_title = pygame.font.SysFont(None, 48)
    font_item = pygame.font.SysFont(None, 36)

    title = font_title.render("SNAKE AI", True, WHITE)
    screen.blit(title, (WINDOW_SIZE//2 - title.get_width()//2, 100))

    play_color = (255, 255, 0) if selected == "play" else (150, 150, 150) 
    grid_color = (255, 255, 0) if selected == "grid" else (150, 150, 150)
    exit_color = (255, 255, 0) if selected == "exit" else (150, 150, 150)

    play_text = font_item.render("PLAY", True, play_color)
    
    grid_mode_name = "SIMPLE" if grid_type == GridType.SIMPLE else "OBSTACLES"
    grid_text = font_item.render(f"Grid: {grid_mode_name}", True, grid_color)
    
    exit_text = font_item.render("EXIT", True, exit_color)

    screen.blit(play_text, (WINDOW_SIZE//2 - play_text.get_width()//2, 250))
    screen.blit(grid_text, (WINDOW_SIZE//2 - grid_text.get_width()//2, 300))
    screen.blit(exit_text, (WINDOW_SIZE//2 - exit_text.get_width()//2, 350))

    font_small = pygame.font.SysFont(None, 20)
    instruction = font_small.render("Use UP/DOWN to select, ENTER to confirm/toggle", True, WHITE)
    screen.blit(instruction, (WINDOW_SIZE//2 - instruction.get_width()//2, 450))