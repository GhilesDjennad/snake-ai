from game.settings import *
import pygame

def draw(screen, env):
    screen.fill(BLACK)

    # 1) murs
    for (x, y) in env.walls.positions:
        pygame.draw.rect(
            screen,
            WALL_COLOR,
            (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        )

    # 2) chemin A* (si existant)
    if env.auto_mode:
        if hasattr(env, "path") and env.path:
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
    

    font = pygame.font.SysFont(None, 24)
    
    # Score + Timer
    score_text = font.render(f"Score: {env.score}", True, WHITE)
    time_text  = font.render(f"Time: {int(env.time_left())}", True, WHITE)

    screen.blit(score_text, (5, 5))
    screen.blit(time_text, (120, 5))  # affiché juste à côté
    

