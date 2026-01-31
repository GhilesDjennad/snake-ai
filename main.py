import pygame
from game.environment import Environment
from game.settings import WINDOW_SIZE, FPS, GridType
from game.render import draw_game, draw_menu

pygame.init()
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Snake AI Game")
clock = pygame.time.Clock()

# États
in_menu = True
running = True
menu_selected = "play"  # "play" ou "exit"
env = None
player_action = (1, 0)

while running:
    clock.tick(FPS)

    # Gestion des événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if in_menu:
                # Navigation dans le menu
                if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                    menu_selected = "exit" if menu_selected == "play" else "play"
                elif event.key == pygame.K_RETURN:
                    if menu_selected == "play":
                        # Lancer le jeu
                        env = Environment(grid_type=GridType.SIMPLE)
                        player_action = (1, 0)
                        in_menu = False
                    else:
                        running = False
            else:
                # En jeu
                # Contrôles manuels
                if not env.auto_mode:
                    direction_map = {
                        pygame.K_UP: (0, -1),
                        pygame.K_DOWN: (0, 1),
                        pygame.K_LEFT: (-1, 0),
                        pygame.K_RIGHT: (1, 0)
                    }
                    if event.key in direction_map:
                        player_action = direction_map[event.key]

                # Toggle auto/manuel
                if event.key == pygame.K_a:
                    env.toggle_mode()
                
                # Retour au menu (ESC)
                if event.key == pygame.K_ESCAPE:
                    in_menu = True
                    env = None

    # -------------------------
    # Logique du jeu
    # -------------------------
    if not in_menu and env is not None:
        # Exécuter un step
        if env.auto_mode:
            env.step()
        else:
            env.step(player_action)

        # Vérifier si le jeu est terminé
        if env.done:
            print(f"Game Over | Score: {env.score}")
            # Retour au menu
            in_menu = True
            env = None

    if in_menu:
        draw_menu(screen, selected=menu_selected)
    else:
        if env is not None:
            draw_game(screen, env)

    pygame.display.flip()

pygame.quit()