import pygame
from game.environment import Environment
from game.settings import *
from game.render import draw

pygame.init()
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
clock = pygame.time.Clock()

env = Environment()
running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # contrôles clavier
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                env.snake.set_direction(0, -1)
            if event.key == pygame.K_DOWN:
                env.snake.set_direction(0, 1)
            if event.key == pygame.K_LEFT:
                env.snake.set_direction(-1, 0)
            if event.key == pygame.K_RIGHT:
                env.snake.set_direction(1, 0)

    env.step((env.snake.dx, env.snake.dy))

    draw(screen, env)
    pygame.display.flip()

    if env.done:
        print("Game Over | Score:", env.score)
        running = False

pygame.quit()
