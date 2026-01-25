import pygame
from game.environment import Environment
from game.settings import *
from game.render import draw
from game.settings import GridType

pygame.init()
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
clock = pygame.time.Clock()

env = Environment(grid_type=GridType.SIMPLE)
running = True

# Direction initiale (droite)
env.snake.set_direction(1, 0)

player_action = None

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                env.toggle_mode()
                print("Mode AUTO" if env.auto_mode else "Mode MANUEL")

            if not env.auto_mode:
                if event.key == pygame.K_UP:
                    player_action = (0, -1)
                elif event.key == pygame.K_DOWN:
                    player_action = (0, 1)
                elif event.key == pygame.K_LEFT:
                    player_action = (-1, 0)
                elif event.key == pygame.K_RIGHT:
                    player_action = (1, 0)

    # En mode manuel : si aucune touche, on garde la direction actuelle
    if env.auto_mode:
        env.step()
    else:
        env.step(player_action)

    draw(screen, env)
    pygame.display.flip()

    if env.done:
        print("Game Over | Score:", env.score)
        running = False

pygame.quit()
