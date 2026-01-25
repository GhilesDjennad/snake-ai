from game.settings import *
import pygame

def draw(screen, env):
    screen.fill(BLACK)

    # murs
    for (x, y) in env.walls.positions:
        pygame.draw.rect(screen, WALL_COLOR, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))


    # chemin A* (si existant)
    if hasattr(env, "path") and env.path:
        for (x,y) in env.path:
            pygame.draw.rect(screen, PATH_COLOR, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # serpent
    for i, (x, y) in enumerate(env.snake.body):
        if i == 0:
            color = SNAKE_HEAD_COLOR
        else :
            color = SNAKE_BODY_COLOR
            
        pygame.draw.rect(screen, color, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # nourriture
    fx, fy = env.food.position()
    pygame.draw.rect(screen, RED, (fx * CELL_SIZE, fy * CELL_SIZE, CELL_SIZE, CELL_SIZE))
