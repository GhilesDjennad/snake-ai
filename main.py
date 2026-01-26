import pygame
from game.environment import Environment
from game.settings import WINDOW_SIZE, FPS, GridType
from game.render import draw

pygame.init()
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
clock = pygame.time.Clock()

env = Environment(grid_type=GridType.OBSTACLES)
player_action = (1, 0)  # Direction initiale (droite)
running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                env.toggle_mode()
                env.started = True
                print("Mode AUTO" if env.auto_mode else "Mode MANUEL")
            
            elif not env.auto_mode:
                # Mapping des touches directionnelles
                direction_map = {
                    pygame.K_UP: (0, -1),
                    pygame.K_DOWN: (0, 1),
                    pygame.K_LEFT: (-1, 0),
                    pygame.K_RIGHT: (1, 0)
                }
                
                if event.key in direction_map:
                    player_action = direction_map[event.key]
                    env.started = True

    # Exécuter le jeu seulement s'il a démarré
    if env.started:
        env.step() if env.auto_mode else env.step(player_action)

        if env.done:
            print(f"Game Over | Score: {env.score}")
            running = False

    draw(screen, env)
    pygame.display.flip()

pygame.quit()